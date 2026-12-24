"""Run a ticket workflow script under node with stand-in agents, and read what it asked of each agent.

The workflow scripts run in the Workflow tool, which no test can start. ``simulate`` runs the script's body as an async
function with ``agent``, ``log`` and ``phase`` replaced: each agent answers from ``ANSWERS`` below, and a runner answers
a batched command line as the shell would, step by step, from the outputs and exit codes the test gives, skipping a step
whose ``when`` guard names a step that failed, then the closing ``HS_DONE`` line. A command given a list of outputs
answers with the next one at each run, then keeps the last. It returns the workflow's result, every agent call and every
log.
``replies`` replaces the runner's first answers, one per runner call, so that a test can make a runner report nothing:
``"shell"`` in it answers as the shell would, and ``{"throws": "<message>"}`` ends the runner without a result.
"""

from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

TICKET = "T9.99"
RUN = ".claude/workflows/ticket-run.js"
PLAN = ".claude/workflows/ticket-plan.js"
TREE = "a" * 40
STEPS = Dict[str, Dict[str, JsonValue]]
SIMULATOR = r"""
const fs = require('fs')
const [path, input] = process.argv.slice(2)
const given = JSON.parse(fs.readFileSync(input, 'utf8'))
const source = fs.readFileSync(path, 'utf8').replace(/^export const meta/m, 'const meta')
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const calls = []
const logs = []
const replies = given.replies || []
function runnerAnswer(prompt) {
  const line = prompt.split('\n')[0]
  const guard = String.raw`(?:if ((?:\[ "\$HS_E_\w+" = 0 \](?: && )?)+); then )?`
  const found = new RegExp(guard + String.raw`echo "HS_STEP=(\w+)"; \( ([^]*?) \) 2>&1; HS_E_`, "g")
  const exits = {}
  const output = []
  let m
  while ((m = found.exec(line)) !== null) {
    const guards = m[1] ? [...m[1].matchAll(/HS_E_(\w+)/g)].map(g => g[1]) : []
    if (guards.some(g => exits[g] !== 0)) continue
    const name = m[2]
    const command = m[3]
    const key = Object.keys(given.commands).find(k => command.includes(k))
    let step = key ? given.commands[key] : { exit: 0, output: [] }
    if (Array.isArray(step)) step = step.length > 1 ? step.shift() : step[0]
    exits[name] = step.exit
    output.push(`HS_STEP=${name}`, ...step.output, `HS_EXIT_CODE=${name}:${step.exit}`)
  }
  if (line.includes('echo "HS_DONE"')) output.push('HS_DONE')
  return { exit_code: 0, output }
}
async function agent(prompt, opts) {
  opts = opts || {}
  calls.push({ prompt, agentType: opts.agentType || '', label: opts.label || '', schema: opts.schema || null })
  if (opts.agentType === 'runner') {
    const reply = replies.length ? replies.shift() : 'shell'
    if (reply && reply.throws) throw new Error(reply.throws)
    return reply === 'shell' ? runnerAnswer(prompt) : reply
  }
  const queue = given.answers[opts.agentType]
  if (Array.isArray(queue)) return queue.length > 1 ? queue.shift() : queue[0]
  return queue === undefined ? 'ok' : queue
}
const body = new AsyncFunction('args', 'agent', 'log', 'phase', 'parallel', 'pipeline', source)
body(given.args, agent, m => logs.push(String(m)), () => {}, null, null)
  .then(result => process.stdout.write(JSON.stringify({ result, calls, logs })))
  .catch(error => process.stdout.write(JSON.stringify({ error: String(error && error.stack || error), calls, logs })))
"""
DONE: Dict[str, JsonValue] = {
    "status": "done",
    "worktree": "/tmp/w",
    "files_changed": [],
    "checks": [],
    "assumptions": [],
    "decisions": [],
}
ANSWERS: Dict[str, JsonValue] = {
    "test-writer": DONE,
    "implementer": DONE,
    "frontend-implementer": DONE,
    "doc-writer": DONE,
    "verifier": {"passed": True, "failures": []},
    "reviewer": {"verdict": "approve", "findings": [], "resolved": [], "assumptions_accepted": [], "note": "Fine."},
    "integrator": {"integrated": ["K01"], "conflicts_resolved": ["x.py"], "blocked": [], "tree": TREE},
}
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K01", "title": "Tests", "agent": "test-writer", "depends_on": [], "files": ["tests/a.py"], "wave": 1},
    {"id": "K02", "title": "Code", "agent": "implementer", "depends_on": ["K01"], "files": ["src/a.py"], "wave": 2},
]


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def step(output: List[str], exit_code: int = 0) -> Dict[str, JsonValue]:
    return {"exit": exit_code, "output": list(output)}


def gate_commands(**changes: Dict[str, JsonValue]) -> STEPS:
    """Return the outputs of every command of the run gate of an approved plan, with ``changes`` by command."""
    commands: STEPS = {
        "grep -m1": step(["**Plan:** 🟢 Approved"]),
        "--parts": step(["1"]),
        "plan.py outline": step([json.dumps(TASKS)]),
        "ticket_tree.py status": step([json.dumps({"integrated": [], "tree": ""})]),
        "review-findings.json": step(["cat: no such file"], 1),
        "check_plan.py": step([]),
        "tickets.py check": step(["✅ T9.99 can start."]),
        "ticket_tree.py prepare": step([json.dumps({"home": "/main", "tree": TREE})]),
        "board.py move": step([]),
        "ticket_tree.py integrate": step([json.dumps({"integrated": ["K01"], "refused": [], "tree": TREE})]),
        "ticket_tree.py docs": step([]),
        "progress.py": step([]),
    }
    commands.update(changes)
    return commands


def simulate(
    tmp_path: Path,
    workflow: str,
    commands: STEPS,
    answers: Dict[str, JsonValue],
    args: JsonValue = TICKET,
    replies: Optional[List[JsonValue]] = None,
) -> Dict[str, JsonValue]:
    given = tmp_path / "given.json"
    answered = {**ANSWERS, **answers}
    given.write_text(
        json.dumps({"args": args, "commands": commands, "answers": answered, "replies": replies or []}),
        encoding="utf-8",
    )
    script = tmp_path / "simulator.js"
    script.write_text(SIMULATOR, encoding="utf-8")
    result = subprocess.run(
        ["node", str(script), str(repo_root() / workflow), str(given)],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    ran: Dict[str, JsonValue] = json.loads(result.stdout)
    assert "error" not in ran, ran.get("error")
    return ran


def calls_of(ran: Dict[str, JsonValue], agent_type: str) -> List[Dict[str, JsonValue]]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [call for call in calls if isinstance(call, dict) and call.get("agentType") == agent_type]


def js_function(workflow: str, name: str) -> str:
    """Return the source of one top-level function of a workflow script."""
    text = (repo_root() / workflow).read_text(encoding="utf-8")
    found = re.search(rf"^(async )?function {name}\(.*?^\}}", text, re.MULTILINE | re.DOTALL)
    assert found is not None, name
    return found.group(0)


def js_constant(workflow: str, name: str) -> str:
    text = (repo_root() / workflow).read_text(encoding="utf-8")
    found = re.search(rf"^const {name} = .*$", text, re.MULTILINE)
    assert found is not None, name
    return found.group(0)
