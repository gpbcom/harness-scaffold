from __future__ import annotations

import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar, List, Optional
from uuid import uuid4

import pytest

from hscaffold.core.file.lock.exception import SELockTimeoutError
from hscaffold.engine.orchestrator.limit.credit.exception import SECreditFolderError
from hscaffold.engine.orchestrator.limit.credit.ledger.ledger import CreditLedger
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.hold.hold import CreditHold
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare


class TestCreditLedger:
    SCRIPT: ClassVar[str] = (
        "import sys, time\n"
        "from datetime import UTC, datetime\n"
        "from pathlib import Path\n"
        "from uuid import uuid4\n"
        "from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant\n"
        "from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare\n"
        "from hscaffold.engine.orchestrator.limit.credit.ledger.ledger import CreditLedger\n"
        "ledger = CreditLedger(Path(sys.argv[1]))\n"
        "ledger.lock()\n"
        "ledger.add_share(CreditGrant(provider='anthropic', task='K01',\n"
        "    share=CreditShare(requests_per_minute=10, tokens_per_minute=1000),\n"
        "    taken_at=datetime.now(UTC), share_id=uuid4().hex))\n"
        "ledger.unlock()\n"
        "print('added', flush=True)\n"
        "time.sleep(60)\n"
    )

    def a_grant(self, taken_at: Optional[datetime] = None, share_id: str = "") -> CreditGrant:
        return CreditGrant(
            provider="anthropic",
            task="K01",
            share=CreditShare(requests_per_minute=10, tokens_per_minute=1000),
            taken_at=taken_at if taken_at else datetime.now(UTC),
            share_id=share_id if share_id else uuid4().hex,
        )

    def test_nothing_is_created_on_construction(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        ledger = CreditLedger(folder)
        assert ledger.folder == folder
        assert not folder.exists()

    def test_lock_creates_the_folder_and_the_lock_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        ledger = CreditLedger(folder)
        ledger.lock()
        try:
            assert (folder / "ledger.lock").is_file()
        finally:
            ledger.unlock()

    def test_a_second_ledger_cannot_lock_while_the_first_holds_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CreditLedger, "LOCK_TIMEOUT_S", 0.3)
        first = CreditLedger(tmp_path / "anthropic")
        second = CreditLedger(tmp_path / "anthropic")
        first.lock()
        try:
            with pytest.raises(SELockTimeoutError):
                second.lock()
        finally:
            first.unlock()
        second.lock()
        second.unlock()

    def test_unlock_does_nothing_when_the_lock_is_not_held(self, tmp_path: Path) -> None:
        CreditLedger(tmp_path / "anthropic").unlock()

    def test_a_share_is_written_and_read_back(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        ledger = CreditLedger(folder)
        grant = self.a_grant()
        ledger.add_share(grant)
        try:
            share_file = folder / "shares" / f"{grant.share_id}.json"
            assert CreditGrant.model_validate_json(share_file.read_text(encoding="utf-8")) == grant
            assert (folder / "shares" / f"{grant.share_id}.lock").is_file()
        finally:
            ledger.remove_share(grant)

    def test_a_share_is_live_for_its_ledger_and_for_another_one(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        ledger = CreditLedger(folder)
        other = CreditLedger(folder)
        grant = self.a_grant()
        ledger.add_share(grant)
        try:
            assert ledger.live_shares() == [grant]
            assert other.live_shares() == [grant]
        finally:
            ledger.remove_share(grant)

    def test_remove_share_removes_both_files(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        ledger = CreditLedger(folder)
        grant = self.a_grant()
        ledger.add_share(grant)
        ledger.remove_share(grant)
        assert not (folder / "shares" / f"{grant.share_id}.json").exists()
        assert not (folder / "shares" / f"{grant.share_id}.lock").exists()
        assert ledger.live_shares() == []

    def test_remove_share_does_nothing_for_an_absent_share(self, tmp_path: Path) -> None:
        CreditLedger(tmp_path / "anthropic").remove_share(self.a_grant())

    def test_a_share_without_an_id_is_refused(self, tmp_path: Path) -> None:
        grant = CreditGrant(
            provider="anthropic",
            task="K01",
            share=CreditShare(requests_per_minute=10, tokens_per_minute=1000),
            taken_at=datetime.now(UTC),
            share_id=None,
        )
        with pytest.raises(SECreditFolderError):
            CreditLedger(tmp_path / "anthropic").add_share(grant)

    def test_there_is_no_hold_without_a_hold_file(self, tmp_path: Path) -> None:
        assert CreditLedger(tmp_path / "anthropic").read_hold() is None

    def test_a_hold_is_written_and_read_back(self, tmp_path: Path) -> None:
        now = datetime.now(UTC)
        hold = CreditHold(until=now + timedelta(minutes=2), reported_at=now, backoff_step=1)
        ledger = CreditLedger(tmp_path / "anthropic")
        ledger.write_hold(hold)
        assert ledger.read_hold() == hold
        assert (tmp_path / "anthropic" / "hold.json").is_file()

    def test_a_corrupt_hold_file_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        folder.mkdir()
        (folder / "hold.json").write_text("{not json", encoding="utf-8")
        with pytest.raises(SECreditFolderError):
            CreditLedger(folder).read_hold()

    def test_a_corrupt_share_file_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        (folder / "shares").mkdir(parents=True)
        (folder / "shares" / f"{uuid4().hex}.json").write_text("{not json", encoding="utf-8")
        with pytest.raises(SECreditFolderError):
            CreditLedger(folder).live_shares()

    def test_live_shares_are_sorted_by_time_then_by_id(self, tmp_path: Path) -> None:
        now = datetime.now(UTC)
        ledger = CreditLedger(tmp_path / "anthropic")
        late = self.a_grant(taken_at=now, share_id="a" * 32)
        early_b = self.a_grant(taken_at=now - timedelta(minutes=1), share_id="b" * 32)
        early_c = self.a_grant(taken_at=now - timedelta(minutes=1), share_id="c" * 32)
        for grant in (late, early_c, early_b):
            ledger.add_share(grant)
        try:
            shares: List[CreditGrant] = ledger.live_shares()
            assert shares == [early_b, early_c, late]
        finally:
            for grant in (late, early_c, early_b):
                ledger.remove_share(grant)

    def test_the_share_of_a_killed_process_is_dropped(self, tmp_path: Path) -> None:
        folder = tmp_path / "anthropic"
        ledger = CreditLedger(folder)
        proc = subprocess.Popen([sys.executable, "-c", self.SCRIPT, str(folder)], stdout=subprocess.PIPE, text=True)
        try:
            assert proc.stdout is not None
            assert proc.stdout.readline().strip() == "added"
            shares = ledger.live_shares()
            assert len(shares) == 1
            share_id = shares[0].share_id
            proc.kill()
            proc.wait()
            assert ledger.live_shares() == []
            assert not (folder / "shares" / f"{share_id}.json").exists()
            assert not (folder / "shares" / f"{share_id}.lock").exists()
        finally:
            proc.kill()
            proc.wait()
