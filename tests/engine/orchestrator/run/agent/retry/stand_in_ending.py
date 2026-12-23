from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path

if __name__ == "__main__":
    counter = Path(sys.argv[1])
    mode = sys.argv[2]
    prompt = sys.stdin.read()
    prompts = counter.with_suffix(".prompts")
    with prompts.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(prompt) + "\n")
    runs = len(prompts.read_text(encoding="utf-8").splitlines())
    counter.write_text(str(runs), encoding="utf-8")
    if runs == 1:
        (Path.cwd() / "src" / "app.py").write_text("print('EARLIER-WORK-9917')\n", encoding="utf-8")
    endings = {
        "turns-once": "Error: max turns reached. EARLIER-NOTES-5512",
        "context-once": "Error: the prompt is too long. EARLIER-NOTES-5512",
        "turns-always": "Error: max turns reached. EARLIER-NOTES-5512",
    }
    stops = runs == 1 or mode == "turns-always"
    if mode in endings and stops:
        print(endings[mode])
    else:
        print('{"status": "done", "note": "ANSWERED-6630"}')
