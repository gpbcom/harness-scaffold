export const meta = {
  name: 'ticket-run',
  description: 'Run an approved ticket plan in the main checkout, on the branch feature/tickets shared by every running ticket: parallel waves handed off uncommitted, integration, verification, review, EXPLAIN.md and IMPLEMENTATION.md, then stop for the person to review the code; once they approve the push, one commit pushed with its pull request to develop, merged by GitHub once CI passes',
  whenToUse: 'After the person approved docs/tickets/<ID>/PLAN.md, for example /ticket-run T1.07, or /ticket-run T1.07 --force to start despite the start rule (TKT rules in .claude/rules/tickets.md). Run it again after setting "**Push:** 🟢 Approved" in PLAN.md to push the reviewed code (TKT-18). Several tickets may run at once (TKT-16)',
  phases: [
    { title: 'Gate', detail: 'refuse unless PLAN.md is approved and the start rule holds; put the main checkout on feature/tickets' },
    { title: 'Waves', detail: 'workers in their own worktrees, at most 8 at once, hand off uncommitted; integrator applies each wave' },
    { title: 'Verify', detail: 'verifier runs every check; owners fix failures, at most twice' },
    { title: 'Review', detail: 'reviewer gates the diff; owners fix findings, at most twice' },
    { title: 'Finish', detail: 'EXPLAIN.md, IMPLEMENTATION.md, REVIEW.md, PROGRESS.md, then stop for the person to review the code; once approved, the single commit pushed with its pull request' },
  ],
}

const RAW = String(typeof args === 'string' ? args : (args && args.ticket) || '').trim()
const ID = RAW.split(/\s+/)[0]
// TKT-16: --force starts the ticket although the start rule finds a problem (the person decides, and it is logged).
const FORCE = /(^|\s)--force(\s|$)/.test(RAW) || Boolean(args && typeof args === 'object' && args.force)
if (!/^T\d{1,2}\.\d{2}$/.test(ID)) throw new Error('Usage: /ticket-run T1.07 [--force] (a ticket ID of the roadmap)')
// D43, D47: the constants are read from .claude/harness.json at the gate; these are today's values, used only when it gives none.
const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2 }
let MAX_PARALLEL = DEFAULT_WORKFLOW.max_parallel
let MAX_FIX_ROUNDS = DEFAULT_WORKFLOW.max_fix_rounds
// REQ-T06-18: every agent call is logged once, when it ends. The calls made before the settings are read (the gate's
// runner) wait in pendingSteps and are logged right after the gate returns.
let stepSettings = null
const pendingSteps = []
const NOT_KNOWN = 'not known'
function stepRecordOf(agentType, label) {
  const known = stepSettings || { agents: {}, catalogue: {} }
  const agents = known.agents && typeof known.agents === 'object' ? known.agents : {}
  const catalogue = known.catalogue && typeof known.catalogue === 'object' ? known.catalogue : {}
  const entry = agents[agentType] && typeof agents[agentType] === 'object' ? agents[agentType] : {}
  const tiers = catalogue.tiers && typeof catalogue.tiers === 'object' ? catalogue.tiers : {}
  const tier = typeof entry.tier === 'string' && entry.tier ? entry.tier : NOT_KNOWN
  const reasoning = typeof entry.reasoning === 'string' && entry.reasoning ? entry.reasoning : NOT_KNOWN
  const model = tier !== NOT_KNOWN && typeof tiers[tier] === 'string' && tiers[tier] ? tiers[tier] : NOT_KNOWN
  return { label: label || agentType, agent: agentType, tier, model, reasoning }
}
function logStep(agentType, label) {
  const r = stepRecordOf(agentType, label)
  log(`Step ${r.label}: agent ${r.agent}, tier ${r.tier}, model ${r.model}, reasoning ${r.reasoning}`)
}
// Every agent(...) call of the run goes through this one recording function: it replaces the agent the Workflow tool
// gives, so that no call site, prompt, label, schema or result changes. Where the tool does not allow it, the steps are
// run unrecorded rather than the run stopped.
const runAgent = agent
async function recordedAgent(prompt, opts) {
  const result = await runAgent(prompt, opts)
  const kind = (opts && opts.agentType) || 'agent'
  if (stepSettings) logStep(kind, opts && opts.label)
  else pendingSteps.push([kind, opts && opts.label])
  return result
}
try { agent = recordedAgent } catch (error) { log('Steps are not recorded: the agent function cannot be replaced.') }
function settingsOf(lines) {
  const read = jsonOf(lines)
  const named = read && typeof read === 'object' && read.workflows && typeof read.workflows === 'object' ? read.workflows['ticket-run'] : null
  const found = named && typeof named === 'object'
  if (!found) log(`Workflow settings not read from .claude/harness.json: today's values are used (D47)`)
  const bounds = { max_parallel: 1, max_fix_rounds: 0 }
  const workflow = {}
  for (const key of Object.keys(bounds)) {
    workflow[key] = found && Number.isInteger(named[key]) && named[key] >= bounds[key] ? named[key] : DEFAULT_WORKFLOW[key]
  }
  const object = v => (v && typeof v === 'object' && !Array.isArray(v) ? v : {})
  return { workflow, agents: found ? object(read.agents) : {}, catalogue: found ? object(read.catalogue) : {} }
}
function applySettings(lines) {
  stepSettings = settingsOf(lines)
  MAX_PARALLEL = stepSettings.workflow.max_parallel
  MAX_FIX_ROUNDS = stepSettings.workflow.max_fix_rounds
  for (const [kind, label] of pendingSteps.splice(0)) logStep(kind, label)
}

// TKT-18: the person reviews the code before anything is committed or pushed. The run that finishes the work stops with
// this line in PLAN.md, under the plan's status line; the person changes it to PUSH_APPROVED and runs /ticket-run again.
const PUSH_AWAITING = '**Push:** 🟡 Awaiting code review'
const PUSH_APPROVED = '**Push:** 🟢 Approved'
// TKT-10: the timings are written by the main checkout's progress.py, which finds every run's transcripts and writes
// into the ticket's home (the main checkout, or the worktree of a ticket started before TKT-16).
const PROGRESS_PY = `python3 "$(git worktree list --porcelain | sed -n '1s/^worktree //p')/.claude/scripts/reports/progress.py"`
const TIMINGS = `${PROGRESS_PY} timings --ticket ${ID} --write`
// TKT-14: an implementation choice where a reasonable alternative existed, for IMPLEMENTATION.md.
const DECISION = {
  type: 'object',
  properties: {
    choice: { type: 'string' }, alternatives: { type: 'array', items: { type: 'string' } },
    trade_off: { type: 'string' }, where: { type: 'string' },
  },
  required: ['choice', 'alternatives', 'trade_off', 'where'],
}
// TKT-5: workers never commit; they hand their changes off with ticket_tree.py handoff.
const RESULT = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'blocked', 'failed'] },
    worktree: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
    checks: { type: 'array', items: { type: 'string' } },
    assumptions: { type: 'array', items: { type: 'string' } },
    decisions: { type: 'array', items: DECISION },
    note: { type: 'string' },
    // TKT-19: the files of other tasks (most often a test of wave 1) that are wrong and stop this task.
    blocked_by: {
      type: 'array',
      items: { type: 'object', properties: { file: { type: 'string' }, problem: { type: 'string' } }, required: ['file', 'problem'] },
    },
  },
  required: ['status', 'worktree', 'files_changed', 'checks', 'assumptions', 'decisions'],
}
const MERGE = {
  type: 'object',
  properties: {
    integrated: { type: 'array', items: { type: 'string' } },
    conflicts_resolved: { type: 'array', items: { type: 'string' } },
    blocked: { type: 'array', items: { type: 'string' } },
    // TKT-19: the hand-offs ticket_tree.py integrate refused as a whole, each with the paths out of its task's scope.
    blocked_handoffs: {
      type: 'array',
      items: {
        type: 'object',
        properties: { task: { type: 'string' }, blocked_by: RESULT.properties.blocked_by },
        required: ['task', 'blocked_by'],
      },
    },
    // L-69: the existing files of other tasks of the plan that integrate left out of an applied hand-off.
    sent: {
      type: 'array',
      items: {
        type: 'object',
        properties: { task: { type: 'string' }, file: { type: 'string' }, owner: { type: 'string' }, problem: { type: 'string' } },
        required: ['task', 'file', 'owner', 'problem'],
      },
    },
    tree: { type: 'string' },
    home: { type: 'string' },
    pull_request: { type: 'string' },
  },
  required: ['integrated', 'blocked', 'tree'],
}
const VERDICT = {
  type: 'object',
  properties: {
    passed: { type: 'boolean' },
    failures: {
      type: 'array',
      items: {
        type: 'object',
        properties: { check: { type: 'string' }, file: { type: 'string' }, detail: { type: 'string' }, environment: { type: 'boolean' } },
        required: ['check', 'file', 'detail'],
      },
    },
    not_applicable: { type: 'array', items: { type: 'string' } },
    // TKT-6 (L-214): which selection checks.py ran, "full" or "selected" with its test paths, as its verdict names it.
    selection: { type: 'string' },
  },
  required: ['passed', 'failures'],
}
const CHECK = {
  type: 'object',
  properties: { passed: { type: 'boolean' }, problems: { type: 'array', items: { type: 'string' } } },
  required: ['passed', 'problems'],
}
// L-31: a step that runs one deterministic command goes to the runner agent, which only runs that command and reports
// its exit code and output. The workflow decides from them, never from an agent's reading: the verifier, whose own job
// is running checks.py, once returned the ticket's test failures as a refusal of the start rule.
const RUN = {
  type: 'object',
  properties: { exit_code: { type: 'integer' }, output: { type: 'array', items: { type: 'string' } } },
  required: ['exit_code', 'output'],
}
// L-35: the runner gets one command line, with its folder as a cd in front, never a sentence asking it to find the folder.
// L-40: the Bash tool shows no exit code when a command succeeds, so the runner guessed 1 from a warning. Each command
// prints its own exit code after its output, and that number decides, never the runner's reading.
// LV-P0-04: the workflow API runs no shell command without an agent, and each runner step cost at least 71k tokens for
// one command (404 steps in P0). So every fixed command of one gate runs in ONE runner step: each between its own
// HS_STEP= and HS_EXIT_CODE=<name>: lines, its stderr with its stdout, and each verdict is still its own exit code.
// A step with `when` runs only if every step it names exited 0 (the shell decides, from the codes it printed).
const EXIT_MARK = 'HS_EXIT_CODE='
const STEP_MARK = 'HS_STEP='
// TKT-7, L-112: the line a batch prints last, after every step. A runner's answer counts only when it holds it: a
// runner that answers in the same turn as its Bash call, before the result has come back, cannot have it.
const DONE_MARK = 'HS_DONE'
function stepLine(step) {
  const run = `echo "${STEP_MARK}${step.name}"; ( ${step.command} ) 2>&1; HS_E_${step.name}=$?; echo "${EXIT_MARK}${step.name}:$HS_E_${step.name}"`
  if (!step.when || !step.when.length) return run
  return `if ${step.when.map(n => `[ "$HS_E_${n}" = 0 ]`).join(' && ')}; then ${run}; fi`
}
function batchLine(dir, steps) {
  const body = [...steps.map(stepLine), `echo "${DONE_MARK}"`].join('; ')
  return dir ? `cd ${JSON.stringify(dir)} && { ${body}; }` : body
}
// Each step's output and exit code, read from the marks only; a step whose marks are missing has exit_code null and
// never passes. A single command whose closing mark is missing falls back on the runner's exit_code, as before.
function parseSteps(lines, names, reported) {
  const out = {}
  let current = null
  for (const raw of lines) {
    const l = String(raw)
    if (l.trim() === DONE_MARK) { current = null; continue }
    const start = l.trim().startsWith(STEP_MARK) ? l.trim().slice(STEP_MARK.length) : null
    if (start !== null && names.includes(start)) { current = start; out[current] = { exit_code: null, output: [] }; continue }
    const end = l.match(/HS_EXIT_CODE=([A-Za-z0-9_]+):(\d+)/)
    if (end && out[end[1]]) { out[end[1]].exit_code = Number(end[2]); current = null; continue }
    if (current) out[current].output.push(l)
  }
  for (const n of names) if (!out[n]) out[n] = { exit_code: null, output: [], ran: false }
  if (names.length === 1 && out[names[0]].exit_code === null && Number.isInteger(reported)) out[names[0]].exit_code = reported
  return out
}
function verdictOf(step, expect) {
  const passed = step.exit_code === expect.exit && (!expect.quiet || step.output.length === 0)
  return { passed, problems: step.output, exit_code: step.exit_code }
}
// TKT-7: the steps the shell must have run, whose marks the runner did not report: every step without a guard, and
// every guarded step whose guards all exited 0. A step whose guard failed was rightly skipped.
function unreportedOf(parsed, steps) {
  return steps
    .filter(s => (s.when || []).every(n => parsed[n] && parsed[n].exit_code === 0))
    .map(s => s.name)
    .filter(n => parsed[n].ran === false || parsed[n].exit_code === null)
}
// TKT-7, L-177: why the steps that print a JSON list (``json: 'list'``), exited 0, had their output relayed so that it
// no longer reads as one, each as "<step> so that ...". T7.05's push run stopped twice at its gate while plan.py outline
// printed clean lists: the haiku runner of part 11/11 dropped the leading [ of its one-task list, then the runner of
// part 6/11 added a " after the closing ]. Such an answer is refused like a silence, so the part's runner is asked again.
// L-215: a step that prints a list of plan tasks (``json: 'tasks'``) is refused too when a task of it lost a field the
// run reads (``taskFlawOf``): in T9.28 the runner of outline part 1/2 dropped the "wave" of K14, and the run skipped
// every wave.
function garbledOf(parsed, steps) {
  return steps
    .filter(s => (s.json === 'list' || s.json === 'tasks') && parsed[s.name] && parsed[s.name].exit_code === 0)
    .map(s => {
      const read = jsonOf(parsed[s.name].output)
      if (!Array.isArray(read)) return `${s.name} so that it does not read as a JSON list`
      const flaw = s.json === 'tasks' ? read.map(taskFlawOf).find(Boolean) : ''
      return flaw ? `${s.name} so that ${flaw}` : ''
    })
    .filter(Boolean)
}
// TKT-7, L-215: what a task of a plan outline lacks of the fields the run reads, or '' when it has them all: a string
// id, title and agent, an integer wave of at least 1, a depends_on list, and files as a list or grouped by folder in
// an object. In T9.28's run the runner of outline part 1/2 relayed a valid JSON list without the "wave" of K14: the
// number of waves became NaN, no wave ran, and the run went to its review with no task integrated.
function taskFlawOf(task) {
  if (!task || typeof task !== 'object' || Array.isArray(task)) return `a task is ${JSON.stringify(task)}, not an object`
  if (typeof task.id !== 'string' || !task.id) return 'a task has no string id'
  const name = `task ${task.id}`
  for (const field of ['title', 'agent']) if (typeof task[field] !== 'string') return `${name} has no string ${field}`
  if (!Number.isInteger(task.wave) || task.wave < 1) return `${name} has no integer wave of at least 1`
  if (!Array.isArray(task.depends_on)) return `${name} has no depends_on list`
  if (!task.files || typeof task.files !== 'object') return `${name} has no files, as a list or an object`
  return ''
}
// TKT-7, L-112: why a runner's answer is refused, or '' when it counts. A batch prints a mark first and DONE_MARK last,
// so an answer with neither came before its command's result: the T5.28 gate's runner called Bash and StructuredOutput
// in the same turn, twice, and gave {"exit_code": 0, "output": []} while the command printed many lines. An answer with
// marks but no DONE_MARK was cut short, and one with DONE_MARK but without the marks of a step that ran left it out.
function silenceOf(ran, lines, missing) {
  if (!ran) return 'ended without its result'
  const text = lines.map(l => String(l).trim())
  if (!text.includes(DONE_MARK)) {
    return text.some(l => l.includes(STEP_MARK) || l.includes(EXIT_MARK))
      ? `cut its output short before its closing ${DONE_MARK} line`
      : 'answered before its command had finished'
  }
  return missing.length ? `left out the marks of ${missing.join(', ')}` : ''
}
// TKT-7: a runner that reports nothing (no result, an empty output, lines without the marks of the steps the shell ran,
// or no DONE_MARK) did not report: that is never a verdict. A T1.39 gate got {"exit_code": 0, "output": []} and stopped
// on "Plan not approved" although the plan was approved. Its step runs again, the same command line for a new runner
// (every harness command can run again, TKT-23), at most RUNNER_ATTEMPTS times in all, each retry told why the answer
// before it was refused; then null, and RUNNER_SILENCES[label] holds what each attempt did, for the caller's report.
// A runner that ends without its structured result makes agent() throw: that is a silence too, never the end of the
// run. The prompt gives the Bash call its time limit: without one, Claude Code moves the command to the background
// after two minutes, and stops it with the runner. T4.14's integration was cut off that way and its run ended.
// L-112: the prompt says to answer only in a later turn than the Bash call, once its result has come back.
// L-185 (T5.26, 2026-12-25): opts.attempts lowers the attempts of a step whose answer only spares a stop, such as the
// blocker claims: a command whose output is too large for the runner is cut again at every attempt, many minutes each.
const RUNNER_TIMEOUT_MS = 1800000
const RUNNER_ATTEMPTS = 3
const RUNNER_SILENCES = {}
async function runSteps(dir, steps, opts) {
  const label = (opts && opts.label) || 'a step'
  const attempts = (opts && opts.attempts) || RUNNER_ATTEMPTS
  const agentOpts = { ...opts }
  delete agentOpts.attempts
  const prompt =
    `Run exactly this one command line, in one Bash call, and nothing else: ${batchLine(dir, steps)}\n` +
    `Give that Bash call timeout: ${RUNNER_TIMEOUT_MS}, never run_in_background, and wait for it to end: it may take many minutes.\n` +
    `Make that Bash call alone in its turn. Call StructuredOutput only in a later turn, once the Bash result has come back, never in the same turn as the Bash call: an answer without the ${DONE_MARK} line the command prints last is refused.\n` +
    `Report every line it printed, in order, the ${STEP_MARK}, ${EXIT_MARK} and ${DONE_MARK} lines included, and in exit_code the number after the last ${EXIT_MARK}.`
  const silences = []
  for (let attempt = 1; attempt <= attempts; attempt++) {
    const refused = silences.length
      ? `\nThe runner before you ${silences[silences.length - 1]}, and its answer was refused. Wait for the Bash result, then answer in your next turn.`
      : ''
    let ran = null
    try {
      ran = await agent(prompt + refused, { agentType: 'runner', schema: RUN, ...agentOpts })
    } catch (error) {
      log(`The runner of ${label} ended without a result: ${String((error && error.message) || error)}`)
    }
    const lines = ran && Array.isArray(ran.output) ? ran.output : []
    const parsed = parseSteps(lines, steps.map(s => s.name), ran ? ran.exit_code : null)
    const garbled = garbledOf(parsed, steps)
    const silence =
      silenceOf(ran, lines, unreportedOf(parsed, steps)) ||
      (garbled.length ? `relayed the output of ${garbled.join(', ')}` : '')
    if (!silence) {
      delete RUNNER_SILENCES[label]
      return parsed
    }
    silences.push(silence)
    log(`The runner of ${label} ${silence}: its answer is refused (attempt ${attempt} of ${attempts})`)
  }
  RUNNER_SILENCES[label] = silences
  return null
}
// TKT-7, L-112: what a runner refused at every attempt did, for a stop message: "answered before its command had
// finished, 3 times", or each attempt in order when they differ.
function silenceText(silences) {
  const list = silences || []
  if (!list.length) return 'gave no answer'
  return list.every(s => s === list[0]) ? `${list[0]}, ${list.length} times` : list.join(', then ')
}
// LV-P0-09, TKT-10: a text given to a command as one shell word, in single quotes, each quote of its own written '\''.
// The rows of the Events table hold quotes, $ and backticks (file names, commands, findings): in double quotes the
// shell would expand them. A row is put on one line first, because the runner gets one command line (L-35).
function shellQuote(text) {
  return `'${String(text).replace(/\s+/g, ' ').trim().replace(/'/g, "'\\''")}'`
}
async function runExactly(dir, command, expect, opts) {
  const ran = await runSteps(dir, [{ name: 'command', command }], opts)
  return ran ? verdictOf(ran.command, expect) : null
}
// The JSON a ticket_tree.py or plan.py command printed: the whole output, else its last line that parses.
function jsonOf(lines) {
  const text = lines.join('\n').trim()
  try { return JSON.parse(text) } catch (error) { /* a note before the JSON: try each line */ }
  for (const l of [...lines].reverse()) {
    const t = String(l).trim()
    if (!t.startsWith('{') && !t.startsWith('[')) continue
    try { return JSON.parse(t) } catch (error) { /* not this line */ }
  }
  return null
}
const REVIEW = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['approve', 'changes'] },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          file: { type: 'string' }, rule: { type: 'string' }, change: { type: 'string' },
          severity: { type: 'string', enum: ['blocking', 'follow-up'] },
        },
        required: ['file', 'rule', 'change', 'severity'],
      },
    },
    resolved: { type: 'array', items: { type: 'string' } },
    assumptions_accepted: { type: 'array', items: { type: 'string' } },
    note: { type: 'string' },
  },
  required: ['verdict', 'findings', 'assumptions_accepted', 'note'],
}

// Run fn over items with at most n agents at once (TKT-4).
async function limited(items, n, fn) {
  const out = []
  let next = 0
  async function worker() {
    while (next < items.length) {
      const k = next++
      out[k] = await fn(items[k], k)
    }
  }
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, worker))
  return out
}

const progress = []
// TKT-16: the running tickets share the main checkout (their home) and the branch feature/tickets, each touching only its
// own files and docs/tickets/<ID>/. A ticket that shares a mergeable file (pyproject.toml, a README...) with another one
// has its own worktree on feature/<ID>: prepare reports the home and the branch. Every agent but the workers works there.
let HOME = ''
let BRANCH = 'feature/tickets'
function homeText() {
  return BRANCH === 'feature/tickets' ? `the main checkout ${HOME || 'on feature/tickets'} (branch feature/tickets, shared with the other running tickets)`
    : `the ticket's own worktree ${HOME} (branch ${BRANCH}, this ticket's alone)`
}
function inHome(text) {
  return HOME
    ? `Work in ${homeText()}: run every command from there (cd ${HOME}), ` +
      `and change only this ticket's files and docs/tickets/${ID}/, never another ticket's uncommitted work. ${text}`
    : text
}
// The verifier runs checks.py once, in the foreground: a wait loop on `pgrep` and a pattern matched its own shell and
// waited 55 x 10 s at every check round of T0.14, and on 2026-12-01 a verifier relaunched `nohup checks.py` after its
// run was killed, on top of the first one's processes (TKT-27). A run that times out is an environment failure.
// TKT-6 (L-214): the first verify of a build run runs the whole suite; the later rounds run checks.py --select, which
// runs only what the files changed or failed since that full run reach (the engine suite took 19 to 31 minutes at each
// of about four and a half rounds per ticket).
// TKT-18: the push run passes --push. checks.py then reuses the code checks of the last verdict that passed while the
// ticket's own files and the checks' code are unchanged, even if develop moved, and CI runs the whole suite on the merge.
function verifyPrompt(mode) {
  const option = mode === 'selected' ? ' --select' : mode === 'push' ? ' --push' : ''
  const command = `python3 .claude/scripts/tickets/checks.py --ticket ${ID}${option}`
  return inHome(`Verify ticket ${ID}: ${command} checks only its own files. Run exactly that command. ` +
    'Run it once, in the foreground, in one Bash call with timeout 7200000, as your definition says; it may first wait for a heavy-work slot. ' +
    'Never run it again, in the background or otherwise: if the call times out, report it as one environment failure. ' +
    'Return every failure of its verdict as it printed it, one per offending file, each file its exact path: never merge, drop or shorten one (L-45). ' +
    'Return in selection the mode of its verdict\'s selection, with its test paths when it is selected.')
}
// The tree of the integrated, uncommitted work after the last integration (TKT-5): the confirm-fixes review diffs from it.
let currentTree = ''
function note(event, by, result) { progress.push(`| ${event} | ${by} | ${result} |`) }
// LV-P0-09, TKT-10: the rows noted during the run go to the 📝 Events table through progress.py event, in one runner
// step with the fixed commands that follow them (the timings), never through the scribe's hands: in P0 the scribe
// spent 136 steps and 29.38M haiku tokens on it. Each row is one --row, shell-quoted. TKT-11: a home whose progress.py
// has no event command yet (a ticket started before it) exits non-zero, and the scribe writes the rows as before.
function eventsCommand(rows) {
  return `${PROGRESS_PY} event --ticket ${ID} ${rows.map(r => `--row ${shellQuote(r)}`).join(' ')}`
}
async function recordEvents(rows, after, opts) {
  const steps = [...(rows.length ? [{ name: 'events', command: eventsCommand(rows) }] : []), ...after]
  if (!steps.length) return {}
  const ran = await runSteps(HOME, steps, opts)
  if (rows.length && (!ran || ran.events.exit_code !== 0)) {
    log(`progress.py event did not write the rows (exit ${ran ? ran.events.exit_code : '?'}): the scribe writes them (TKT-11)`)
    await agent(inHome(`Append to the Events table of docs/tickets/${ID}/PROGRESS.md these events (Event | By | Result), in this order: ${rows.join(' ')}` +
      (!ran && after.length ? ` Then run ${after.map(a => a.command).join(', then ')}.` : '')),
    { agentType: 'scribe', phase: opts.phase, label: `scribe events ${ID}` })
  }
  return ran || {}
}

// TKT-19 (T3.24, 2026-12-18): told only to stay within its files, the fixer K06 exempted its own enums.py from the guard
// test_language_name.py once adopt gave it that test, and K07 built the grammar module names at run time ("tree_sitter_" +
// a value) so that the test no longer saw the words. Both hid a design problem the test had found.
const GUARD_TESTS = 'A failing convention or guard test (a file of tests/convention/, or a test that walks the whole source tree) ' +
  'is never fixed by exempting a file from it, by changing the test, or by hiding the names it looks for (building them at run time, ' +
  'renaming to dodge the scanner): change the design of your own code, or set status to blocked and name the test in blocked_by (TKT-19).'
function workerPrompt(t, extra) {
  return `Ticket ${ID}, task ${t.id}: ${t.title}.\nThe ticket's work lives uncommitted in ${homeText()} (TKT-5, TKT-16), not in yours. ` +
    `First run python3 .claude/scripts/tickets/ticket_tree.py start --ticket ${ID} at the root of your worktree: it moves your worktree to the ticket's commit and copies that work in.\n` +
    `Files you may change: ${t.files.join(', ')}.\n` +
    (!/^K\d{2,}$/.test(t.id)
      ? `Brief: ${t.brief}\nDone when: ${t.done_when}\n`
      : `First read your brief and done-when exactly as approved: run python3 .claude/scripts/tickets/plan.py task --ticket ${ID} --id ${t.id} ` +
        `at the root of your worktree. Follow them as your brief.\n`) +
    (extra ? `\n${extra}\n` : '') +
    `If a file you may not change (for example a test written by another task) is wrong and stops you, never work around it ` +
    `(no shim, no skip): hand off what you did, set status to blocked and list each such file in blocked_by with exactly what to change (TKT-19).\n` +
    `${GUARD_TESTS}\n` +
    `Never commit, push or merge. Last, run python3 .claude/scripts/tickets/ticket_tree.py handoff --ticket ${ID} --task ${t.id} ` +
    `(again after any later change), and report your decisions (choice, alternatives, trade-off, file:line) for IMPLEMENTATION.md.`
}

// REQ-T06-12 (criteria 2 to 4): the verdict file is read in pages, each one runner step, and the failures are routed from
// it, not from the verifier's printed report. A file that cannot be read leaves the report in use (D47).
const VERDICT_PAGES_MAX = 50
async function verdictFromFile(phaseName) {
  const pages = []
  let offset = 0
  while (offset !== null && pages.length < VERDICT_PAGES_MAX) {
    const ran = await runExactly(HOME, `python3 .claude/scripts/tickets/checks.py --ticket ${ID} --page ${offset}`,
      { exit: 0, quiet: false }, { phase: phaseName, label: `verdict page ${offset}` })
    const body = ran && ran.passed ? jsonOf(ran.problems) : null
    if (!body || typeof body !== 'object' || Array.isArray(body) || !Array.isArray(body.checks)) return null
    const next = body.next_offset
    if (next !== null && !(Number.isInteger(next) && next > offset)) return null
    pages.push(body)
    offset = next
  }
  if (offset !== null || !pages.length) return null
  const checks = pages.flatMap(pg => pg.checks)
  const failures = checks.flatMap(c => (Array.isArray(c.failures) ? c.failures : []))
  const passed = pages[0].passed === true && !checks.some(c => c.status === 'failed' || c.status === 'timed-out')
  const notApplicable = checks.filter(c => c.status === 'skipped').map(c => `${c.name}: ${c.reason}`)
  log(`Verify: routed from verdict.json, ${failures.length} failure(s) in ${pages.length} page(s) (REQ-T06-12)`)
  const mode = typeof pages[0].mode === 'string' ? pages[0].mode : ''
  if (mode) log(`Verify: checks.py ran in ${mode} mode (TKT-18)`)
  const selection = pages[0].selection && typeof pages[0].selection === 'object' ? pages[0].selection : null
  return { passed, failures, not_applicable: notApplicable, mode, selection }
}
// TKT-6 (L-214): a selected round judged only what its changes reach. When one touched a module imported by more than
// one package (wide), or when what it ran is not known, the last full run no longer stands for the ticket: one more
// full run is made before the person's code review. A full round resets it; a fallback round of --select is full.
let wideSinceFull = false
let fullRuns = 0
function followSelection(verdict, mode) {
  if (!verdict) return
  const selection = verdict.selection && typeof verdict.selection === 'object' ? verdict.selection : null
  const ran = selection && (selection.mode === 'full' || selection.mode === 'selected') ? selection.mode : (mode === 'full' ? 'full' : 'unknown')
  if (ran === 'full') {
    fullRuns += 1
    wideSinceFull = false
  } else if (ran === 'unknown' || (Array.isArray(selection.wide) && selection.wide.length)) {
    wideSinceFull = true
  }
  const tests = selection && Array.isArray(selection.tests) ? selection.tests : []
  log(`Verify: ${ran === 'selected' ? `selected run of ${tests.length} test path(s): ${tests.join(', ')}` : ran === 'full' ? `full run${selection && selection.reason ? ` (${selection.reason})` : ''}` : 'selection not known'}` +
    `${selection && Array.isArray(selection.wide) && selection.wide.length ? `; wide: ${selection.wide.join(', ')}` : ''}`)
}
// REQ-T06-12: the verifier runs, then the verdict file decides; the verifier's report is the fallback. mode is 'full',
// 'selected' (checks.py --select, TKT-6) or 'push' (checks.py --push, TKT-18).
async function verify(label, phaseName, mode) {
  const reported = await agent(verifyPrompt(mode), { agentType: 'verifier', schema: VERDICT, phase: phaseName, label })
  if (!reported) return reported // a verifier that gave no report ran no checks.py: verdict.json may be an earlier tree's (TKT-6)
  const fromFile = await verdictFromFile(phaseName)
  const verdict = fromFile || reported
  if (!fromFile) log("Verify: verdict.json could not be read, the verifier's report is used (REQ-T06-12)")
  followSelection(verdict, mode)
  return verdict
}
// REQ-T06-10 (criterion 8): a problem kept for an owner that has not run yet waits here, and is added to that task's
// worker prompt when it runs, so that it fixes the problem as part of its own work instead of being asked twice.
const waiting = []
// The last wave started: a file of a later wave is not written yet, and after the waves every task has run.
let lastWave = 0
function keepWaiting(kept) {
  for (const k of kept) {
    if (!waiting.some(x => x.file === k.file && x.owner === k.owner && x.problem === k.problem)) waiting.push(k)
  }
}
function waitingFor(task) {
  const mine = waiting.filter(x => x.owner === task.id)
  if (!mine.length) return ''
  for (const x of mine) waiting.splice(waiting.indexOf(x), 1)
  return `Earlier tasks reported these problems in your files, fix them as part of your work: ` +
    mine.map(x => `${x.file}${x.problem ? ` (${x.problem})` : ''}`).join(' | ')
}
// REQ-T06-11 (bootstrap harness only, D34): an agent that ends without its result (its turns or its context ran out, and
// agent() returned an error text or nothing) is retried once, with its earlier work and the cause named; a second empty
// reply makes the task failed, never read as a pass. D47: an agent that returns its result is never retried.
const END_CAUSES = { turns: 'turn limit', context: 'out of context', unknown: 'turn limit or out of context, not told apart' }
function endCauseOf(reply) {
  if (reply && typeof reply === 'object' && typeof reply.status === 'string') return ''
  const text = typeof reply === 'string' ? reply : reply instanceof Error ? String(reply.message) : (JSON.stringify(reply) || '')
  if (/max[_ ]?turns|turn/i.test(text)) return END_CAUSES.turns
  if (/context|too long|token/i.test(text)) return END_CAUSES.context
  return END_CAUSES.unknown
}
function earlierWorkOf(reply, cause) {
  const notes = typeof reply === 'string' && reply ? ` Its notes: ${reply.slice(0, 2000)}` : ''
  return `Your first attempt ended without its result (${cause}). Its hand-off, if it made one, is pending under ` +
    `"$(git rev-parse --git-common-dir)/erp/${ID}/pending/", named after the task: apply it with git apply before going on, ` +
    `then hand off again with ticket_tree.py handoff.${notes}`
}
function failedResult(cause) {
  return { status: 'failed', worktree: '', files_changed: [], checks: [], assumptions: [], decisions: [], blocked_by: [], note: `ended without its result twice (${cause})` }
}
// L-195: the worktree a worker or worktree fixer names in its result, kept for the check of a claim it makes.
function treeKept(t, result) {
  workerTrees.set(t.id, result && typeof result.worktree === 'string' ? result.worktree : '')
  return result
}
// Runs one worker or worktree fixer; at most one retry for having no result. Returns { result, cause }.
async function askOnce(t, prompt, options, retryLabel) {
  const first = await agent(prompt(''), options)
  const cause = endCauseOf(first)
  if (!cause) return { result: treeKept(t, first), cause }
  log(`${t.id} ended without its result (${cause}): retried once with its earlier work (REQ-T06-11)`)
  note(`${t.id} ended without its result (${cause}): retried once with its earlier work`, 'workflow', '🔄')
  const second = await agent(prompt(earlierWorkOf(first, cause)), { ...options, label: retryLabel })
  if (!endCauseOf(second)) return { result: treeKept(t, second), cause }
  log(`${t.id} ended without its result twice (${cause}): failed, never read as a pass (REQ-T06-11)`)
  note(`${t.id} ended without its result twice (${cause}): failed`, 'workflow', '❌')
  return { result: failedResult(cause), cause }
}
async function runTasks(tasks, phaseName, extra) {
  return limited(tasks, MAX_PARALLEL, async t => {
    const more = [waitingFor(t), claimNoteFor(t)].filter(Boolean).join('\n')
    const base = more ? (extra ? `${extra}\n${more}` : more) : extra
    const ran = await askOnce(t, earlier => workerPrompt(t, [base, earlier].filter(Boolean).join('\n')), {
      agentType: t.agent, isolation: 'worktree', schema: RESULT, phase: phaseName, label: `${t.id} ${t.agent}`,
    }, `${t.id} ${t.agent} (retry)`)
    return { task: t, result: ran.result, cause: ran.cause }
  })
}

// LV-P0-05: ticket_tree.py integrate applies the hand-offs deterministically, and in P0 the sonnet integrator only ran
// it (302 steps, 64.39M tokens, 0.19 % of them output). The runner runs it; the integrator is called only when it stops
// (a conflict to resolve by hand, or any other refusal), with what it printed.
// TKT-19: integrate also refuses a hand-off's file of another task, or a new path outside the task's folders, with its
// reason; and it adds to the task (PLAN.md, 📝 Events) a new path under the task's own folders, listed under "added".
function refusedOf(printed) {
  return ((printed && printed.refused) || []).map(r => r.reason ? `${r.file} (${r.reason})` : `${r.file} (owned by ${r.owner})`)
}
// TKT-19 (2026-12-01): integrate never half-applies a hand-off. In T1.12 K27's router was applied without the module it
// imports (outside K27's files), and a fixer's edits to the importers of service/agent_run/ without the renames that
// made that folder: the tree no longer loaded. A hand-off with any path out of its task's scope is now refused as a
// whole, under "blocked_handoffs", and its task is blocked by those paths, as a worker reports it: a path another task
// owns goes to that owner before one retry, and a path no task owns stops the run for a plan change (L-44).
function blockHandOffs(results, merge, label) {
  for (const h of (merge && merge.blocked_handoffs) || []) {
    const r = results.find(x => x.task.id === h.task)
    if (!r) continue
    r.result = { ...r.result, status: 'blocked', blocked_by: h.blocked_by || [] }
    r.handOffRefused = true
    const files = r.result.blocked_by.map(b => b.file).join(', ')
    log(`Integrate (${label}): nothing of the hand-off of ${h.task} applied, out of its scope: ${files} (TKT-19)`)
    note(`Integrate (${label}): hand-off of ${h.task} refused as a whole, out of its scope: ${files}`, 'ticket_tree.py', '⛔')
  }
}
// The paths no task of the plan owns that block a fixer, or its refused hand-off: the run stops for a plan change once
// the round ends (L-44). T1.45 (2026-12-03): a fixer blocked by four erp_ci folders no task owned was not held, so the
// Verify phase ran a second 22-minute verifier round that could only fail the same way.
const planChanges = []
function stuckOf(results) {
  return results.filter(r => r.handOffRefused || (r.result && r.result.status === 'blocked')).flatMap(unownedBlockers)
}
function holdUnowned(stuck, label) {
  for (const u of stuck) {
    planChanges.push(u)
    heldNote(label, u)
  }
  return new Set(stuck.map(u => u.task))
}
// TKT-19 (T3.24, 2026-12-18): the event of a blocker that stops the run. A guard test (a convention test, or a test that
// walks the whole source tree) that adopt refused is named as such: it fails on the ticket's own code.
function heldNote(label, u) {
  if (u.behind) {
    note(`${label}: ${u.file} changed on origin/develop after the base of the shared branch: ${u.task} not retried, refresh the shared branch onto develop (TKT-16)`, 'workflow', '⛔')
    return
  }
  if (u.testsOnly) {
    note(`${label}: ${u.file} is no test, never given to the test-writer ${u.task}: plan change needed (TKT-4, TKT-11)`, 'workflow', '⛔')
    return
  }
  if (u.document) {
    note(`${label}: ${u.file} blocks ${u.task}, a document of the ticket never given to a task: ${u.task} not retried, plan change for the person to approve (TKT-11)`, 'workflow', '⛔')
    return
  }
  if (u.plan) {
    note(`${label}: ${u.file} was given to ${u.task}, and PLAN.md now fails check_plan.py: ${u.task} not retried, plan change needed (TKT-11)`, 'workflow', '⛔')
    return
  }
  if (u.guard) {
    note(`${label}: ${u.file} is a guard test that fails on the code of ${u.task}: never given to a fixer, plan change or design change needed`, 'workflow', '⛔')
    return
  }
  note(`${label}: ${u.file} blocks ${u.task} and no task of the plan owns it, plan change needed`, 'workflow', '⛔')
}
// LV-P0-02: a file no task of the plan owns that blocks a task is given to that task (ticket_tree.py adopt: appended
// to its files in PLAN.md, with a ➕ event), and the task is retried once, instead of stopping the run for a plan change:
// P0 stopped five times so, T0.06 and T0.07 on the README of a parent folder. A file another task owns, or another open
// ticket holds, is refused and still stops the run; so does a file given once that blocks the same task again. A
// derived file (a README graph, the importers map) blocks nothing: no ticket draws a graph, and integrate writes the map
// again (TKT-29, L-144). Returns the blockers that still stop the run.
// TKT-19 (T3.24, 2026-12-18): a guard test no task owns (a file of tests/convention/, or a test that walks the whole source
// tree) is refused with guard true and is never handed to a fixer: K06 was given test_language_name.py and exempted its
// own enums.py from it. The blocker comes back with guard set, and the run stops on it.
// TKT-11, L-178 (T7.07, 2026-12-24): a document of the ticket (PLAN.md, TICKET.md, PROGRESS.md, REVIEW.md, EXPLAIN.md,
// IMPLEMENTATION.md) that no task lists is refused with document true: K05 named PLAN.md as its blocker, adopt gave it
// the approved plan, and its retry changed another task's interface and files. The run stops for the person's change.
// TKT-29, L-92, L-144: adopt gives a README alone, its graph being derived and drawn when the phase ends, and checks the
// plan right after. T2.13 and T5.16 stopped at the push run's gate on a problem an adoption had given the plan.
// TKT-11, TKT-19 (T3.24, 2026-12-18): a problem the plan did not have before the adoption stops the run there, before the
// task's retry and before any other verifier or reviewer round: the blocker comes back with plan set to the problems.
// Only noting it let T3.24's review fixer K05 be retried with freeze_setup.py, which no task pinned an interface for, and
// packaging/, whose README no doc-writer owned: the run ended awaiting the person's code review with a plan the push
// gate refuses. The missing interface and the README's owner are changes to the approved plan that only the person
// approves (TKT-11), and no agent can write the interface without inventing it (TKT-8).
// TKT-19 (T3.28, 2026-12-18): a blocker whose problem names a failing test that another task of the plan owns is adopted
// with --present-only: a path that names no file or folder of the repository is then neither given nor a guard, but
// listed under absent, and the failing test goes back to its owner as any other blocking file (routeBlocker). K14 named
// tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt, a path the Python pack's skeleton writes into
// a user's project, adopt refused it as a guard test, and the run stopped although K07's test_unchanged.py was failing.
// TKT-19, L-135 (T6.06, 2026-12-21): before a file no task owns is given on a worker's word, the claim is checked, as
// passingGuards checks a guard test (L-133). K07 named verdict.py, "an enum outside enums.py, so tests/convention
// enum-placement and enum-unique fail": the file was unchanged from origin/develop, held a Pydantic model, and the
// convention tests passed in the home. adopt gave it to K07, the plan then failed check_plan.py (no task owned the
// README of the folder now touched), and the run stopped for a plan change the ticket never needed. Now
// ticket_tree.py unchanged tells whether the ticket and its hand-offs left the file as the ticket's base has it, and the
// check the problem names (a test path under tests/, else the blocker itself when it is a test) runs in the home, one
// fixed runner step (TKT-7). A file unchanged whose check passes is not given and stops nothing: the task is retried once
// with that fact, the failure being in its own files. A changed file, a failing check, a problem naming no check, or a
// refused hand-off (integrate's judgement, not a worker's word) is given as before (LV-P0-02); so is the file a task
// names again after that retry, since its own work may need it changed.
// TKT-7, TKT-19, L-185 (T5.26, 2026-12-25): a claim runs only a test file (its ::node dropped), a folder below a
// top-level suite (tests/<suite>/<folder>) or the convention suite, never tests/ or another whole suite. A worker named
// tests/ in its problem, the claim ran uv run pytest "tests" -q -n 2, the whole suite, whose 54.6 KB of output the runner
// could not relay: it answered exit_code -1 without the closing marks, and runSteps asked the same command again, many
// minutes each, until the run was stopped by hand. A claim is now asked once (attempts: 1): a runner that gives no
// exit code leaves the claim not disproved, the file goes to adopt as before, and the same command is never run again.
// TKT-19, L-195 (T5.27, 2026-12-28): a check that passes in the home ran without the blocked task's change, so it could
// never confirm a claim on a test the change itself makes fail. K16 added parity.md to the mkdocs navigation, as its
// brief asked, and named test_site.py, whose fixed TECHNICAL_PAGES list lacked the page: the test passed in the home,
// the claim was taken for disproved, K16 was retried with the same brief, blocked again, and the run stopped. Now a
// check that passes in the home runs again in the blocked task's own worktree, which holds its change (test -d first,
// in the same runner step). One that fails there confirms the claim (🔎): the file goes to adopt, which gives it to the
// task or refuses it and stops the run for the plan change naming it, never a retry with the same brief. One that
// passes there too still disproves the claim; so does a task whose worktree is gone or unnamed, which holds no change.
// A check with the change whose runner gives no exit code is asked once and leaves the claim not disproved (L-185).
const disproved = new Set()
const handedOff = new Set()
const claimNotes = new Map()
const unanswered = new Set()
const workerTrees = new Map()
const confirmedClaims = new Set()
function claimTarget(p) {
  if (/(^|\/)test_[^/]*\.py$/.test(p)) return true
  if (namesAFile(p)) return false
  return p.split('/').filter(Boolean).length > 2 || guardRunOf(`${p}/`) === p
}
function claimKey(u) {
  return `${u.task}\n${u.file}`
}
function disprovedClaim(u) {
  return disproved.has(claimKey(u)) && !given.has(claimKey(u))
}
function claimRunsOf(u) {
  const named = (String(u.problem || '').match(/tests\/[\w.\/:-]*/g) || [])
    .map(p => p.replace(/::.*$/, '').replace(/[.:\/-]+$/, ''))
    .filter(claimTarget)
  if (named.length) return [...new Set(named)]
  const own = guardRunOf(u.file)
  return own ? [own] : []
}
function claimCommandOf(u) {
  return `uv run pytest ${claimRunsOf(u).map(r => JSON.stringify(r)).join(' ')} -q -n 2`
}
// L-195: the worktree of the task's last result, which holds its change, or '' when it named none.
function claimTreeOf(u) {
  const tree = String(workerTrees.get(u.task) || '')
  return tree.startsWith('/') ? tree : ''
}
// L-195: the same check, run in the blocked task's worktree, with its change.
function changeCommandOf(u) {
  return `uv run --directory ${JSON.stringify(claimTreeOf(u))} pytest ${claimRunsOf(u).map(r => JSON.stringify(r)).join(' ')} -q -n 2`
}
// The note the task's next prompt carries, once: added by runTasks and runFixers.
function claimNoteFor(task) {
  const text = claimNotes.get(task.id) || ''
  claimNotes.delete(task.id)
  return text
}
async function disprovedClaims(stuck, label) {
  const asked = stuck.filter(u => !handedOff.has(claimKey(u)) && !disproved.has(claimKey(u)) && !confirmedClaims.has(claimKey(u)) && namesAFile(u.file) && claimRunsOf(u).length &&
    !unanswered.has(claimCommandOf(u)) && !(claimTreeOf(u) && unanswered.has(changeCommandOf(u))))
  if (!asked.length) return []
  const files = [...new Set(asked.map(u => u.file))]
  const checks = [...new Set(asked.map(claimCommandOf))]
  const trees = [...new Set(asked.map(claimTreeOf).filter(Boolean))]
  const changes = [...new Set(asked.filter(u => claimTreeOf(u)).map(changeCommandOf))]
  const changeOf = c => asked.find(u => claimTreeOf(u) && changeCommandOf(u) === c)
  const steps = [
    { name: 'unchanged', command: `python3 .claude/scripts/tickets/ticket_tree.py unchanged --ticket ${ID} ${files.map(f => `--path ${JSON.stringify(f)}`).join(' ')}` },
    ...checks.map((command, i) => ({ name: `claim${i}`, command, when: ['unchanged'] })),
    ...trees.map((tree, i) => ({ name: `tree${i}`, command: `test -d ${JSON.stringify(tree)}` })),
    ...changes.map((command, i) => {
      const u = changeOf(command)
      return { name: `change${i}`, command, when: ['unchanged', `claim${checks.indexOf(claimCommandOf(u))}`, `tree${trees.indexOf(claimTreeOf(u))}`] }
    }),
  ]
  const ran = await runSteps(HOME, steps, { phase: label, label: `blocker claims ${label}`, attempts: 1 })
  const exitOf = name => (ran && ran[name] ? ran[name].exit_code : null)
  const answered = c => ran && ran.unchanged && (ran.unchanged.exit_code !== 0 ||
    Number.isInteger(ran[`claim${checks.indexOf(c)}`].exit_code))
  // L-195: a check with the change is answered when its guards skipped it, or when it gave its exit code.
  const changeAnswered = c => {
    if (!ran || !ran.unchanged) return false
    const step = steps.find(s => s.command === c && s.name.startsWith('change'))
    return step.when.some(n => Number.isInteger(exitOf(n)) && exitOf(n) !== 0) || Number.isInteger(exitOf(step.name))
  }
  for (const c of [...checks.filter(x => !answered(x)), ...changes.filter(x => !changeAnswered(x))]) {
    unanswered.add(c)
    log(`${label}: the runner gave no exit code for the blocker claims step ${c} (${silenceText(RUNNER_SILENCES[`blocker claims ${label}`])}): ` +
      `the claim is not disproved and is not asked again (TKT-7, TKT-19)`)
  }
  const printed = ran && ran.unchanged ? jsonOf(ran.unchanged.output) : null
  const same = new Set(printed && Array.isArray(printed.unchanged) ? printed.unchanged.map(String) : [])
  const passing = new Set(checks.filter((c, i) => exitOf(`claim${i}`) === 0))
  // L-195: what the check gives with the task's change: 'fails', 'passes', 'none' (no worktree holds a change) or
  // 'unknown' (the runner gave no exit code).
  const withChange = u => {
    const tree = claimTreeOf(u)
    if (!tree) return 'none'
    const t = exitOf(`tree${trees.indexOf(tree)}`)
    if (Number.isInteger(t) && t !== 0) return 'none'
    const c = changeCommandOf(u)
    if (unanswered.has(c)) return 'unknown'
    const e = exitOf(`change${changes.indexOf(c)}`)
    return e === 0 ? 'passes' : Number.isInteger(e) ? 'fails' : 'unknown'
  }
  const homePasses = u => same.has(u.file) && passing.has(claimCommandOf(u))
  const confirmed = asked.filter(u => homePasses(u) && withChange(u) === 'fails')
  const found = asked.filter(u => homePasses(u) && ['passes', 'none'].includes(withChange(u)))
  for (const u of found) {
    disproved.add(claimKey(u))
    const check = claimCommandOf(u)
    const where = withChange(u) === 'passes' ? `passes in the ticket's home and in your own worktree, with your change` : `passes in the ticket's home`
    claimNotes.set(u.task, [claimNotes.get(u.task), `You named ${u.file} in blocked_by, but ${u.file} is unchanged from the ticket's base ` +
      `(HEAD of its home), no hand-off of this ticket changed it, and the check your problem names, ${check}, ${where}: ` +
      `the failure you saw is in your own files. Find it there and finish your work. Name ${u.file} in blocked_by again only if your own work ` +
      `needs a change to it, saying exactly what to change and why (TKT-19).`].filter(Boolean).join('\n'))
    note(`${label}: ${u.file} blocks ${u.task}, but ${u.file} is unchanged from the ticket's base and ${check} passes in its home: ` +
      `not given, ${u.task} retried once (TKT-19)`, 'workflow', '🔎')
  }
  for (const u of confirmed) {
    confirmedClaims.add(claimKey(u))
    note(`${label}: ${u.file} blocks ${u.task}, and ${claimCommandOf(u)} passes in its home but fails with the change of ${u.task} ` +
      `in its worktree: claim confirmed (TKT-19)`, 'workflow', '🔎')
  }
  for (const u of asked.filter(x => !found.includes(x) && !confirmed.includes(x))) {
    log(`${label}: ${u.file} blocks ${u.task}, and ${!same.has(u.file) ? 'the ticket changed it' : !passing.has(claimCommandOf(u))
      ? 'the check its problem names fails in the home' : 'its check with the change gave no exit code'}: the claim stands (TKT-19)`)
  }
  return found
}
const given = new Set()
// TKT-16, TKT-19, TKT-6, L-221 (T9.68, 2027-01-01): a blocker another open ticket holds (adopt's held) is that ticket's
// unfinished work, never this ticket's plan change. T9.68's K10 ran the convention tests in its worktree, which holds the
// shared checkout's uncommitted files, and named T9.71's new test_model_dict.py, written first (TKT-4) for a scanner not
// written yet, and test_broken_fixtures.py, which failed on T9.71's new fixture folder. adopt refused both as guard
// tests, and the run stopped in wave 3 for a plan change or design change T9.68 never needed: on its own tree, what CI
// checks, neither failed. Now adopt judges another ticket's hold before any guard, and such a blocker is dropped as a
// disproved claim is: not given, the run not stopped, the task retried once and told, in its note, that the file fails
// only on another open ticket's uncommitted work and must not be reported again or changed.
function otherTicketNote(file, holder) {
  const whose = holder ? `the open ticket ${holder} holds it (TKT-16), and it` : 'it'
  return `You named ${file} in blocked_by, but ${whose} fails only on another open ticket's uncommitted work in the shared checkout: ` +
    `it passes on this ticket's own tree (its own changes, onto origin/develop), which is what the checks and CI judge (TKT-6). ` +
    `Do not report ${file} in blocked_by again and do not change it: finish your own work (TKT-19).`
}
function heldElsewhere(u, holder, label) {
  disproved.add(claimKey(u))
  claimNotes.set(u.task, [claimNotes.get(u.task), otherTicketNote(u.file, holder)].filter(Boolean).join('\n'))
  note(`${label}: ${u.file} blocks ${u.task}, but the open ticket ${holder} holds it: not given, not a plan change, ` +
    `${u.task} retried once (TKT-16, TKT-19)`, 'ticket_tree.py', '🔄')
}
// TKT-19: a file inside the ticket's areas (adopt's in_areas) is never a reason to stop while it can still be given: the
// task it was given to is retried once, and once more when that retry fails on the same file (regivenOnce). Only a file
// outside the areas stops the run for the person at its second block (TKT-11).
const areaGifts = new Set()
const regivenOnce = new Set()
const notInRepository = new Set()
const planProblems = []
// TKT-19 (T9.71, 2027-01-01): a file adopt gave one task of a round and refused another task of the same round, as the
// first one's now, is no file no task owns. In T9.71's Verify K66 and the test-writer K56 were both blocked by
// tests/e2e/parity/team/test_worker.py; the adopt steps of the round ran one after the other, the first gave it to K66,
// the second refused it to K56 as K66's, and that refusal stopped the run for a plan change the plan no longer needed.
// Such a blocker is passed on (task and file, to the new owner): never kept, never given, and its problem is routed to
// that owner as any blocking file's (routeBlocker, now that the owner's files hold it).
const passedOn = new Map()
async function adoptUnowned(stuck, label) {
  const kept = stuck.filter(u => given.has(`${u.task}\n${u.file}`))
  const claimed = await disprovedClaims(stuck.filter(u => !kept.includes(u)), label)
  const groups = {}
  for (const u of stuck.filter(x => !kept.includes(x) && !claimed.includes(x))) {
    const checked = ownedTestsIn(u.problem, u.task).length > 0
    const key = `${u.task}\n${checked}`
    if (!groups[key]) groups[key] = { id: u.task, checked, items: [] }
    groups[key].items.push(u)
  }
  const list = Object.values(groups)
  if (!list.length) return kept
  const steps = list.map((g, i) => ({
    name: `adopt${i}`,
    command: `python3 .claude/scripts/tickets/ticket_tree.py adopt --ticket ${ID} --task ${JSON.stringify(g.id)} ` +
      [...new Set(g.items.map(u => u.file))].map(f => `--path ${JSON.stringify(f)}`).join(' ') + (g.checked ? ' --present-only' : ''),
  }))
  const ran = await runSteps(HOME, steps, { phase: label, label: `adopt ${label}` })
  const printedOf = list.map((g, i) => {
    const step = ran && ran[`adopt${i}`]
    const verdict = step ? verdictOf(step, { exit: 0, quiet: false }) : null
    return verdict && verdict.passed ? jsonOf(verdict.problems) : null
  })
  const givenHere = new Map(printedOf.flatMap(p => (p && Array.isArray(p.adopted) ? p.adopted : []))
    .map(a => [normalise(a.file), String(a.task)]))
  list.forEach((g, i) => {
    const id = g.id
    const printed = printedOf[i]
    if (!printed || !Array.isArray(printed.adopted)) { kept.push(...g.items); return }
    const refused = new Set((printed.refused || []).map(r => r.file))
    const ownedBy = new Map((printed.refused || []).filter(r => r.owner).map(r => [r.file, String(r.owner)]))
    const guards = new Map((printed.refused || []).filter(r => r.guard).map(r => [r.file, String(r.reason || '')]))
    const documents = new Map((printed.refused || []).filter(r => r.document).map(r => [r.file, String(r.reason || '')]))
    const behind = new Map((printed.refused || []).filter(r => r.behind).map(r => [r.file, String(r.reason || '')]))
    const testsOnly = new Map((printed.refused || []).filter(r => r.tests_only).map(r => [r.file, String(r.reason || '')]))
    const heldBy = new Map((printed.refused || []).filter(r => r.held).map(r => [r.file, String(r.owner || '')]))
    const derived = new Set(printed.derived || [])
    const absent = new Set(printed.absent || [])
    const problems = (printed.problems || []).map(String)
    for (const p of problems) {
      planProblems.push(p)
      note(`${label}: PLAN.md fails check_plan.py since ${id} was given its files: ${p}`, 'ticket_tree.py', '⚠️')
    }
    for (const a of printed.adopted) {
      const t = tasks.find(x => x.id === a.task)
      if (t && !t.files.includes(a.file)) t.files.push(a.file)
    }
    const inAreas = new Set(printed.in_areas || [])
    for (const u of g.items) {
      if (inAreas.has(u.file)) {
        areaGifts.add(`${u.task}\n${u.file}`)
        claimNotes.set(u.task, [claimNotes.get(u.task), `${u.file} is inside the ticket's areas and is yours now (ticket_tree.py adopt): ` +
          `make the change it needs yourself (TKT-19).`].filter(Boolean).join('\n'))
      }
      if (absent.has(u.file)) {
        notInRepository.add(u.file)
        note(`${label}: ${u.file} blocks ${u.task} but names no file of the repository: the failing test ` +
          `${ownedTestsIn(u.problem, u.task).join(', ')} goes back to its owner (TKT-19)`, 'ticket_tree.py', '📨')
        continue
      }
      if (documents.has(u.file)) { kept.push({ ...u, document: true, reason: documents.get(u.file) }); continue }
      if (behind.has(u.file)) { kept.push({ ...u, behind: true, reason: behind.get(u.file) }); continue }
      if (testsOnly.has(u.file)) { kept.push({ ...u, testsOnly: true, reason: testsOnly.get(u.file) }); continue }
      if (heldBy.has(u.file)) { heldElsewhere(u, heldBy.get(u.file), label); continue } // L-221: another ticket's work
      if (guards.has(u.file)) { kept.push({ ...u, guard: true, reason: guards.get(u.file) }); continue }
      const newOwner = ownedBy.get(u.file)
      if (refused.has(u.file) && newOwner && newOwner !== u.task && givenHere.get(normalise(u.file)) === newOwner) {
        passedOn.set(claimKey(u), newOwner) // T9.71: given to another task of this round, its problem goes to it
        note(`${label}: ${u.file} blocks ${u.task}, given to ${newOwner} in the same round: its problem goes to ${newOwner}, ` +
          `then ${u.task} is retried (TKT-19)`, 'ticket_tree.py', '📨')
        continue
      }
      if (refused.has(u.file)) { kept.push(u); continue }
      if (problems.length && !derived.has(u.file)) { kept.push({ ...u, plan: problems }); continue }
      given.add(`${u.task}\n${u.file}`)
      if (derived.has(u.file)) {
        note(`${label}: ${u.file} blocked ${u.task}, a derived file no ticket holds; ${u.task} retried once (TKT-16)`, 'ticket_tree.py', '🔄')
      } else {
        note(`${label}: ${u.file} blocked ${u.task} and no task owned it: given to ${u.task}, retried once (LV-P0-02)`, 'ticket_tree.py', '➕')
      }
    }
  })
  return kept
}
// TKT-19: the files inside the ticket's areas a retried task was given and is still blocked by, each given to it once
// more. Empty when the task is not blocked, names a file of another task or of no task, or was given them twice already.
function regivenFiles(r, w) {
  const b = (r.result && r.result.status === 'blocked' && r.result.blocked_by) || []
  const routed = b.map(x => routeBlocker(x, r.task, w - 1))
  if (routed.some(x => x.unowned.length || x.sent.length)) return []
  return routed.flatMap(x => x.own).map(normalise).filter(f => areaGifts.has(`${r.task.id}\n${f}`) && !regivenOnce.has(`${r.task.id}\n${f}`))
}
// L-44: the stop for a plan change, naming each file no task of the approved plan owns, the task it blocks and the
// problem, and the change the person approves and records before /ticket-run again (TKT-11).
// TKT-16, L-186 (T6.13, 2026-12-24): a file origin/develop changed after the base of the shared branch is no plan
// change: the stop asks for ticket_tree.py refresh, which brings develop's version, then the run again. TKT-4, L-187
// (T5.26, 2026-12-25): a file that is no test, refused to a test-writer, stops for the plan change that gives it to a
// coding task, with adopt's reason, which names the tasks whose folder holds it.
function planChangeOf(where, unowned, others) {
  const behind = unowned.filter(u => u.behind)
  const testsOnly = unowned.filter(u => u.testsOnly && !u.behind)
  const special = u => u.behind || u.testsOnly
  const documents = unowned.filter(u => u.document && !special(u))
  const guards = unowned.filter(u => u.guard && !u.document && !special(u))
  const planned = unowned.filter(u => u.plan && !u.guard && !u.document && !special(u))
  const plain = unowned.filter(u => !u.guard && !u.plan && !u.document && !special(u))
  const files = [...new Set(plain.map(u => u.file))]
  const kept = `The integrated work stays uncommitted in ${HOME} on ${BRANCH}`
  const record = `record it in 📝 Events with python3 .claude/scripts/reports/progress.py event --ticket ${ID} --row "| <the plan change> | 👤 person | 🟢 |", ` +
    `then run /ticket-run ${ID} again (TKT-11).`
  const also = others.length ? `. Also ${others.join(', ')} not done after one retry` : ''
  const plainStop = plain.length ? `${where}: blocked by file(s) no task of the approved plan owns, not retried (TKT-19): ` +
    plain.map(u => `${u.file} blocks ${u.task}${u.problem ? ` (${u.problem})` : ''}`).join('; ') : ''
  const plainNext = plain.length ? `No task of the approved plan owns ${files.join(', ')}. Change the plan in ${HOME}/docs/tickets/${ID}/PLAN.md ` +
    `(a task that owns ${files.length > 1 ? 'each of these files' : 'this file'}, or a brief that no longer needs it), have the person approve the change, ${record}` : ''
  const guardStop = guards.length ? `${where}: guard test(s) fail on the ticket's own files, never handed to a fixer (TKT-19): ` +
    guards.map(u => `${u.file} fails on ${guardTargetsOf(u)}, which ${u.task} reported${u.problem ? ` (${u.problem})` : ''}`).join('; ') : ''
  const problems = [...new Set(planned.flatMap(u => u.plan))]
  const plannedTasks = [...new Set(planned.map(u => u.task))]
  const planStop = planned.length ? `${where}: ${planned.map(u => `${u.file} given to ${u.task}`).join('; ')} (ticket_tree.py adopt), ` +
    `and ${PLAN_FILE} now fails check_plan.py, so ${plannedTasks.join(', ')} ${plannedTasks.length > 1 ? 'are' : 'is'} not retried before the plan is changed (TKT-11): ${problems.join(' / ')}` : ''
  const planNext = planned.length ? `Change ${HOME}/${PLAN_FILE} so that python3 .claude/skills/ticket/scripts/check_plan.py ${ID} prints nothing: ` +
    `${problems.join(' / ')} Leave the "**Plan:**" line as it is; have the person approve the change, ${record}` : ''
  const documentStop = documents.length ? `${where}: the ticket's own document(s) blocked a task, never given to it nor changed by its hand-off (TKT-11): ` +
    documents.map(u => `${u.file} blocks ${u.task}${u.problem ? ` (${u.problem})` : ''}`).join('; ') : ''
  const documentFiles = [...new Set(documents.map(u => u.file))]
  const documentNext = documents.length ? `${documentFiles.join(', ')} ${documentFiles.length > 1 ? 'are documents' : 'is a document'} of the ticket, ` +
    `which no task of the approved plan changes: show the person the change ${[...new Set(documents.map(u => u.task))].join(', ')} reported, ` +
    `make it in ${HOME}/docs/tickets/${ID}/ only once the person approves it, leave the "**Plan:**" line as it is, ${record}` : ''
  const behindStop = behind.length ? `${where}: file(s) origin/develop changed after the base of the shared branch ${BRANCH}, never given to a task (TKT-16): ` +
    behind.map(u => `${u.file} blocks ${u.task}${u.problem ? ` (${u.problem})` : ''}`).join('; ') : ''
  const behindNext = behind.length ? `${BRANCH} lacks develop's version of ${[...new Set(behind.map(u => u.file))].join(', ')}: no plan change is needed. ` +
    `Refresh the shared branch onto develop with python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket ${ID}, then run /ticket-run ${ID} again (TKT-16, TKT-11).` : ''
  const testsOnlyStop = testsOnly.length ? `${where}: file(s) that are no test blocked a test-writer, never given to it (TKT-4, TKT-19): ` +
    testsOnly.map(u => `${u.file} blocks ${u.task}${u.problem ? ` (${u.problem})` : ''}${u.reason ? `: ${u.reason}` : ''}`).join('; ') : ''
  const testsOnlyFiles = [...new Set(testsOnly.map(u => u.file))]
  const testsOnlyNext = testsOnly.length ? `Change the plan in ${HOME}/docs/tickets/${ID}/PLAN.md so that a coding task owns ${testsOnlyFiles.join(', ')} ` +
    `(an implementer, or a doc-writer for a document), or so that the test-writer's brief no longer needs ${testsOnlyFiles.length > 1 ? 'them' : 'it'}; have the person approve the change, ${record}` : ''
  const guardFiles = [...new Set(guards.map(u => u.file))]
  const guardNext = guards.length ? `${guardFiles.join(', ')} ${guardFiles.length > 1 ? 'are guard tests' : 'is a guard test'} ` +
    `(a convention test, or a test that walks the whole source tree) that no task of the approved plan owns: the test is right, and the ticket's own code is not. ` +
    `It is never fixed by exempting a file from it, by changing it, or by hiding the names it looks for. The fix is either a design change of the ticket's own code (move the code, split it into sub-folders or one class per file, name it otherwise by design), ` +
    `or a plan change in ${HOME}/docs/tickets/${ID}/PLAN.md for that design change, approved by the person; ${record}` : ''
  return {
    blockedBy: unowned,
    stopped: [behindStop, testsOnlyStop, documentStop, guardStop, planStop, plainStop].filter(Boolean).join('. ') + also + '.',
    next: [behindNext, testsOnlyNext, documentNext, guardNext, planNext, plainNext, `${kept}.`].filter(Boolean).join(' '),
  }
}
// TKT-19: the ticket's own files a guard test fails on, as the blocked task's problem names them, or its code as a whole.
function guardTargetsOf(u) {
  const own = planFilesIn(u.problem)
  return own.length ? own.join(', ') : `the ticket's own code`
}
// TKT-19, L-133 (T7.04, 2026-12-21): before the run stops on a guard test, the test runs again once the round's fixes are
// integrated, in one fixed runner step (TKT-7). K08 and K09 reported the same convention failure: K09 named K03's folder,
// whose owner renamed the classes, and K08 named test_repository_conventions.py, refused as a guard; the run stopped
// although tests/convention passed by then. A guard test that passes now holds nothing: its blocker is dropped and the
// task it blocked is retried once. One that still fails stops the run as before, and is never changed, exempted or given
// to a fixer. A guard file that is no test runs as tests/convention.
// TKT-19, TKT-6, L-221 (T9.68, 2027-01-01): the guard runs on the ticket's own tree, never in the shared checkout. It
// ran with uv run pytest in HOME, where T9.71's uncommitted tests first (TKT-4) still failed test_broken_fixtures.py and
// test_model_dict.py, and T9.68 stopped in wave 3 on a "guard test that fails on the code of K10", which passed on
// T9.68's own changes, what CI checks. Now checks.py --ticket <ID> --guard <path>... judges every guard in the clean
// tree the checks build (HEAD with the ticket's own changes, onto origin/develop when it moved), in one runner step, and
// prints one JSON line: a guard whose passed is true holds nothing, and the task it blocked is retried once, told why.
function guardRunOf(file) {
  if (/(^|\/)test_[^/]*\.py$/.test(file)) return file
  return file.startsWith('tests/convention/') ? 'tests/convention' : ''
}
function guardCommandOf(files) {
  return `python3 .claude/scripts/tickets/checks.py --ticket ${ID} ${files.map(f => `--guard ${JSON.stringify(f)}`).join(' ')}`
}
async function passingGuards(blockers, label) {
  const files = [...new Set(blockers.filter(u => u.guard && guardRunOf(u.file)).map(u => u.file))]
  if (!files.length) return new Set()
  const ran = await runSteps(HOME, [{ name: 'guards', command: guardCommandOf(files) }], { phase: label, label: `guard tests ${label}` })
  const printed = ran && ran.guards ? jsonOf(ran.guards.output) : null
  const judged = new Map((printed && Array.isArray(printed.guards) ? printed.guards : []).map(g => [String(g.path), g]))
  const passing = new Set(files.filter(f => judged.has(f) && judged.get(f).passed === true))
  for (const f of files.filter(x => !passing.has(x))) {
    const why = judged.has(f) ? `: ${judged.get(f).reason}` : ', or checks.py gave no verdict for it'
    log(`${label}: the guard test ${f} still fails after the round's fixes, on the ticket's own tree${why} (TKT-19)`)
  }
  return passing
}
// The paths integrate added to a task are that task's from now on: the next fix round sends their failures to it.
function adoptAdded(printed) {
  for (const a of (printed && printed.added) || []) {
    const t = tasks.find(x => x.id === a.task)
    if (t && !t.files.includes(a.file)) t.files.push(a.file)
    log(`Integrate: ${a.file} added to ${a.task} under its own folders (TKT-19)`)
  }
}
async function integrate(results, label) {
  const ids = results.filter(r => r.result && r.result.status === 'done').map(r => r.task.id)
  if (!ids.length) return null
  const command = `python3 .claude/scripts/tickets/ticket_tree.py integrate --ticket ${ID} ${ids.map(id => `--task ${JSON.stringify(id)}`).join(' ')}`
  const ran = await runExactly(HOME, command, { exit: 0, quiet: false }, { phase: label, label: `integrate ${label}` })
  const printed = ran ? jsonOf(ran.problems) : null
  let merge = null
  let by = 'runner'
  if (ran && ran.passed && printed && Array.isArray(printed.integrated)) {
    merge = {
      integrated: printed.integrated, conflicts_resolved: [], blocked: refusedOf(printed),
      blocked_handoffs: Array.isArray(printed.blocked_handoffs) ? printed.blocked_handoffs : [], tree: String(printed.tree || ''),
      sent: Array.isArray(printed.sent) ? printed.sent : [],
    }
    adoptAdded(printed)
  } else {
    by = 'integrator'
    const stopped = ran ? `It stopped with exit code ${ran.exit_code} and printed: ${JSON.stringify(ran.problems)}.` : 'The runner did not report what it printed.'
    log(`Integrate (${label}): ticket_tree.py integrate did not finish, the integrator takes over`)
    merge = await agent(inHome(
      `Ticket ${ID}: integrate the hand-offs of these tasks into ${homeText()}, in this order: ${command}. ${stopped} ` +
      `First run python3 .claude/scripts/tickets/ticket_tree.py status --ticket ${ID}: a task it lists as integrated is done, never integrate it again. ` +
      `Resolve each conflict as your definition says (the .rej files by hand, then --resolved), then integrate the remaining tasks in order. ` +
      `ticket_tree.py prints a list "refused": the files another open ticket owns, never applied (TKT-16). Put every entry of it in blocked, as "<file> (owned by <owner>)". ` +
      `It also prints "blocked_handoffs": the hand-offs it refused as a whole, nothing of them applied (TKT-19). Copy every entry of it, as printed, into blocked_handoffs. ` +
      `And it prints "sent": the files of other tasks it left out of a hand-off it applied (L-69). Copy every entry of it, as printed, into sent. ` +
      `Then run the quick checks for what the conflicting tasks changed (ruff check, mypy, or pnpm typecheck as relevant). Commit nothing (TKT-5).`),
      { agentType: 'integrator', schema: MERGE, phase: label, label: `integrator ${label}` },
    )
  }
  if (merge && merge.blocked.length) log(`Integrate (${label}): blocked or refused: ${merge.blocked.join(', ')}`)
  blockHandOffs(results, merge, label)
  for (const s of (merge && merge.sent) || []) {
    note(`Integrate (${label}): ${s.file} of ${s.owner} left out of the hand-off of ${s.task}, the rest applied; sent to ${s.owner}`, 'ticket_tree.py', '📨')
  }
  note(`Integrate (${label})`, by, merge ? `✅ ${merge.integrated.length} integrated, ${merge.blocked.length} blocked, not committed` : '❌ failed')
  if (merge && /^[0-9a-f]{7,40}$/.test(merge.tree)) currentTree = merge.tree
  return merge
}

// Fix loop: send each failure or finding to every task that owns one of its files, each fixer only its own problems
const ROOTS = ['backend/', 'frontend/', 'plugins/', 'sdk/', 'infra/', 'packs/', 'tests/', 'docs/', '.claude/', '.github/', '.githooks/']
// TKT-19 (T9.15): a worker may name a file by its path in its own worktree, "<home>/.claude/worktrees/<name>/mkdocs.yml":
// the path below the last worker worktree is the repository's, as RepositoryPath of ticket_tree.py reads it.
const WORKER_TREE = /^(.*\/)?\.claude\/worktrees\/[^/]+\//
// L-45: a path is read as tools and agents print it: quoted or in brackets ("['a/b.py:49"), with a pytest node
// ("a/b.py::TestX::test_y"), a line and a column ("a/b.py:27:18") or a range ("a/b.py:4-9").
function normalise(file) {
  let f = String(file || '').trim().replace(/^[`'"[(<{]+|[`'"\])>},.;]+$/g, '').replace(/::.*$/, '').replace(/(:\d+)+(-\d+)?:?$/, '')
  // TKT-19 (T9.15, T7.05): a path in a worker worktree, under whatever checkout, is what follows its last worktree
  // segment; then an absolute path under the home is the file relative to it.
  f = f.replace(WORKER_TREE, '')
  const home = typeof HOME === 'string' ? HOME.replace(/\/+$/, '') : ''
  if (home && f.startsWith(home + '/')) f = f.slice(home.length + 1)
  // A path printed from another folder (the clean tree of the checks) is cut at its first root folder, so that
  // ".claude/scripts/x.py" never becomes "scripts/x.py"; a path already relative to the root stays as it is.
  if (!ROOTS.some(r => f.startsWith(r))) {
    const found = ROOTS.map(r => f.indexOf('/' + r)).filter(i => i >= 0)
    if (found.length) f = f.slice(Math.min(...found) + 1)
  }
  if (f.startsWith('/')) f = f.split('/').pop()
  return f
}
// The agent of a file nobody owns, by the layout of decision D438: the test folders (tests/, a package's tests/, a front
// end's Playwright e2e/) to the test-writer, the rest of frontend/ to the frontend-implementer, docs/ and Markdown to
// the doc-writer, and the Python code, the plugins, the SDK, the packs and infra/ to the implementer.
function agentFor(f) {
  if (f.startsWith('tests/') || f.includes('/tests/') || /^frontend\/(.+\/)?e2e\//.test(f)) return 'test-writer'
  if (f.startsWith('frontend/')) return 'frontend-implementer'
  if (f.startsWith('docs/') || /\.md$/.test(f)) return 'doc-writer'
  return 'implementer'
}
// The paths named in a finding's file field, which may list several: "a/b.yaml:4 (also :9) and c/d.tpl:3, e/f".
// Bare file names ("service.yaml") are left out: they belong to the path before them, whose owner is already found.
function pathsOf(item) {
  // REQ-T06-10 (criterion 3): a root file ("pyproject.toml") a task lists exactly is a path too.
  return String(item.file || '').split(/[\s,;()]+/).map(normalise).filter(f => f.includes('/') || tasks.some(t => t.files.includes(f)))
}
// Every task that owns the finding: the owners of each path it names, plus the tasks the reviewer names in its rule
// ("Owners: K21 and K22"). A finding that spans two tasks goes to both, each fixing its own files; sending it to the
// first owner only left the other half unfixed (T0.08). The change text is read for task IDs only when nothing else
// names an owner, because it often mentions other tasks in passing.
const DOC_OWNERS = { 'TICKET.md': 'ticket-writer', 'PLAN.md': 'scribe' }
// L-41: the ticket's own TICKET.md and PLAN.md belong to no task of the plan: the ticket-writer and the scribe write them.
function docOwnerOf(item) {
  for (const f of pathsOf(item)) {
    const m = f.match(/^docs\/tickets\/[^/]+\/(TICKET\.md|PLAN\.md)$/)
    if (m) return { id: `DOC-${m[1]}`, title: `Fix ${f}`, agent: DOC_OWNERS[m[1]], files: [f], direct: true }
  }
  return null
}
// L-34 b: a bare folder (no file extension, such as "tests") names no file to fix: no owner, never a FIX task. A file the
// tools name without an extension is still a file: checks.py sends an image's failures to its Dockerfile (TKT-6).
function namesAFile(f) {
  return /\.[A-Za-z0-9]+$/.test(f) || /(^|\/)(Dockerfile|Containerfile|Makefile|Justfile)(\.[A-Za-z0-9._-]+)?$/.test(f)
}
// L-45: a Python file named without its extension ("tests/x/test_writes", as the T1.40 verifier once wrote it) is the
// task's file with ".py" added; only an exact path, so that a folder never becomes a file.
function pythonFileOf(f, x) {
  return !namesAFile(f) && (x === f + '.py' || x.endsWith('/' + f + '.py'))
}
function ownersOf(item) {
  // TKT-19: an item the workflow sends to one task by name (a failure to judge, a file just given to it) has no other owner.
  if (item.sendTo) return tasks.filter(t => t.id === item.sendTo)
  const doc = docOwnerOf(item)
  if (doc) return [doc]
  const byId = ids => ids.map(id => tasks.find(t => t.id === id)).filter(Boolean)
  const owners = []
  const add = t => { if (t && !owners.includes(t)) owners.push(t) }
  const files = pathsOf(item)
  for (const f of files) {
    const dir = f.replace(/\/$/, '') + '/'
    tasks.filter(t => t.files.some(x => x === f || x.endsWith('/' + f) || f.endsWith('/' + x) || x.startsWith(dir) || pythonFileOf(f, x) || globCovers(x, f))).forEach(add)
  }
  byId(String(item.check || '').match(/\bK\d{2,}\b/g) || []).forEach(add)
  if (!owners.length) byId(String(item.detail || '').match(/\bK\d{2,}\b/g) || []).forEach(add)
  if (owners.length) return owners
  const f = files[0] || normalise(item.file) || 'unknown'
  if (!namesAFile(f)) return []
  return [{ id: `FIX-${f}`, title: `Fix ${f}`, agent: agentFor(f), files: files.length ? files : [f], brief: '', done_when: 'the verifier passes' }]
}
// REQ-T06-10 (criteria 1 and 2): the files of a task are globs ("a/{b,c}.py", "a/**/*.py"), read as PlanFileGlobs reads them
// (tests/harness/plan_paths/globs/glob-readings.json holds both to the same cases). Groups are expanded left to right,
// nested ones too; a group with no comma or no closing brace is kept as written.
function expandBraces(entry) {
  const text = String(entry || '').trim().replace(/^\.\//, '')
  const open = text.indexOf('{')
  if (open < 0) return [text]
  let depth = 0
  let close = -1
  const cuts = []
  for (let i = open; i < text.length && close < 0; i++) {
    if (text[i] === '{') depth++
    else if (text[i] === '}') { depth--; if (depth === 0) close = i }
    else if (text[i] === ',' && depth === 1) cuts.push(i)
  }
  if (close < 0) return [text]
  const tails = expandBraces(text.slice(close + 1))
  const head = text.slice(0, open)
  if (!cuts.length) return [...new Set(tails.map(t => text.slice(0, close + 1) + t))]
  const bounds = [open, ...cuts, close]
  const out = []
  for (let k = 0; k + 1 < bounds.length; k++) {
    for (const alt of expandBraces(text.slice(bounds[k] + 1, bounds[k + 1]))) {
      for (const t of tails) out.push(head + alt + t)
    }
  }
  return [...new Set(out)]
}
function globCovers(entry, path) {
  const target = String(path || '').trim().replace(/^\.\//, '').replace(/\/$/, '')
  const parts = target.split('/')
  const matches = (pattern, pi, si) => {
    if (pi === pattern.length) return true
    if (pattern[pi] === '**') {
      for (let k = si; k <= parts.length; k++) if (matches(pattern, pi + 1, k)) return true
      return false
    }
    if (si >= parts.length) return false
    const re = new RegExp('^' + pattern[pi].replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '[^/]*').replace(/\?/g, '[^/]') + '$')
    return re.test(parts[si]) && matches(pattern, pi + 1, si + 1)
  }
  return expandBraces(entry).some(form => {
    const p = form.replace(/\/$/, '')
    if (!/[*?]/.test(p)) return p !== '' && (p === target || target.startsWith(p + '/'))
    return p !== '' && target !== '' && matches(p.split('/'), 0, 0)
  })
}
// REQ-T06-10 (criterion 7): the paths a check's problem text names ("a/b.py:3:1: F401 ...") when the blocker's file names
// a check ("ruff check"), and a root file a task lists exactly. Only paths a task of the plan owns are kept.
function planFilesIn(text) {
  const found = []
  for (const word of String(text || '').match(/[\w.\/-]+/g) || []) {
    const p = word.includes('/') ? normalise(word) : word
    if (!p.includes('/') && !tasks.some(t => t.files.includes(p))) continue
    if (!found.includes(p) && ownersOf({ file: p }).some(o => Number.isInteger(o.wave))) found.push(p)
  }
  return found
}
// REQ-T06-10 (criteria 1, 2, 3, 7, 9): one blocker, routed path by path. A path a file of the blocked task covers is its
// own (nothing to send); otherwise it goes to each task of the plan that owns it, now when that task has run (wave <=
// the last wave run) and kept for it when it has not; a path no task owns is unowned (today's adopt or plan change).
// TKT-19 (T3.28): a path adopt found in no file or folder of the repository is no blocker of its own: the failing tests
// the problem names, which other tasks of the plan own, are routed in its place.
function routeBlocker(blocker, by, wave) {
  const named = pathsOf({ file: blocker.file }).filter(p => namesAFile(p) || tasks.some(t => t.files.includes(p)))
  const paths = named.length ? named : planFilesIn(blocker.problem)
  if (!paths.length) paths.push(normalise(blocker.file).replace(/^(\.\/)+/, '') || String(blocker.file))
  const routed = { sent: [], kept: [], own: [], unowned: [] }
  const problem = String(blocker.problem || '')
  const ownersBut = path => ownersOf({ file: path }).filter(o => o.id !== by.id && Number.isInteger(o.wave))
  const send = (path, owners) => owners.forEach(o => (o.wave <= wave ? routed.sent : routed.kept).push({ file: path, owner: o.id, problem }))
  for (const path of paths) {
    if ((by.files || []).some(x => globCovers(x, path))) { routed.own.push(path); continue }
    const owners = ownersBut(path)
    if (owners.length) { send(path, owners); continue }
    const tests = notInRepository.has(path) ? ownedTestsIn(problem, by.id) : []
    if (!tests.length) { routed.unowned.push(path); continue }
    tests.forEach(test => send(test, ownersBut(test)))
  }
  return routed
}
// TKT-19 (T3.28): the test files a blocked task's problem names that another task of the plan owns.
function isTestPath(f) {
  return agentFor(f) === 'test-writer' || /(^|\/)test_[^/]+$|_test\.\w+$|\.(test|spec)\.\w+$/.test(f)
}
function ownedTestsIn(problem, byId) {
  return planFilesIn(problem).filter(p => p.includes('/') && isTestPath(p) &&
    ownersOf({ file: p }).some(o => o.id !== byId && Number.isInteger(o.wave)))
}
// REQ-T06-10 (criterion 9): a fixer blocked only by its own files did its work: the file it names is its to change.
function ownOnly(r) {
  const b = (r.result && r.result.status === 'blocked' && r.result.blocked_by) || []
  if (!b.length) return r
  const routed = b.map(x => routeBlocker(x, r.task, r.task.wave))
  if (!routed.every(x => x.own.length && !x.sent.length && !x.kept.length && !x.unowned.length)) return r
  const files = routed.flatMap(x => x.own).join(', ')
  log(`${r.task.id}: blocked only by its own files (${files}), counted as done (REQ-T06-10)`)
  note(`${r.task.id}: blocked only by its own files, counted as done`, 'workers', '✅')
  return { ...r, result: { ...r.result, status: 'done' } }
}
// L-45: a failure of the checks names every offending file it can (a convention test lists them all: "assert not
// ['a/b.py:49 ...', 'c/d.py:93 ...']"), and the verifier once returned five offenders as one failure, its file the first
// of them, or another one, so that each 7½-minute round fixed one file and T1.40 ran out of rounds with five left. So
// each repository path the detail of a verify failure names, which a task of the plan owns exactly (its own path, or
// the path of a Python file without ".py"), becomes a failure of its own, with that task's path in file: every offender
// reaches its owner in the same round. Only exact paths count, so that a test of another ticket the detail names (the
// convention test itself) gets no fixer; and only for the verifier's failures, never a reviewer's change text, which
// mentions other files in passing. TKT-6, TKT-19: nor for an "onto develop" failure, whose file is exact and whose
// detail quotes the lines of the file that do not merge, which may name other files of the ticket in passing.
const ONTO_DEVELOP = 'onto develop'
function detailPathsOf(item) {
  return [...new Set((String(item.detail || '').match(/[\w.\/-]+\/[\w.\/-]+/g) || []).map(normalise))]
}
function ownedPathOf(f) {
  const exact = x => x === f || (!namesAFile(f) && x === f + '.py')
  const owner = tasks.find(t => t.files.some(exact))
  return owner ? owner.files.find(exact) : ''
}
function offendersOf(failures) {
  const items = []
  const seen = new Set()
  const push = it => {
    const key = `${it.check}\n${pathsOf(it).join(' ') || it.file}`
    if (!seen.has(key)) { seen.add(key); items.push(it) }
  }
  for (const failure of failures) {
    push(failure)
    if (failure.check === ONTO_DEVELOP) continue
    const named = pathsOf(failure)
    for (const path of detailPathsOf(failure).map(ownedPathOf).filter(Boolean)) {
      if (!named.includes(path)) push({ ...failure, file: path })
    }
  }
  return items
}
// TKT-19: the files a failure without an owner names. A tool's own lines only: pytest's "FAILED a/b.py::test" and
// "ERROR a/b.py" and a checker's "a/b.py:12:", never the log lines pytest captured, which name files in passing.
function filesNamedBy(failure) {
  const named = pathsOf(failure).filter(namesAFile)
  if (named.length) return named
  const lines = String(failure.detail || '').split('\n')
  const found = lines.map(l => l.match(/^(?:FAILED|ERROR)\s+([^\s:]+\/[^\s:]+)(?:::|\s|$)/) || l.match(/^([^\s:]+\/[^\s:]+):\d+/)).filter(Boolean)
  return [...new Set(found.map(m => normalise(m[1])).filter(f => f.includes('/') && namesAFile(f)))]
}
// The line of a failure that says what failed, short enough for a result or an event: never its captured log lines.
function shortOf(failure) {
  const lines = String(failure.detail || '').split('\n').map(l => l.trim()).filter(Boolean)
  const line = lines.find(l => /^(FAILED|ERROR)\s+\S+\//.test(l)) || lines.find(l => !/^(DEBUG|INFO|WARNING|ERROR|CRITICAL)\s/.test(l)) || lines[0] || ''
  return `${failure.check} ${failure.file}: ${line.slice(0, 300)}`
}
function unownedOf(failures) {
  return failures.filter(f => !offendersOf([f]).some(x => ownersOf(x).length > 0))
}
// TKT-19: a failure in a file no task of the plan owns was only logged. In T4.11 (2026-12-17) a wizard test took GitLab as
// its tool without an adapter, the ticket built that adapter, and the run stopped after two check rounds with "no
// failure has an owner". The ticket's own work made such a file fail, so one task judges it: the implementer of the
// last wave, whose code uses the rest. It fixes the ticket's code, or reports the file in blocked_by, and fixRound then
// gives it the file (LV-P0-02) or stops the run for a plan change that names it (L-44). A failure that names no file
// has nothing to send.
const JUDGE = 'No task of the plan owns this failing file. Read it and the code it runs, and decide which one is wrong. ' +
  'A guard test (a convention test, or a test that walks the whole source tree) is never the wrong one: fix the code it names. ' +
  'When the code of this ticket is wrong, fix it within your files and leave the failing file as it is. When the file is out of date ' +
  'because of what this ticket delivers, change it when it is one of the files you may change; otherwise set status to blocked and list it in ' +
  'blocked_by with exactly what to change. When it is a convention test, the file to fix is the one it names, never the test. ' +
  'Never weaken, skip or delete a test to make it pass.'
function judged(failures) {
  const last = [...tasks].sort((a, b) => b.wave - a.wave)
  const judge = last.find(t => /implementer$/.test(t.agent)) || last[0]
  return unownedOf(failures).map(f => ({ ...f, file: filesNamedBy(f).join(' '), sendTo: judge.id, how: JUDGE })).filter(f => f.file)
}
// TKT-19: a worker or fixer that did its own work may still report a problem in a file it may not change: status done,
// with blocked_by. It was read for a blocked task only, so T5.28's K26 named contract.py line 64, no one was told, and the
// next wave's K25 was blocked by it. Its own work stays done and is never run again (3 of the 23 such results found in
// the journals on 2026-12-17 came from a second attempt, which "blocked" could have turned into a stop). Each problem is routed as
// a blocker is: to its owner, to the task of a later wave that will write the file, or, when no task owns the file,
// to the task that reported it, once adopt gave it the file. What adopt refuses is kept for the reviewer and the events.
function unfixed(task, file, problem, label) {
  assumptions.push(`${task}: reported a problem in ${file}, which no task fixed: ${problem}`)
  note(`${label}: ${task} reported a problem in ${file}, which no task fixed`, 'workflow', '⚠️')
}
function reportedIn(results) {
  return results.filter(r => r.result && r.result.status === 'done')
    .flatMap(r => (r.result.blocked_by || []).map(b => ({ task: r.task, blocker: b, routed: routeBlocker(b, r.task, lastWave) })))
}
async function reportedItems(results, label) {
  const reported = reportedIn(results)
  const check = 'a problem another task reported'
  const items = reported.flatMap(x => x.routed.sent.map(s => ({ file: s.file, check, detail: `${s.problem} (reported by ${x.task.id})` })))
  reported.forEach(x => keepWaiting(x.routed.kept))
  const open = reported.flatMap(x => x.routed.unowned.map(file => ({ task: x.task.id, file, problem: String(x.blocker.problem || '').trim() })))
  const files = open.filter(u => namesAFile(u.file) && !/\s/.test(u.file) && tasks.some(t => t.id === u.task))
  const refused = await adoptUnowned(files, label)
  // TKT-19 (T3.24): a guard test a finished task names is never given to it: its own code fails the guard, and the run
  // stops. So does a file whose adoption left the plan failing check_plan.py, or a document of the ticket (TKT-11), or a
  // file origin/develop changed after the base of the shared branch, which a refresh brings (TKT-16, L-186).
  const guards = refused.filter(u => u.guard || u.plan || u.document || u.behind)
  holdUnowned(guards, label)
  for (const u of open) {
    if (guards.some(g => g.task === u.task && g.file === u.file)) continue
    const t = tasks.find(x => x.id === u.task)
    if ((notInRepository.has(u.file) || passedOn.has(claimKey(u))) && t) {
      // TKT-19 (T3.28): a path in no file of the repository: the failing test its problem names goes to its owner.
      // TKT-19 (T9.71): a file given to another task of the same round goes to that task, its owner now.
      const routed = routeBlocker({ file: u.file, problem: u.problem }, t, lastWave)
      keepWaiting(routed.kept)
      items.push(...routed.sent.map(s => ({ file: s.file, check, detail: `${s.problem} (reported by ${u.task})` })))
      continue
    }
    if (disprovedClaim(u)) { claimNotes.delete(u.task); continue } // L-135: unchanged, and its check passes: nothing to fix
    if (files.includes(u) && !refused.includes(u) && !t.files.includes(u.file)) continue // a derived file: no ticket holds it
    if (files.includes(u) && !refused.includes(u)) items.push({ file: u.file, check, detail: `${u.problem} (the file is yours now)`, sendTo: u.task })
    else unfixed(u.task, u.file, u.problem, label)
  }
  if (items.length) {
    log(`${label}: ${items.length} problem(s) reported by finished tasks go to their owners: ${items.map(i => i.file).join(', ')} (TKT-19)`)
    note(`${label}: ${items.length} problem(s) reported by finished tasks sent to their owners: ${items.map(i => i.file).join(', ')}`, 'workers', '🔁')
  }
  return items
}
// One extra pass, never a recursion: what the last fixers of a round still report is kept, not sent again.
function keepReported(results, label) {
  for (const x of reportedIn(results)) {
    keepWaiting(x.routed.kept)
    for (const file of [...x.routed.sent.map(s => s.file), ...x.routed.unowned]) unfixed(x.task.id, file, String(x.blocker.problem || '').trim(), label)
  }
}
// L-34 e: one finding owned by several tasks is ONE fix task owning the union of their files (the first owner's agent),
// and fix groups that share a file are merged, so that two fixers never change the same file in one round.
function mergeTasks(list) {
  const uniq = list.filter((t, i) => list.findIndex(x => x.id === t.id) === i)
  if (uniq.length === 1) return uniq[0]
  // TKT-19 (T7.05): a fix task already merged ("FIX-K01+K02") is merged by its plan tasks, so that ticket_tree.py
  // still reads the ID as the tasks it joins ("FIX-K01+K02+K03", never "FIX-FIX-K01+K02+K03").
  const ids = [...new Set(uniq.flatMap(t => (/^FIX-K\d{2,}(\+K\d{2,})*$/.test(t.id) ? t.id.slice(4).split('+') : [t.id])))]
  return {
    id: `FIX-${ids.join('+')}`, title: `Fix for ${ids.join(' and ')}`, agent: uniq[0].agent,
    files: [...new Set(uniq.flatMap(t => t.files))],
    brief: `You own the files of the tasks ${ids.join(' and ')}: fix the problems below in them.`, done_when: 'the verifier passes',
  }
}
function groupFixes(items) {
  let groups = []
  for (const it of items) {
    const owners = ownersOf(it)
    if (!owners.length) { log(`No owner for ${it.file || it.check}: not sent to a fixer`); continue }
    groups.push({ tasks: owners, items: [it] })
  }
  const shares = (x, y) => x.tasks.some(a => y.tasks.some(b => a.id === b.id || a.files.some(f => b.files.includes(f))))
  for (let merged = true; merged;) {
    merged = false
    for (let i = 0; i < groups.length && !merged; i++) {
      for (let j = i + 1; j < groups.length && !merged; j++) {
        if (!shares(groups[i], groups[j])) continue
        groups[i] = { tasks: groups[i].tasks.concat(groups[j].tasks), items: groups[i].items.concat(groups[j].items) }
        groups.splice(j, 1)
        merged = true
      }
    }
  }
  return groups.map(g => ({ task: mergeTasks(g.tasks), items: g.items }))
}
// TKT-19 (T7.05, 2026-12-24): blocked tasks deadlock when they lie on a cycle of blocking files, each blocked by a file
// another one of the cycle owns. This is the reading of deadlocked() in agent_state.py, whose 🪢 the progress report
// shows (tests/harness/progress/live/deadlock-cases.json holds both to the same cases): blocked maps each blocked task to
// the files blocking it, owners each file to the task owning it, and a file of the task itself, or one no task owns,
// adds no edge.
function blockGraph(blocked, owners) {
  const graph = {}
  for (const [task, files] of Object.entries(blocked)) {
    graph[task] = [...new Set(files.filter(f => Object.prototype.hasOwnProperty.call(owners, f) && owners[f] !== task).map(f => owners[f]))]
  }
  return graph
}
function reaches(graph, from, to) {
  const seen = new Set()
  const stack = [...(graph[from] || [])]
  while (stack.length) {
    const task = stack.pop()
    if (task === to) return true
    if (seen.has(task)) continue
    seen.add(task)
    stack.push(...(graph[task] || []))
  }
  return false
}
function deadlocked(blocked, owners) {
  const graph = blockGraph(blocked, owners)
  return Object.keys(graph).filter(t => reaches(graph, t, t)).sort()
}
// The deadlocked tasks, split into their cycles: the tasks that reach each other, each cycle sorted.
function cyclesOf(blocked, owners) {
  const graph = blockGraph(blocked, owners)
  const cycles = []
  const dead = deadlocked(blocked, owners)
  for (const task of dead) {
    if (cycles.some(c => c.includes(task))) continue
    cycles.push(dead.filter(t => t === task || (reaches(graph, task, t) && reaches(graph, t, task))))
  }
  return cycles
}
// TKT-19 (T7.05): the cycles among blocked fixers, each a list of their results. A fixer's blocking paths are read as
// routeBlocker reads them, and a path is owned by the blocked fixer whose files cover it. In T7.05's Verify K08 (the
// exception) and K11 (its one raise) each waited for the other's half of one constructor's new argument order: a
// blocked hand-off is never integrated, so neither half ever reached the other, and separate retries could only block
// again.
function deadlocksOf(results) {
  const stuck = results.filter(r => !r.direct && r.result && r.result.status === 'blocked' && (r.result.blocked_by || []).length)
  const blocked = {}
  for (const r of stuck) {
    const paths = r.result.blocked_by.flatMap(b => {
      const routed = routeBlocker(b, r.task, waveCount)
      return [...routed.sent, ...routed.kept].map(s => s.file)
    })
    blocked[r.task.id] = [...(blocked[r.task.id] || []), ...paths]
  }
  const owners = {}
  for (const path of Object.values(blocked).flat()) {
    const owner = stuck.find(s => (s.task.files || []).some(x => globCovers(x, path)))
    if (owner) owners[path] = owner.task.id
  }
  return cyclesOf(blocked, owners).map(ids => stuck.filter(r => ids.includes(r.task.id)))
}
// TKT-19 (T7.05): the one fixer of a cycle, owning the union of its fixers' files and given their items and every
// blocked_by entry of the cycle, so that one agent brings every side of the interface they share to the plan's. It is the
// retry of the cycle's fixers, in place of a retry each.
function deadlockFixer(cycle, groups) {
  const ids = [...new Set(cycle.map(r => r.task.id))]
  const merged = mergeTasks(cycle.map(r => r.task))
  const plan = merged.id.slice(4).split('+').filter(id => /^K\d{2,}$/.test(id))
  const entries = cycle.flatMap(r => r.result.blocked_by.map(b => ({ file: normalise(b.file), check: 'blocked by each other', detail: `${String(b.problem || '').trim()} (reported by ${r.task.id})` })))
  const items = [...groups.filter(g => cycle.some(r => r.task === g.task)).flatMap(g => g.items), ...entries]
  const briefs = plan.length ? ` Read the approved brief of each first: python3 .claude/scripts/tickets/plan.py task --ticket ${ID} --id <task> for ${plan.join(', ')}.` : ''
  const task = {
    ...merged,
    brief: `The fixers ${ids.join(' and ')} were each blocked by a file another of them owns (a deadlock, TKT-19): you own all their files now. ` +
      `Bring every side of the interface they share to the one the approved plan pins, so that every blocked_by entry below is resolved; ` +
      `an entry on a file you still may not change goes to blocked_by again.${briefs}`,
  }
  return { task, items: items.filter((it, i) => items.findIndex(x => x.file === it.file && x.detail === it.detail) === i) }
}
// The fixers of one pass that deadlock are merged: their groups leave the retry, and one fixer per cycle joins it.
function mergeDeadlocks(results, groups, label) {
  const cycles = deadlocksOf(results)
  for (const cycle of cycles) {
    const ids = [...new Set(cycle.map(r => r.task.id))].join(', ')
    log(`${label}: ${ids} are blocked by each other's files; they are merged into one fixer that owns them all (TKT-19)`)
    note(`${label}: ${ids} blocked by each other's files, merged into one fixer`, 'workers', '🪢')
  }
  return { cycles, fixers: cycles.map(c => deadlockFixer(c, groups)) }
}
// TKT-19 (gap 18): a fixer of a verify or review round is blocked like a wave's task, by a file another task owns (T1.19:
// K05 blocked three rounds in a row by K01's stale test). Each such file goes, in the same round, to its owner, and the
// blocked fixer is retried once with its original items. A file no task of the plan owns is not sent (L-44).
// TKT-19 (T7.05): a path another fixer of the same deadlock covers is not sent to its owner: the cycle's one fixer takes it.
function blockersOf(fixed, cycles) {
  // REQ-T06-10 (criteria 1, 2, 3, 8): each blocked_by entry is routed path by path (every task has run by now): a path an
  // owner has run goes to it, one it has not run is kept for it, and the blocked task's own files and unowned ones are not sent.
  const inCycle = (r, file) => (cycles || []).some(c => c.includes(r) && c.some(o => o !== r && (o.task.files || []).some(x => globCovers(x, file))))
  return fixed.filter(r => r.result && r.result.status === 'blocked').flatMap(r => (r.result.blocked_by || []).flatMap(b => {
    const routed = routeBlocker(b, r.task, waveCount)
    keepWaiting(routed.kept)
    return routed.sent.filter(s => !inCycle(r, s.file))
      .map(s => ({ file: s.file, check: 'blocked', detail: `${s.problem} (reported by ${r.task.id}, which it blocks)`, by: r.task }))
  }))
}
async function fixRound(items, label) {
  const groups = groupFixes(items)
  log(`${label}: ${items.length} problem(s) sent to ${groups.length} fixer(s): ${groups.map(g => g.task.id).join(', ')}`)
  // REQ-T06-10 (criterion 9): a fixer blocked only by its own files is counted as done before it is integrated.
  const results = (await runFixers(groups, label)).map(ownOnly)
  const handed = results.filter(r => !r.direct)
  collect(handed)
  await integrate(handed, label)
  const stuck = stuckOf(handed)
  const held = holdUnowned(await adoptUnowned(stuck, label), label)
  // TKT-19 (T3.28): a path in no file of the repository is given to no one: its failing test goes to its owner below.
  // L-135: a disproved claim gives no file, but its fixer is retried once, as one given its file.
  // TKT-19 (T9.71): a file given to another fixer of this round is that fixer's: the blocked one is routed, never given it.
  const givenNow = stuck.filter(u => !notInRepository.has(u.file) && !disprovedClaim(u) && !passedOn.has(claimKey(u)))
  const adopters = groups.filter(g => stuck.some(u => u.task === g.task.id && (givenNow.includes(u) || disprovedClaim(u))) && !held.has(g.task.id))
  for (const g of adopters) {
    givenNow.filter(u => u.task === g.task.id && !g.task.files.includes(u.file)).forEach(u => g.task.files.push(u.file))
  }
  // TKT-19 (T7.05): fixers blocked by each other's files become one fixer, the retry of all of them; their other
  // blocking files still go to their owners first.
  const open = results.filter(r => !held.has(r.task.id))
  const first = mergeDeadlocks(open, groups, label)
  const blockers = blockersOf(open, first.cycles)
  const reported = await reportedItems(results.filter(r => !r.direct), label)
  if (!blockers.length && !adopters.length && !reported.length && !first.fixers.length) return
  const deadlocks = new Set(first.cycles.flat().map(r => r.task))
  const blocked = [...new Set(blockers.map(b => b.by))]
  if (blockers.length) {
    log(`${label}: ${blockers.length} file(s) of other tasks block ${blocked.map(t => t.id).join(', ')}; their owners fix them before the retry (TKT-19)`)
    note(`${label}: ${blockers.length} blocking file(s) sent to their owners: ${blockers.map(b => b.file).join(', ')}`, 'workers', '🔁')
  }
  let retry = groups.filter(g => (blocked.includes(g.task) || adopters.includes(g)) && !deadlocks.has(g.task))
  const merged = [...first.fixers]
  if (blockers.length || reported.length) {
    const ownedGroups = groupFixes([...blockers.map(({ by, ...item }) => item), ...reported])
    const owned = await runFixers(ownedGroups, label)
    const ownedHanded = owned.filter(r => !r.direct)
    collect(ownedHanded)
    await integrate(ownedHanded, label)
    const ownedHeld = holdUnowned(stuckOf(ownedHanded), label)
    keepReported(ownedHanded, label)
    // TKT-19 (T7.05): owners blocked by each other's files, or by the files of a fixer waiting for its retry, are merged
    // too, once: the merged fixer is the last pass of the round, never routed again.
    const waiting = results.filter(r => retry.some(g => g.task === r.task) && !adopters.some(g => g.task === r.task))
    const later = mergeDeadlocks([...waiting, ...ownedHanded.filter(r => !ownedHeld.has(r.task.id))], [...groups, ...ownedGroups], label)
    const joined = new Set(later.cycles.flat().map(r => r.task))
    retry = retry.filter(g => !joined.has(g.task))
    merged.push(...later.fixers)
  }
  // TKT-19 (T7.05): each merged fixer runs once and is integrated before the other retries, which may wait for its files.
  for (const pass of [merged, retry]) {
    if (!pass.length) continue
    log(pass === merged ? `${label}: running ${pass.length} merged fixer(s) of fixers blocked by each other, once` : `${label}: retrying ${pass.length} blocked fixer(s) once`)
    const again = (await runFixers(pass, label)).filter(r => !r.direct)
    collect(again)
    await integrate(again, label)
    holdUnowned(stuckOf(again), label)
    keepReported(again, label)
  }
}
// TKT-19 (2026-12-01): a fix that needs a new path under the task's own folders (T1.40's entity_operations.py beside
// K09's base classes, T1.42's K01 tests moved to a new modules/ sub-folder) no longer stops for a plan change.
const FIX_NEW_FILES = 'A fix may also add new files, or move your own files, under the folders of your files (a new sub-folder included): ' +
  'integrate adds them to your task. Any other file goes to blocked_by (TKT-19).'
// TKT-6, TKT-19 (T6.05, 2026-12-18): told only to merge develop's version of a README into its change, a doc-writer
// wrote the file again with its own wording in the one paragraph develop had also changed, and three check rounds
// failed on the same file. An "onto develop" failure now names the 3-way merge checks.py wrote and quotes each hunk
// that conflicts; its detail reaches the fixer whole, in the JSON of its items, and the fixer is told how it merges.
const ONTO_DEVELOP_FIX = 'An "onto develop" failure means origin/develop changed the same lines of the file. Its detail ' +
  'names the 3-way merge checks.py wrote, with its conflict markers, and quotes each conflicting hunk, your side and ' +
  "develop's. Make each of those hunks equal develop's side (or the base), word for word, and put your own lines outside " +
  'them, never on a line right next to one; never rewrite the file from your own version.'
// TKT-6 (T8.05, T9.05 and T5.09, 2026-12-22): checks.py judges the view of PLAN.md with the renderer of its clean tree,
// develop with the ticket's own changes. The DOC-PLAN.md scribe redrew it with plan.py render in the main checkout,
// whose renderer carried another running ticket's uncommitted change (T5.31), and the next round failed again on "the
// readable view is out of date". checks.py --render-plan draws it in the check's own tree and writes back PLAN.md only.
const PLAN_VIEW = 'plan view'
const PLAN_VIEW_FIX = `A "plan view" failure means the readable view of PLAN.md is not the one the check's renderer draws. ` +
  `Draw it with python3 .claude/scripts/tickets/checks.py --ticket ${ID} --render-plan, which draws it in the tree the check ` +
  'ran in and writes back PLAN.md only. Never run plan.py render in the main checkout for it, and never edit the view or the json block by hand.'
// TKT-7 (T7.05, 2026-12-24, L-174): the DOC-PLAN.md scribe sent to fix a "ticket refs" failure ran ticket_refs.py sync,
// which fixed it in seconds, then the whole checks.py --ticket T7.05 on its own, for 10 minutes 12 s until its Bash
// timeout. A document's fixer is given the fixed command of its failure and told to run nothing more than it and the
// document's own check: the verifier runs every check again after the round. guard_git.py refuses the full checks.py to
// a document agent (ChecksGuard), so a fixer that tries anyway loses one call, not ten minutes.
const TICKET_REFS = 'ticket refs'
const TICKET_REFS_FIX = 'A "ticket refs" failure means the 📚 Specifications section of PLAN.md or PROGRESS.md is out of date. ' +
  `Fix it with python3 .claude/scripts/tickets/ticket_refs.py sync --ticket ${ID}, which copies it from TICKET.md into both, ` +
  `then confirm with python3 .claude/scripts/tickets/ticket_refs.py check --ticket ${ID}, which prints nothing once it is fixed. ` +
  'Never write that section by hand.'
const DOC_FIX_SCOPE = 'Run only the command that fixes your document and its own check, nothing else: never a full ' +
  'checks.py run, and no tests. The verifier runs every check again after this fix (TKT-7), and the hook refuses the full checks.py to a document agent.'
// TKT-3, TKT-19 (T7.05, 2026-12-24): K102's blocked_by asked that a raise "must pass (cause, action, changed)", while the
// approved interface of K08, K11 and K02 pinned SEInferenceFolderChangedError(changed, cause, action). K02 and K08
// followed the request, K11 kept the plan's order, and the three fixers deadlocked. A request another task writes is a
// claim, never a change of the approved interface: a fixer given one is told that the plan wins.
const PINNED_INTERFACE = 'A problem another task reported (its blocked_by) is a request, not the plan: when it contradicts the interface ' +
  'your approved brief pins (python3 .claude/scripts/tickets/plan.py task), the pinned interface wins and every side follows it. ' +
  'Changing that interface is a plan change only the person approves (TKT-3): never make it for a request; say in blocked_by why the request is wrong.'
const REQUESTED = new Set(['blocked', 'blocked by each other', 'a problem another task reported'])
function fixNotes(items) {
  return [FIX_NEW_FILES, ...(items.some(i => i.check === ONTO_DEVELOP) ? [ONTO_DEVELOP_FIX] : []),
    ...(items.some(i => i.check === TICKET_REFS) ? [TICKET_REFS_FIX] : []),
    ...(items.some(i => REQUESTED.has(i.check)) ? [PINNED_INTERFACE] : [])].join('\n')
}
async function runFixers(groups, label) {
  return limited(groups, MAX_PARALLEL, g => {
    if (g.task.direct) {
      // The ticket's own documents are in the main checkout, uncommitted: no worktree and no hand-off.
      const onto = g.items.some(i => i.check === ONTO_DEVELOP) ? `\n${ONTO_DEVELOP_FIX}` : ''
      const view = g.items.some(i => i.check === PLAN_VIEW) ? `\n${PLAN_VIEW_FIX}` : ''
      const refs = g.items.some(i => i.check === TICKET_REFS) ? `\n${TICKET_REFS_FIX}` : ''
      return agent(inHome(`Fix only these problems in ${g.task.files.join(', ')}, and change no other file: ${JSON.stringify(g.items)}${onto}${view}${refs}\n${DOC_FIX_SCOPE}`), {
        agentType: g.task.agent, phase: label, label: `${g.task.id} ${g.task.agent} (fix)`,
      }).then(r => ({ task: g.task, result: r ? { status: 'done', blocked_by: [], assumptions: [], decisions: [] } : null, direct: true }))
    }
    // REQ-T06-11: a worktree fixer that ends without its result is retried once, as a worker is.
    const fix = [`Fix only these problems, within your files: ${JSON.stringify(g.items)}\n${fixNotes(g.items)}`, claimNoteFor(g.task)].filter(Boolean).join('\n')
    return askOnce(g.task, earlier => workerPrompt(g.task, [fix, earlier].filter(Boolean).join('\n')), {
      agentType: g.task.agent, isolation: 'worktree', schema: RESULT, phase: label, label: `${g.task.id} ${g.task.agent} (fix)`,
    }, `${g.task.id} ${g.task.agent} (fix retry)`).then(ran => ({ task: g.task, result: ran.result }))
  })
}

// Gate ---------------------------------------------------------------------------------------------------------
phase('Gate')
// LV-P0-04: the whole gate is one runner step, every verdict its own exit code (L-31): the plan's status line, its
// outline, the tasks already integrated (TKT-11), the open findings of the last review (TKT-12), check_plan.py (TKT-3)
// and the start rule (TKT-16), then, only when all of them passed, ticket_tree.py prepare and the board move. It
// replaces the scribe that read the plan, two runners and the sonnet integrator that ran prepare.
// TKT-16: the start rule. Every prerequisite merged on develop, no open ticket on the same areas, no field ticket
// before its campaign. --force (the person's choice) logs the problems and goes on. TKT-23: a ticket already done
// (merged, or its issue closed) or already finished (its pull request open) is refused even with --force.
// TKT-3, TKT-11: check_plan_paths.py reads the approved plan against the tree once its prerequisites are merged. A plan
// is approved before they merge, and T1.12 stopped twice mid-run on it: K25 was to build in "T1.06's
// .../api/http/app_builder.py", which T1.06 never built, and K26 owned the README of backend/services/, which T1.37
// had removed. A stale path stops the run here, before prepare and any wave, for the person to fix the plan. With
// --force (a prerequisite may not be merged) its problems are noted and the run goes on.
// TKT-7: the outline is not a gate step. A haiku runner does not relay a 28.6 KB line word for word: T1.44's 83 tasks
// stopped its run three times at the gate, the runner summing the outline up in place of copying it. It is read after the
// gate's verdicts in parts (plan.py outline --part I/N), each in its own runner call, joined by task id. The parts are cut
// by size, never by task count: three parts by count grew with the plan, T7.05's 117 tasks gave 22.5 KB, 25.9 KB and
// 29.0 KB, and the runners of the last two summed them up. The gate reads only how many parts there are (--parts).
// TKT-7: status and prepare run --brief. The gate reads their integrated tasks, home and tree, never the ticket's own
// files, which a ticket of about 90 files printed twice, some 40 KB that overflowed the runner (gap 5 of T1.17).
// L-126: prepare runs --mark-readmes, so that an own worktree whose only conflicts with develop are READMEs exits 3 with
// their merge written, conflict markers included, instead of refusing; any other conflict exits 1, as before.
const PLAN_FILE = `docs/tickets/${ID}/PLAN.md`
const REVIEW_STATE = `docs/tickets/${ID}/tests-evidences/review-findings.json`
const GATE_STEPS = [
  // TKT-36, BR-F5-11: the claim step never carries --force.
  { name: 'claim', command: `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}` },
  { name: 'status', command: `grep -m1 '^\\*\\*Plan:\\*\\*' ${PLAN_FILE}; grep -m1 '^\\*\\*Push:\\*\\*' ${PLAN_FILE}; grep -qx '\\*\\*Plan:\\*\\* 🟢 Approved[[:space:]]*' ${PLAN_FILE}` },
  { name: 'integrated', command: `python3 .claude/scripts/tickets/ticket_tree.py status --ticket ${ID} --brief` },
  { name: 'review', command: `cat ${REVIEW_STATE}` },
  { name: 'plan', command: `python3 .claude/skills/ticket/scripts/check_plan.py ${ID}` },
  { name: 'parts', command: `python3 .claude/scripts/tickets/plan.py outline --ticket ${ID} --parts` },
  { name: 'start', command: `python3 .claude/scripts/tickets/tickets.py check --ticket ${ID} --gate${FORCE ? ' --force' : ''}` },
  { name: 'paths', command: `python3 .claude/skills/ticket/scripts/check_plan_paths.py ${ID}`, when: ['plan'] },
  { name: 'prepare', command: `python3 .claude/scripts/tickets/ticket_tree.py prepare --ticket ${ID} --brief --mark-readmes`, when: ['status', 'integrated', 'plan', 'claim', 'start', ...(FORCE ? [] : ['paths'])] },
  { name: 'board', command: `python3 .claude/scripts/github/board.py move --ticket ${ID} --status running`, when: ['prepare'] },
  { name: 'settings', command: 'cat .claude/harness.json' },
]
const gate = await runSteps('', GATE_STEPS, { label: `gate ${ID}` })
applySettings(gate && gate.settings && gate.settings.exit_code === 0 && Array.isArray(gate.settings.output) ? gate.settings.output : [])
// TKT-7: runSteps returns a gate only once every step that ran reported its marks, so "Plan not approved" below is read
// only from a status step that ran and printed no approved line; a runner refused at every attempt is reported as such,
// with what it did (L-112: it answered before its command had finished), never as "returned no output".
if (!gate) return { ticket: ID, stopped: `The gate's runner ${silenceText(RUNNER_SILENCES[`gate ${ID}`])}: its answers were refused and nothing was started. Run /ticket-run ${ID} again.` }
const statusLines = gate.status.output.map(l => String(l).trim())
const planStatus = statusLines.find(l => l.startsWith('**Plan:**')) || 'no status line'
if (verdictOf(gate.status, { exit: 0, quiet: false }).passed !== true) {
  return { ticket: ID, stopped: `Plan not approved (${planStatus}). Approve it in ${PLAN_FILE} first.` }
}
const planCheck = verdictOf(gate.plan, { exit: 0, quiet: true })
if (!planCheck.passed) {
  return { ticket: ID, stopped: 'PLAN.md fails check_plan.py', problems: planCheck.problems.length ? planCheck.problems : ['check_plan.py did not report'] }
}
// TKT-36, BR-F5-11: no verified assignee stops the run, whatever FORCE is.
const claimCheck = verdictOf(gate.claim, { exit: 0, quiet: false })
if (!claimCheck.passed) {
  return { ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)',
    problems: claimCheck.problems.length ? claimCheck.problems : ['tickets.py claim did not report'],
    next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-run ${ID} again.` }
}
const startRule = verdictOf(gate.start, { exit: 0, quiet: false })
// L-70: a finished ticket whose pull request goes red has no run left (finish removed its state), and nothing could
// commit its fix: T0.09's went through a branch made by hand (#179). The run routes it to ticket_tree.py fixup, which
// commits the fix as a second commit of the ticket and pushes it to the same pull request.
if (!startRule.passed && startRule.problems.some(p => String(p).includes('already finished'))) {
  return { ticket: ID, stopped: `${ID} is finished: its commit waits in the open pull request of feature/tickets (TKT-23)`, problems: startRule.problems,
    next: `If that pull request is red, fix the files in the main checkout on feature/tickets, or in the ticket's own home on feature/<ID>, then run ` +
      `python3 .claude/scripts/tickets/ticket_tree.py fixup --ticket ${ID} --subject "<what the fix does>" --path <file> [--path <file> ...]: ` +
      `it commits only those files as a second commit of ${ID} and pushes it to the same pull request (L-70).` }
}
if (!startRule.passed) {
  return { ticket: ID, stopped: 'The start rule refuses this ticket for now (TKT-16)', problems: startRule.problems.length ? startRule.problems : ['tickets.py check did not report'],
    next: `Wait for what it names, or run /ticket-run ${ID} --force to start anyway.` }
}
if (startRule.problems.length) note(`Started with --force despite: ${startRule.problems.join(' / ')}`, '👤 person', '⚠️')
const pathsCheck = verdictOf(gate.paths, { exit: 0, quiet: true })
if (!pathsCheck.passed && !FORCE) {
  return { ticket: ID, stopped: 'PLAN.md names paths that are not in the tree now that its prerequisites are merged (TKT-3)',
    problems: pathsCheck.problems.length ? pathsCheck.problems : ['check_plan_paths.py did not report'],
    next: `Nothing was started. Fix the plan in ${PLAN_FILE}: for each path named, point the brief at what the prerequisite really built, ` +
      `give a task the path it creates, or drop the work that needs it; render it with python3 .claude/scripts/tickets/plan.py render --ticket ${ID}, ` +
      `have the person approve the change, record it in 📝 Events with python3 .claude/scripts/reports/progress.py event --ticket ${ID} --row "| <the plan change> | 👤 person | 🟢 |", ` +
      `then run /ticket-run ${ID} again (TKT-11).` }
}
if (!pathsCheck.passed) note(`Started with --force despite stale plan paths: ${pathsCheck.problems.join(' / ') || 'check_plan_paths.py did not report'}`, '👤 person', '⚠️')
const partCount = gate.parts.exit_code === 0 ? jsonOf(gate.parts.output) : null
if (!Number.isInteger(partCount) || partCount < 1) {
  return { ticket: ID, stopped: 'The plan outline or the integrated tasks could not be read', problems: [`plan.py outline --parts gave no number of parts (exit ${gate.parts.exit_code})`, ...gate.parts.output] }
}
const outlineParts = await Promise.all(Array.from({ length: partCount }, (_, i) => runSteps('', [
  { name: 'outline', json: 'tasks', command: `python3 .claude/scripts/tickets/plan.py outline --ticket ${ID} --part ${i + 1}/${partCount}` },
], { label: `outline ${i + 1}/${partCount} ${ID}` })))
const outlineRead = outlineParts.map(p => (p && p.outline.exit_code === 0 ? jsonOf(p.outline.output) : null))
const outlineById = new Map()
outlineRead.forEach(p => (Array.isArray(p) ? p : []).forEach(t => { if (t && t.id && !outlineById.has(t.id)) outlineById.set(t.id, t) }))
const outline = outlineRead.every(Array.isArray) ? [...outlineById.values()] : null
const integratedState = gate.integrated.exit_code === 0 ? jsonOf(gate.integrated.output) : null
if (!Array.isArray(outline) || !outline.length || !integratedState) {
  const outlineLines = outlineParts.flatMap((p, i) => (p ? p.outline.output : [`outline part ${i + 1}/${partCount}: its runner ${silenceText(RUNNER_SILENCES[`outline ${i + 1}/${partCount} ${ID}`])}`]))
  return { ticket: ID, stopped: 'The plan outline or the integrated tasks could not be read', problems: [...outlineLines, ...gate.integrated.output] }
}
// TKT-7: plan.py outline groups each task's files by folder ({ "dir/": ["name"] }) to stay under the runner's limit.
const tasks = outline.map(t => ({ ...t, files: Array.isArray(t.files) ? t.files : Object.entries(t.files || {}).flatMap(([dir, names]) => names.map(n => dir + n)) }))
// TKT-7, L-215: the joined outline must give every task the fields the run reads, and a number of waves. In T9.28 a task
// without its "wave" made the number of waves NaN: the wave loop never ran, and the run went to Verify and Review with
// no task integrated. The parts' runners are asked again for such a part (``json: 'tasks'``); if a task still lacks a
// field, the run stops here, naming the task and the field, and never skips the waves.
const taskFlaws = outline.map(taskFlawOf).filter(Boolean)
const waveCount = Math.max(...tasks.map(t => t.wave))
if (taskFlaws.length || !Number.isInteger(waveCount) || waveCount < 1) {
  return { ticket: ID, stopped: 'The plan outline or the integrated tasks could not be read',
    problems: taskFlaws.length ? taskFlaws.map(f => `plan outline: ${f}`) : [`plan outline: the tasks give no number of waves (${waveCount})`],
    next: `Nothing was started. Check the json block of ${PLAN_FILE} with python3 .claude/scripts/tickets/check_plan.py ${ID}: ` +
      `once it prints nothing, the outline was relayed without the field, so run /ticket-run ${ID} again (TKT-11).` }
}
const alreadyDone = new Set(Array.isArray(integratedState.integrated) ? integratedState.integrated : [])
// TKT-12, LV-P0-07: the blocking findings the last review of an earlier run left open, and the tree it reviewed.
const reviewState = gate.review.exit_code === 0 ? jsonOf(gate.review.output) : null
const openReview = reviewState && Array.isArray(reviewState.blocking) && reviewState.blocking.length
  ? { tree: /^[0-9a-f]{7,40}$/.test(String(reviewState.tree || '')) ? String(reviewState.tree) : '', blocking: reviewState.blocking }
  : null
const gatePush = statusLines.find(l => l.startsWith('**Push:**')) || ''
if (alreadyDone.size) log(`Re-run: ${alreadyDone.size} task(s) already integrated on ticket/${ID} are skipped (TKT-11): ${[...alreadyDone].join(', ')}`)
// TKT-11, L-182, L-183: status lists under changed an integrated task whose material definition (agent, files,
// interface, depends_on, done_when, or the code its brief names) is not the one recorded at its integration, or that has
// none recorded, such as a task of the plan before a re-plan that reused its ID (T5.26, 2026-12-25). It runs again, and
// the run says so; a plan change of prose only lists none, so the person's push approval stands.
const changedTasks = Array.isArray(integratedState.changed) ? integratedState.changed.map(String).filter(id => tasks.some(t => t.id === id)) : []
if (changedTasks.length) {
  log(`Re-run: ${changedTasks.length} integrated task(s) changed since their integration, or with no recorded definition, run again (TKT-11): ${changedTasks.join(', ')}`)
  note(`Run again, their definition changed since their integration: ${changedTasks.join(', ')}`, 'workflow', '🔁')
}
// TKT-18: the person approved the push of the code they reviewed. Every task is integrated and the review is done, so
// this run only checks the code again (the person may have changed it), then commits and pushes. An approval written
// before every task is integrated does not count: the person has not seen that code yet.
const pushOnly = Boolean(gatePush === PUSH_APPROVED && tasks.every(t => alreadyDone.has(t.id)))
if (pushOnly) {
  log(`Push approved by the person (TKT-18): checks, then the commit and the pull request`)
  note('Push approved after the code review', '👤 person', '🟢')
}
// L-126: a ticket whose own worktree conflicts with develop only on READMEs no longer stops at its gate. On 2026-12-19,
// T3.13's merge stopped T3.35 and T3.26 there: prepare refused to move their worktrees for the sentence of the graph's
// most connected nodes and for lines both added beside one both changed, in READMEs only, and the person merged them by
// hand. prepare --mark-readmes then exits README_CONFLICT with each such README written with its merge and conflict
// markers: the integrator keeps both sides, follow-develop --resolved moves the worktree, and prepare and the board move
// run again. Any other conflict exits 1 and stops the run, as before; the READMEs are checked later as usual.
const README_CONFLICT = 3
// L-126, L-139: how the integrator keeps both sides of each README ticket_tree.py wrote with its conflict markers, at the
// gate (prepare) and at Finish (finish), the one text both briefs share.
const README_MARKERS = `"<<<<<<< ticket", "||||||| base", "=======" and ">>>>>>> develop"`
const README_MERGE = `Resolve every conflict of these files, and change no other file, ` +
  `by keeping both sides' content: every line either side added stays once, develop's first; where both changed the same line, write one line ` +
  `that holds both changes. Keep every table row, list line and 📁 Structure entry of both, with the tree's ├── and └── fixed; the sentence ` +
  `naming the graph's most connected nodes keeps develop's version, as the graphs and that sentence are written again only when the phase ends (TKT-29). ` +
  `Leave no conflict marker`
let prepareStep = gate.prepare
let boardStep = gate.board
if (prepareStep.exit_code === README_CONFLICT) {
  const marked = jsonOf(prepareStep.output) || {}
  const readmes = Array.isArray(marked.readmes) ? marked.readmes.map(String).filter(Boolean) : []
  const where = String(marked.home || '')
  if (!readmes.length || !where) {
    return { ticket: ID, stopped: `The main checkout could not take the ticket on feature/tickets (TKT-16)`, problems: prepareStep.output.length ? prepareStep.output : ['prepare did not report'] }
  }
  log(`develop moved: ${readmes.length} README(s) of ${where} conflict with it, the integrator merges them (L-126): ${readmes.join(', ')}`)
  let merged = null
  try {
    merged = await agent(
      `Ticket ${ID}: develop moved, and the only files of ${where} that conflict with it are these READMEs: ${readmes.join(', ')}. ` +
      `Work in ${where} (cd ${where}). ticket_tree.py wrote into each its three-way merge, every conflict between the lines ` +
      `${README_MARKERS} (L-126). ${README_MERGE}, and run no git command and no ticket_tree.py command: the workflow moves the worktree afterwards with ` +
      `follow-develop --resolved. Return the files you merged in conflicts_resolved, each one you could not merge in blocked with why, ` +
      `integrated [] and tree "".`,
      { agentType: 'integrator', schema: MERGE, phase: 'Gate', label: `integrator readmes ${ID}` },
    )
  } catch (error) {
    log(`The integrator of the READMEs ended without a result: ${String((error && error.message) || error)}`)
  }
  if (!merged || !Array.isArray(merged.blocked) || merged.blocked.length) {
    return { ticket: ID, stopped: 'The READMEs that conflict with develop could not be merged (L-126, TKT-16)',
      problems: merged && Array.isArray(merged.blocked) && merged.blocked.length ? merged.blocked : ['the integrator did not report'],
      next: `Merge the conflict markers of ${readmes.join(', ')} in ${where} by hand, keeping both sides, then run ` +
        `python3 .claude/scripts/tickets/ticket_tree.py follow-develop --ticket ${ID} ${readmes.map(f => `--resolved ${f}`).join(' ')} and /ticket-run ${ID} again.` }
  }
  note(`develop moved: ${readmes.join(', ')} merged with it, both sides kept (L-126)`, 'integrator', '✅')
  const resolvedArgs = readmes.map(f => `--resolved ${shellQuote(f)}`).join(' ')
  const again = await runSteps('', [
    { name: 'follow', command: `python3 .claude/scripts/tickets/ticket_tree.py follow-develop --ticket ${ID} ${resolvedArgs}` },
    { name: 'prepare_again', command: `python3 .claude/scripts/tickets/ticket_tree.py prepare --ticket ${ID} --brief --mark-readmes`, when: ['follow'] },
    { name: 'board_again', command: `python3 .claude/scripts/github/board.py move --ticket ${ID} --status running`, when: ['prepare_again'] },
  ], { phase: 'Gate', label: `follow develop ${ID}` })
  if (!again) return { ticket: ID, stopped: `The runner of follow-develop ${silenceText(RUNNER_SILENCES[`follow develop ${ID}`])}: run /ticket-run ${ID} again.` }
  prepareStep = again.follow.exit_code === 0 ? again.prepare_again : again.follow
  boardStep = again.board_again
}
// ticket_tree.py prepare puts the main checkout on feature/tickets, the branch every running ticket shares (from
// origin/develop when no other ticket runs), and records the ticket's own files (TKT-16). A board that cannot be
// reached (gh missing or offline) never stops the run.
const prepared = prepareStep.exit_code === 0 ? jsonOf(prepareStep.output) : null
if (!prepared || !prepared.home) {
  return { ticket: ID, stopped: `The main checkout could not take the ticket on feature/tickets (TKT-16)`, problems: prepareStep.output.length ? prepareStep.output : ['prepare did not report'] }
}
if (boardStep.exit_code !== 0) log(`board.py move did not move the card (exit ${boardStep.exit_code}): the run goes on`)
HOME = String(prepared.home)
BRANCH = String(prepared.branch || BRANCH)
log(`Ticket ${ID} works in ${HOME} on ${BRANCH}`)
if (/^[0-9a-f]{7,40}$/.test(String(prepared.tree || ''))) currentTree = String(prepared.tree)

// Waves --------------------------------------------------------------------------------------------------------
phase('Waves')
const assumptions = []
const decisions = []
function collect(results) {
  results.forEach(r => {
    if (!r.result) return
    assumptions.push(...r.result.assumptions.map(a => `${r.task.id}: ${a}`))
    decisions.push(...(r.result.decisions || []).map(d => ({ task: r.task.id, ...d })))
  })
}
// L-37: a task blocked only by files that a later wave of the plan writes did its own work: those files are missing,
// not wrong (TKT-19). It counts as done instead of stopping the ticket.
function laterOnly(r, w) {
  const b = (r.result && r.result.status === 'blocked' && r.result.blocked_by) || []
  // REQ-T06-10 (criteria 1, 8): each entry is routed path by path; the task counts as done when nothing is sent or unowned
  // and its problems are kept for owners of later waves, which fix them when they run.
  const routed = b.map(x => routeBlocker(x, r.task, w))
  const later = b.length > 0 && routed.every(x => x.kept.length > 0 && !x.sent.length && !x.unowned.length)
  if (!later) return r
  routed.forEach(x => keepWaiting(x.kept))
  log(`${r.task.id}: blocked only by files of later waves (${b.map(x => x.file).join(', ')}), counted as done (L-37)`)
  note(`${r.task.id}: blocked only by files later waves write, counted as done`, 'workers', '✅')
  return { task: r.task, result: { ...r.result, status: 'done' } }
}
// L-44: a blocking file that no task of the plan owns (neither an earlier wave nor a later one) has no owner to fix it,
// so retrying the blocked task fails the same way (T1.18: K07 blocked by .github/workflows/agent.yml, retried for
// nothing). Each such file, with the task it blocks and the worker's problem, stops the run for a plan change (TKT-11).
function unownedBlockers(r) {
  const b = (r.result && r.result.status === 'blocked' && r.result.blocked_by) || []
  // REQ-T06-10 (criterion 7): a path of the blocker that no task owns, found as routeBlocker reads the blocker.
  // L-135: a refused hand-off's path is integrate's judgement, not a worker's word: never checked as a claim.
  const found = b.flatMap(x => routeBlocker(x, r.task, r.task.wave).unowned
    .map(file => ({ task: r.task.id, file, problem: String(x.problem || '').trim() })))
  if (r.handOffRefused) found.forEach(u => handedOff.add(claimKey(u)))
  return found
}
// L-107: the retries a wave gives a task blocked by files of earlier tasks, one per file not asked yet, at most this many.
// T6.05 (2026-12-18): K21 was blocked by a test of an earlier task, fixed by its owner, then by survey.py of another;
// with one retry per task the run stopped with "K21 not done after one retry", and survey.py's owner never heard of it.
const MAX_WAVE_RETRIES = 3
// L-118: a problem as its words say it, whatever its case, spacing or final full stop, so that a worker quoting the same
// problem again is not taken for a new one.
function problemKey(problem) {
  return String(problem || '').toLowerCase().replace(/\s+/g, ' ').trim().replace(/[.\s]+$/, '')
}
// L-107, L-118: whether the owner of a blocking file was not yet asked, in this wave, to fix the problem now reported for
// it: its file was not asked at all, or only for other problems. asked maps each file to the problems sent for it.
function newToWave(asked, sent) {
  const problems = asked.get(sent.file)
  return !problems || !problems.has(problemKey(sent.problem))
}
// L-107, L-118: the files of earlier tasks a retried task is blocked by again, when each is new to this wave (its owner
// not yet asked to fix that file, or asked only for another problem than the one now reported) and the task names no
// file without an owner. Empty when a blocker came back with a problem already sent (or a loop went round), when a file
// no task owns blocks it, or when it is not blocked: the wave then ends as before.
// T9.14 (2026-12-18): K17's retry was blocked again by test_default.py, fixed once but now flaky under pytest-xdist, and
// by a new conftest.py; the file already asked ended the wave, although its owner had never heard of the new problem.
function newBlockersOf(r, w, asked, ready) {
  const b = (r.result && r.result.status === 'blocked' && r.result.blocked_by) || []
  const routed = b.map(x => routeBlocker(x, r.task, w - 1))
  const sent = routed.flatMap(x => x.sent)
  if (routed.some(x => x.unowned.length) || sent.some(s => !newToWave(asked, s))) return []
  const owned = routed.flatMap(x => x.kept).filter(k => ready.has(k.owner))
  return [...new Set([...sent, ...owned].map(s => s.file))]
}
// L-134: the finished tasks of wave w whose hand-off is not integrated yet and that own a file a blocked task of the
// wave names. A worker's worktree starts from the ticket's home (ticket_tree.py start), so a file of its own wave is
// missing there until its owner is integrated, and a retry before that fails the same way.
// T6.06 (2026-12-21): K04's conftest.py imports K02's sample_release.py; K02 was done, but the wave retried K04 before
// integrating it, the retry was blocked by the same missing file, and the run stopped with "K04 not done after one retry".
function readyOwnersOf(blocked, results, w, early) {
  const owners = new Set(blocked.flatMap(r => ((r.result && r.result.status === 'blocked' && r.result.blocked_by) || [])
    .flatMap(b => routeBlocker(b, r.task, w).sent.map(s => s.owner))))
  return results.filter(r => owners.has(r.task.id) && r.task.wave === w && !early.has(r.task.id) &&
    r.result && r.result.status === 'done')
}
// TKT-3, TKT-23: before each wave after the first one of the run (the gate checked the whole plan), its briefs are read
// for a wait on a ticket that has merged since (check_plan.py --waits). A doc-writer once refused twice over such a
// sentence. A runner that gives no answer, or a checkout without the option, stops nothing.
let wavesRun = 0
async function staleWaits(w, waveTasks) {
  const command = `python3 .claude/skills/ticket/scripts/check_plan.py ${ID} --waits ${waveTasks.map(t => `--task ${JSON.stringify(t.id)}`).join(' ')}`
  const checked = await runExactly(HOME, command, { exit: 0, quiet: true }, { phase: 'Waves', label: `stale waits wave ${w}` })
  return checked && !checked.passed && checked.exit_code === 1 ? checked.problems.map(String) : []
}
for (let w = 1; w <= waveCount; w++) {
  lastWave = w
  const waveTasks = tasks.filter(t => t.wave === w && !alreadyDone.has(t.id))
  if (!waveTasks.length) { log(`Wave ${w}/${waveCount}: nothing left`); continue }
  log(`Wave ${w}/${waveCount}: ${waveTasks.length} tasks`)
  const stale = wavesRun++ ? await staleWaits(w, waveTasks) : []
  if (stale.length) {
    note(`Stopped before wave ${w}: a brief waits for a ticket already done`, 'workflow', '⛔')
    await recordEvents(progress, [{ name: 'timings', command: TIMINGS }], { phase: 'Waves', label: `events ${ID}` })
    return { ticket: ID, assumptions, stopped: `Wave ${w}: a task brief waits for a ticket that is already done`, problems: stale,
      next: `Change ${HOME}/${PLAN_FILE} so that each named brief says what its task does now, have the person approve the change (TKT-11), then run /ticket-run ${ID} again. The integrated work stays uncommitted in ${HOME} on ${BRANCH}.` }
  }
  let results = (await runTasks(waveTasks, 'Waves')).map(r => laterOnly(r, w))
  const unowned = await adoptUnowned(results.flatMap(unownedBlockers), `Wave ${w}`)
  const held = new Set(unowned.map(u => u.task))
  if (unowned.length) {
    log(`Wave ${w}: ${unowned.length} blocking file(s) no task of the plan owns, ${[...held].join(', ')} not retried (L-44): ${unowned.map(u => u.file).join(', ')}`)
    unowned.forEach(u => heldNote(`Wave ${w}`, u))
  }
  // REQ-T06-11: an entry that ended twice without its result (cause set, status failed) is never retried again.
  let retry = results.filter(r => (!r.result || r.result.status !== 'done') && !held.has(r.task.id) && !(r.cause && r.result && r.result.status === 'failed'))
  // L-107, L-118: the files whose owner was asked to fix them in this wave, each with the problems it was sent. The retry
  // budget follows them: a task whose retry is blocked only by files of earlier tasks not asked yet, or asked for another
  // problem, gets their owners' fix and one more retry, up to MAX_WAVE_RETRIES; a blocker that comes back with a problem
  // already sent, a file no earlier task owns or anything else ends the wave as before.
  const asked = new Map()
  // L-134: the tasks of this wave integrated before a retry, so that the blocked task's retry starts from their files,
  // and the files left out of their hand-offs (L-69), sent to their owners with the rest of the wave's.
  const early = new Set()
  const earlySent = []
  let retries = 0
  while (retry.length) {
    retries++
    // L-134: a file of a finished task of this wave is missing from the blocked task's worktree, not wrong: its owner is
    // integrated first, and the retry starts from its file. Only a file of an earlier wave is sent to be fixed.
    const ready = readyOwnersOf(retry, results, w, early)
    if (ready.length) {
      const ids = ready.map(r => r.task.id).join(', ')
      log(`Wave ${w}: ${ids} of this wave own a file that blocks ${retry.map(r => r.task.id).join(', ')}: integrated before the retry (L-134)`)
      note(`Wave ${w}: ${ids} integrated before the retry of ${retry.map(r => r.task.id).join(', ')}, which needs their files`, 'workflow', '🔁')
      const first = await integrate(ready, 'Waves')
      ready.forEach(r => early.add(r.task.id))
      earlySent.push(...((first && first.sent) || []))
    }
    // TKT-19: a task blocked by another task's file (most often a wrong test of wave 1) cannot fix it itself. Its owner
    // fixes it first and the fix is integrated, so that the retry starts from the corrected file instead of failing
    // the same way. The blocked task is never named in check, so that ownersOf does not send the problem back to it.
    // Only files of tasks of earlier waves are sent: a file a later wave writes is not wrong yet, only missing.
    // REQ-T06-10 (criteria 1, 2, 8): each reported blocker is routed path by path with wave w - 1; a problem kept for an
    // owner that has not run waits for it.
    const reported = retry.flatMap(r => ((r.result && r.result.blocked_by) || []).map(b => ({ b, routed: routeBlocker(b, r.task, w - 1) })))
    const fresh = reported.flatMap(x => x.routed.sent.filter(s => newToWave(asked, s)))
    const blockers = fresh.map(s => ({
      file: s.file, check: 'a file that stops another task', detail: `${s.problem} (reported by the task that it blocks)`,
    }))
    reported.forEach(x => keepWaiting(x.routed.kept))
    const notSent = reported.filter(x => !x.routed.sent.length)
    if (notSent.length) {
      log(`Wave ${w}: ${notSent.length} reported blocker(s) not sent, because no earlier task owns them: ${notSent.map(x => x.b.file).join(', ')}`)
    }
    if (blockers.length) {
      log(`Wave ${w}: ${blockers.length} file(s) of other tasks block ${retry.length} task(s); their owners fix them before the retry (TKT-19)`)
      note(`Wave ${w}: ${blockers.length} blocking file(s) sent to their owners: ${blockers.map(b => b.file).join(', ')}`, 'workers', '🔁')
      await fixRound(blockers, 'Waves')
      fresh.forEach(s => asked.set(s.file, (asked.get(s.file) || new Set()).add(problemKey(s.problem))))
    }
    log(`Wave ${w}: retrying ${retry.length} task(s) ${retries === 1 ? 'once' : `again (retry ${retries} of ${MAX_WAVE_RETRIES}, L-107)`}`)
    const again = await runTasks(retry.map(r => r.task), 'Waves',
      `${retries === 1 ? 'A first attempt' : `Attempt ${retries}`} did not finish: ${retry.map(r => (r.result && r.result.note) || 'no result').join(' | ')}. ` +
      `A failure that comes from a file a later wave of the plan writes does not block you: that file is missing, not wrong. Finish your own work and report done (L-37).`)
    results = results.filter(r => !retry.includes(r)).concat(again.map(r => laterOnly(r, w)))
    const retried = results.filter(r => retry.some(x => x.task.id === r.task.id))
    const readyIds = new Set(results.filter(r => r.task.wave === w && !early.has(r.task.id) && r.result && r.result.status === 'done').map(r => r.task.id))
    retry = retried.filter(r => newBlockersOf(r, w, asked, readyIds).length)
    for (const r of retried) {
      const files = regivenFiles(r, w)
      if (!files.length) continue
      files.forEach(f => regivenOnce.add(`${r.task.id}\n${f}`))
      if (!retry.includes(r)) retry.push(r)
      log(`Wave ${w}: ${r.task.id} still blocked by ${files.join(', ')}, inside the ticket's areas: given again, retried once more (TKT-19)`)
      note(`Wave ${w}: ${files.join(', ')} given again to ${r.task.id}, inside the ticket's areas: one more retry`, 'workflow', '➕')
      claimNotes.set(r.task.id, `${files.join(', ')} is yours (ticket_tree.py adopt): make the change yourself and do not report it in blocked_by again (TKT-19).`)
    }
    // L-135: a task that names again, after its retry, a file whose claim was disproved may need it for its own work:
    // the file is given now as before (LV-P0-02), and the task retried once more; a file adopt refuses holds it.
    const insisted = retried.filter(r => !retry.includes(r) && unownedBlockers(r).some(disprovedClaim))
    if (insisted.length) {
      for (const u of await adoptUnowned(insisted.flatMap(unownedBlockers), `Wave ${w}`)) {
        unowned.push(u)
        held.add(u.task)
        heldNote(`Wave ${w}`, u)
      }
      retry.push(...insisted.filter(r => !held.has(r.task.id) && unownedBlockers(r).every(u => given.has(claimKey(u)))))
    }
    if (retry.length && retries >= MAX_WAVE_RETRIES) {
      log(`Wave ${w}: ${retry.map(r => r.task.id).join(', ')} still blocked after ${retries} retries, the bound of a wave (L-107)`)
      note(`Wave ${w}: ${retry.map(r => r.task.id).join(', ')} still blocked after ${retries} retries, not retried again`, 'workflow', '⛔')
      break
    }
    for (const r of retry) {
      const found = newBlockersOf(r, w, asked, readyIds)
      const waveFile = f => ownersOf({ file: f }).some(o => readyIds.has(o.id))
      const missing = found.filter(waveFile).join(', ')
      const files = found.filter(f => !waveFile(f) && !asked.has(f)).join(', ')
      const changed = found.filter(f => !waveFile(f) && asked.has(f)).join(', ')
      if (missing) {
        log(`Wave ${w}: ${r.task.id} now blocked by ${missing}, of a finished task of this wave not integrated yet: integrated, then one more retry (L-134)`)
        note(`Wave ${w}: ${r.task.id} blocked again, by ${missing} of this wave: its owner is integrated, one more retry`, 'workflow', '🔁')
      }
      if (files) {
        log(`Wave ${w}: ${r.task.id} now blocked by ${files}, whose owner was not asked in this wave: sent to it, then one more retry (L-107)`)
        note(`Wave ${w}: ${r.task.id} blocked again, by a new file ${files}: its owner fixes it, one more retry`, 'workflow', '🔁')
      }
      if (changed) {
        log(`Wave ${w}: ${r.task.id} blocked again by ${changed}, with a problem its owner was not asked to fix in this wave: sent to it, then one more retry (L-118)`)
        note(`Wave ${w}: ${r.task.id} blocked again, by ${changed} with a new problem: its owner fixes it, one more retry`, 'workflow', '🔁')
      }
    }
  }
  collect(results)
  const merged = await integrate(results.filter(r => !early.has(r.task.id)), 'Waves')
  // L-69: an existing file of another task that a hand-off changed was left out of it and the rest applied (T0.09:
  // K16's fix lost twice with 42 snapshots of K17). Its owner, of this wave or an earlier one, makes the change if its
  // own work needs it; a later wave's task writes that file anyway.
  // REQ-T06-10 (criteria 1, 8): each file left out is routed like a blocker, to the owners that have run (wave <= w).
  const leftOut = [...earlySent, ...((merged && merged.sent) || [])].map(s => routeBlocker({ file: s.file, problem: s.problem }, { id: '', files: [], wave: w }, w))
  leftOut.forEach(x => keepWaiting(x.kept))
  const sentBack = leftOut.flatMap(x => x.sent).map(s => ({
    file: s.file, check: 'a change another task made to this file', detail: s.problem,
  }))
  if (sentBack.length) {
    log(`Wave ${w}: ${sentBack.length} file(s) left out of hand-offs go to their owners (L-69)`)
    await fixRound(sentBack, 'Waves')
  }
  // TKT-19: a hand-off integrate refused as a whole blocks its task. A path no task owns holds it for a plan change
  // (L-44); otherwise each path goes to its owner (a task of this wave or an earlier one, already integrated), then the
  // task is retried once and integrated again.
  for (const u of await adoptUnowned(results.filter(r => r.handOffRefused).flatMap(unownedBlockers), `Wave ${w}`)) {
    unowned.push(u)
    held.add(u.task)
    heldNote(`Wave ${w}`, u)
  }
  const refusedAgain = results.filter(r => r.handOffRefused && !held.has(r.task.id))
  if (refusedAgain.length) {
    // REQ-T06-10 (criteria 1, 8): each refused path is routed with wave w; the owners that have not run keep it.
    const sent = refusedAgain.flatMap(r => r.result.blocked_by
      .filter(b => !given.has(`${r.task.id}\n${normalise(b.file) || String(b.file)}`))
      .flatMap(b => {
        const routed = routeBlocker(b, r.task, w)
        keepWaiting(routed.kept)
        return routed.sent.map(s => ({
          file: s.file, check: 'a file that stops another task', detail: `${s.problem} (needed by the hand-off of ${r.task.id})`,
        }))
      }))
    if (sent.length) {
      log(`Wave ${w}: ${sent.length} file(s) of other tasks in refused hand-offs go to their owners before the retry (TKT-19)`)
      await fixRound(sent, 'Waves')
    }
    log(`Wave ${w}: retrying ${refusedAgain.length} task(s) whose hand-off was refused, once`)
    const again = (await runTasks(refusedAgain.map(r => r.task), 'Waves',
      `Your first hand-off was refused as a whole, nothing of it applied, because it changed files outside your task: ` +
      `${refusedAgain.flatMap(r => r.result.blocked_by.map(b => b.file)).join(', ')}. Change only the files you may change ` +
      `(a new file only under their folders); list any other file you need in blocked_by with exactly what to change (TKT-19).`))
      .map(r => laterOnly(r, w))
    collect(again)
    await integrate(again, 'Waves')
    for (const u of again.filter(r => r.handOffRefused).flatMap(unownedBlockers)) {
      unowned.push(u)
      held.add(u.task)
    }
    results = results.filter(r => !refusedAgain.includes(r)).concat(again)
  }
  // TKT-19: the problems the finished tasks of this wave report in files they may not change are fixed before the next wave.
  const toFix = await reportedItems(results, `Wave ${w}`)
  if (toFix.length) await fixRound(toFix, 'Waves')
  // A fix round of this wave whose own hand-off a file no task owns refused stops the wave for the same plan change.
  for (const u of planChanges.splice(0)) {
    unowned.push(u)
    held.add(u.task)
  }
  // TKT-19, L-133 (T7.04, 2026-12-21): a guard test that passes once the round's fixes are integrated stops nothing: its
  // blocker is dropped, and a task it alone held is retried once, as a task whose blocker was cleared. L-221: it is judged
  // on the ticket's own tree (checks.py --guard), never in the shared checkout.
  const cleared = await passingGuards(unowned, `Wave ${w}`)
  if (cleared.size) {
    const freed = unowned.filter(u => cleared.has(u.file))
    unowned.splice(0, unowned.length, ...unowned.filter(u => !cleared.has(u.file)))
    const retryNow = results.filter(r => freed.some(u => u.task === r.task.id) && !unowned.some(u => u.task === r.task.id) &&
      (!r.result || r.result.status !== 'done'))
    for (const u of freed) {
      if (!unowned.some(x => x.task === u.task)) held.delete(u.task)
      const then = retryNow.some(r => r.task.id === u.task) ? `${u.task} retried once` : `${u.task} not retried (${held.has(u.task) ? 'held by another file' : 'done'})`
      note(`Wave ${w}: the guard test ${u.file} passes after the round's fixes, on the ticket's own tree: its blocker is dropped, ${then} (TKT-19)`, 'workflow', '🔄')
    }
    // L-221: the retried task is told why, so that it does not report the same files again.
    for (const u of freed.filter(x => retryNow.some(r => r.task.id === x.task))) {
      claimNotes.set(u.task, [claimNotes.get(u.task), otherTicketNote(u.file, '')].filter(Boolean).join('\n'))
    }
    if (retryNow.length) {
      log(`Wave ${w}: retrying ${retryNow.map(r => r.task.id).join(', ')} once, its guard test passing after the round's fixes, on the ticket's own tree (TKT-19)`)
      const again = (await runTasks(retryNow.map(r => r.task), 'Waves',
        `Your first attempt was blocked by a guard test that passes now on the ticket's own tree, after the fixes of this wave: ${[...cleared].join(', ')}. Finish your own work.`))
        .map(r => laterOnly(r, w))
      collect(again)
      await integrate(again, 'Waves')
      for (const u of await adoptUnowned(again.flatMap(unownedBlockers), `Wave ${w}`)) {
        unowned.push(u)
        held.add(u.task)
        heldNote(`Wave ${w}`, u)
      }
      results = results.filter(r => !retryNow.includes(r)).concat(again)
    }
  }
  const okCount = results.filter(r => r.result && r.result.status === 'done').length
  note(`Wave ${w}: ${okCount} of ${results.length} tasks done`, 'workers', okCount === results.length ? '✅' : '❌')
  const failed = results.filter(r => !r.result || r.result.status !== 'done')
  if (failed.length || unowned.length) {
    const stoppedIds = [...new Set([...failed.map(f => f.task.id), ...held])]
    note(`Stopped in wave ${w}: ${stoppedIds.join(', ')} not done`, 'workflow', '❌')
    await recordEvents(progress, [{ name: 'timings', command: TIMINGS }], { phase: 'Waves', label: `events ${ID}` })
    const others = failed.filter(f => !held.has(f.task.id))
    const kept = `The integrated work stays uncommitted in ${HOME} on ${BRANCH}`
    if (!unowned.length) {
      return { ticket: ID, stopped: `Wave ${w}: ${failed.map(f => f.task.id).join(', ')} not done after ${retries > 1 ? `${retries} retries` : 'one retry'}`, assumptions,
        next: `${kept}; /ticket-run ${ID} continues from wave ${w} (TKT-11).` }
    }
    // L-44: the person changes the approved plan; the workflow never retries a task no fix can unblock.
    return { ticket: ID, assumptions, ...planChangeOf(`Wave ${w}`, unowned, others.map(f => f.task.id)) }
  }
}

phase('Verify')
let verdict = null
for (let round = 0; round <= MAX_FIX_ROUNDS; round++) {
  verdict = await verify(`verifier round ${round + 1}`, 'Verify', pushOnly ? 'push' : round === 0 ? 'full' : 'selected')
  note(`Verify ${round + 1}${verdict && verdict.mode && verdict.mode !== 'full' ? ` (${verdict.mode} mode)` : ''}${verdict && verdict.not_applicable && verdict.not_applicable.length ? ` (${verdict.not_applicable.length} not applicable)` : ''}`, 'verifier', verdict && verdict.passed ? '✅ passed' : `❌ ${verdict ? verdict.failures.length : '?'} failures`)
  if (!verdict || verdict.passed || round === MAX_FIX_ROUNDS) break
  // TKT-6: a missing tool or module is the environment's fault; fixers cannot repair it, so stop at once. So are
  // Playwright tests that ran out of time twice, the second time alone, on an overloaded machine (T1.40): a fixer
  // could only make them pass by weakening the test.
  // Environment failures are left to the person; the other failures still go to their owners.
  const fixable = offendersOf(verdict.failures.filter(f => !f.environment))
  if (!fixable.length) {
    log(`Environment failure (${verdict.failures.map(f => f.check).join(', ')}): no fix round, the person fixes the environment`)
    break
  }
  if (verdict.failures.some(f => f.environment)) log(`Environment failures left to the person; the ${fixable.length} other failure(s) go to their owners`)
  // L-34 b: a failure that names no file has no owner; a fix round for it would be spent for nothing. TKT-19: one whose
  // file no task owns is judged by a task of the plan, in the same round.
  const owned = fixable.filter(f => ownersOf(f).length > 0)
  const toJudge = judged(verdict.failures.filter(f => !f.environment))
  if (!owned.length && !toJudge.length) {
    log(`Verify: no failure has an owner (${fixable.map(f => f.file || f.check).join(', ')}): no fix round, the person decides`)
    break
  }
  if (toJudge.length) {
    const what = `failing files no task of the plan owns: ${toJudge.map(f => f.file).join(', ')}. ${toJudge[0].sendTo} judges them (TKT-19)`
    log(`Verify: ${what}`)
    note(`Verify ${round + 1}: ${what}`, 'workflow', '⚖️')
  }
  await fixRound([...owned, ...toJudge], 'Verify')
  if (planChanges.length) break
}
let environmentFailure = Boolean(verdict && !verdict.passed && verdict.failures.some(f => f.environment))

phase('Review')
// TKT-12: round 1 reviews the whole ticket; later rounds only confirm the fixes. Only blocking findings are fixed;
// follow-ups are recorded and never hold the merge.
let review = null
let blocking = []
const followUps = []
function keep(findings) {
  for (const f of findings.filter(x => x.severity !== 'blocking')) {
    if (!followUps.some(x => x.file === f.file && x.change === f.change)) followUps.push(f)
  }
  return findings.filter(x => x.severity === 'blocking')
}
// TKT-12, TKT-29 (T5.26, 2026-12-25, L-180): a review fix (a doc-writer or another fixer) could leave a README out of
// shape, and the run learnt it only from the next full verification, 21 minutes later. After each review fix round, the
// README.md files the fixes changed (ticket_tree.py diff from the tree the reviewer saw) are checked at once with the
// README's own check, readmes.py check on their folders, before the verifier runs; its problems go back to each
// README's owner once, like the other fixers' retries. A README of no README folder (the root's) has no shape to check.
// A false statement is no failing check: the reviewer of the next round re-reads every README line a fix changed.
const README_FILE = /(^|\/)README\.md$/
async function checkFixedReadmes(from, round) {
  if (!/^[0-9a-f]{7,40}$/.test(String(from || ''))) return
  const listed = await runSteps(HOME, [
    { name: 'names', command: `python3 .claude/scripts/tickets/ticket_tree.py diff --ticket ${ID} --from ${from} --name-only` },
    { name: 'folders', command: 'python3 .claude/scripts/docs/readmes.py folders' },
  ], { phase: 'Review', label: `READMEs of review fix ${round + 1}` })
  if (!listed || listed.names.exit_code !== 0 || listed.folders.exit_code !== 0) {
    log(`Review: the READMEs the fixes of round ${round + 1} changed could not be listed; the verifier checks them`)
    return
  }
  const shaped = new Set(listed.folders.output.map(l => String(l).trim()).filter(Boolean))
  const changed = listed.names.output.map(l => String(l).split('\t').pop().trim()).filter(n => README_FILE.test(n))
  const folders = [...new Set(changed.map(n => n.replace(README_FILE, '').replace(/\/+$/, '')))].filter(f => shaped.has(f))
  if (!folders.length) return
  const command = `python3 .claude/scripts/docs/readmes.py check ${folders.map(f => `--folder ${f}`).join(' ')}`
  const checked = await runExactly(HOME, command, { exit: 0, quiet: true }, { phase: 'Review', label: `readmes.py check after review fix ${round + 1}` })
  if (!checked) {
    log(`Review: readmes.py check of ${folders.join(', ')} gave no answer; the verifier checks them`)
    return
  }
  if (checked.passed) {
    note(`Review fix ${round + 1}: ${folders.length} README(s) the fixes changed pass readmes.py check`, 'runner', '✅')
    return
  }
  const problemsOf = f => checked.problems.map(String).filter(p => p.startsWith(`${f}/README.md`))
  const failing = folders.filter(f => problemsOf(f).length)
  const items = (failing.length ? failing : folders).map(f => ({
    file: `${f}/README.md`, check: 'readme',
    detail: `readmes.py check --folder ${f} fails after your review fix: ${(failing.length ? problemsOf(f) : checked.problems).join(' ')}`,
  }))
  log(`Review: readmes.py check fails on ${items.map(i => i.file).join(', ')} after fix round ${round + 1}; back to their owners once (L-180)`)
  note(`Review fix ${round + 1}: readmes.py check fails on ${items.map(i => i.file).join(', ')}, sent back to their owners once`, 'runner', '🔁')
  await fixRound(items, 'Review')
}
// LV-P0-07: a re-run whose previous run stopped on blocking findings (review-findings.json, read at the gate) continues
// with the confirm-only review of those findings, from the tree that review saw: there is never a new full review
// (P0 paid 8 extra full opus reviews for it). The tree the last review saw is kept for the next re-run.
let lastReviewedTree = ''
if (pushOnly) log('Review skipped: it was done before the person reviewed the code (TKT-18)')
if (verdict && verdict.passed && !pushOnly && !planChanges.length) {
  let reviewedTree = null
  if (openReview) {
    blocking = openReview.blocking
    reviewedTree = openReview.tree
    log(`Review continues from the previous run: ${blocking.length} blocking finding(s) to confirm, no new full review (TKT-12)`)
    note(`Review continued: ${blocking.length} blocking finding(s) of the previous run to confirm`, 'reviewer', '🔁')
  }
  for (let round = 0; round <= MAX_FIX_ROUNDS; round++) {
    const confirm = round > 0 || Boolean(openReview)
    const fixes = reviewedTree
      ? `python3 .claude/scripts/tickets/ticket_tree.py diff --ticket ${ID} --from ${reviewedTree} (if that tree is gone, read the findings against python3 .claude/scripts/tickets/ticket_tree.py diff --ticket ${ID})`
      : `python3 .claude/scripts/tickets/ticket_tree.py diff --ticket ${ID}`
    const prompt = inHome(!confirm
      ? `Review ticket ${ID} (mode: full review): its uncommitted work, python3 .claude/scripts/tickets/ticket_tree.py diff --ticket ${ID}, against docs/tickets/${ID}/TICKET.md. ` +
        `Assumptions reported by the agents: ${JSON.stringify(assumptions)}. ` +
        `Decisions reported by the agents: ${JSON.stringify(decisions)}. ` +
        `In file of each finding name every file the fix must change, tests included, separated by spaces (L-34). ` +
        `Return in note the short review note, following .claude/skills/ticket/templates/REVIEW.md.`
      : `Review ticket ${ID} (mode: confirm fixes, round ${round + 1}${openReview ? ', continuing the review of the previous run' : ''}). Previous blocking findings: ${JSON.stringify(blocking)}. ` +
        `The fixes are in ${fixes}. Report, as blocking, only (a) a previous blocking finding that is not resolved, ` +
        `and (b) a blocking defect introduced by that diff. Anything else is a follow-up. List in resolved the previous findings now fixed. ` +
        `In file of each finding name every file the fix must change, tests included, separated by spaces (L-34). ` +
        `Return in note the short review note, following .claude/skills/ticket/templates/REVIEW.md.`)
    lastReviewedTree = currentTree
    review = await agent(prompt, { agentType: 'reviewer', schema: REVIEW, phase: 'Review', label: `reviewer round ${round + 1}` })
    if (!review) break
    blocking = keep(review.findings)
    note(`Review ${round + 1} (${confirm ? 'confirm fixes' : 'full'})`, 'reviewer',
      `${blocking.length ? '⚠️' : '✅'} ${blocking.length} blocking, ${review.findings.length - blocking.length} follow-ups`)
    if (!blocking.length || round === MAX_FIX_ROUNDS) break
    reviewedTree = currentTree
    await fixRound(blocking.map(f => ({ file: f.file, check: f.rule, detail: f.change })), 'Review')
    if (planChanges.length) break
    await checkFixedReadmes(reviewedTree, round)
    if (planChanges.length) break
    verdict = await verify(`verifier after review ${round + 1}`, 'Review', 'selected')
    if (!verdict || !verdict.passed) break
  }
}
if (followUps.length) log(`${followUps.length} follow-up(s) recorded, not blocking (TKT-12)`)
// TKT-6 (L-214): before PUSH_AWAITING is written, the last full run and the selected rounds after it stand for the
// ticket only when no selected round touched a module imported by more than one package; otherwise one more full run.
if (!pushOnly && verdict && verdict.passed && review && blocking.length === 0 && !planChanges.length && (wideSinceFull || !fullRuns)) {
  log('Verify: a selected round touched a module imported by more than one package: one more full run before the code review (TKT-6)')
  verdict = await verify('verifier full before code review', 'Review', 'full')
  note('Verify before code review (full)', 'verifier', verdict && verdict.passed ? '✅ passed' : `❌ ${verdict ? verdict.failures.length : '?'} failures`)
  environmentFailure = Boolean(verdict && !verdict.passed && verdict.failures.some(f => f.environment))
}

// Finish -------------------------------------------------------------------------------------------------------
// TKT-5: nothing is committed before this point. The documents are written first, so that the ticket's single commit
// holds them with the work. TKT-18: the run that completes the work stops here for the person to review the code; only
// a run after they approved the push (pushOnly) makes the commit and the push, the last writes of the ticket.
phase('Finish')
const done = Boolean(verdict && verdict.passed && (pushOnly || (review && blocking.length === 0)))
const followUpRows = followUps.map(f => ({ file: f.file, change: f.change }))
// TKT-19: what the checks still say when the run stops, and the failures among them that name no file, so that no task
// could take them: the result names both, never only a log line.
const openFailures = verdict && !verdict.passed ? verdict.failures.filter(f => !f.environment) : []
const untaken = unownedOf(openFailures).filter(f => !filesNamedBy(f).length)
// LV-P0-09: the closing rows are noted like every other, and progress.py event writes them all in one runner step,
// with the timings when the run stops here. It runs before the scribe, which adds the follow-ups to the same file.
if (done && !pushOnly) note(`Waiting for the person's code review: nothing is committed or pushed until PLAN.md says ${PUSH_APPROVED} (TKT-18)`, 'workflow', '👀')
if (!done) {
  const reason = planChanges.length ? 'a fixer blocked, or a hand-off refused as a whole, by a file no task of the approved plan owns, or by a file whose adoption left PLAN.md failing check_plan.py, plan change needed (TKT-19)'
    : environmentFailure ? 'environment problem (missing tool or module, Playwright timeouts on an overloaded machine, or checks.py past its Bash timeout), the person fixes the environment and re-runs'
    : !verdict ? 'the verifier did not report'
    : !verdict.passed ? 'checks failing'
    : 'blocking review findings left after the fix rounds; the person decides'
  const open = verdict && !verdict.passed
    ? verdict.failures.map(shortOf)
    : blocking.map(f => `${f.file}: ${f.change}`)
  note(`Stopped: ${reason}${open.length ? `. Open: ${open.map(o => o.slice(0, 300)).join('; ')}` : ''}`, 'workflow', '❌')
  if (untaken.length) note(`${untaken.length} failure(s) name no file, so no task could take them: ${untaken.map(shortOf).join('; ')}`, 'workflow', '⛔')
  note(`Work left uncommitted in ${HOME} on ${BRANCH}; /ticket-run ${ID} continues it`, 'workflow', '⚠️')
}
await recordEvents(progress, done ? [] : [{ name: 'timings', command: TIMINGS }], { phase: 'Finish', label: `events ${ID}` })
// The scribe keeps what needs writing rather than appending: TICKET.md's status, PLAN.md's Push line, REVIEW.md, the
// review state and the follow-ups. A run with none of them (a push run, a stop in Verify) calls no scribe.
const scribeTasks = [
  done && !pushOnly
    ? `Set TICKET.md status to "✅ Done". In docs/tickets/${ID}/PLAN.md, put the line "${PUSH_AWAITING}" on its own paragraph right after ` +
      `the "**Plan:**" status line, replacing any line that starts with "**Push:**" (TKT-18).`
    : '',
  review ? `Write docs/tickets/${ID}/REVIEW.md exactly from the note of the last review: ${JSON.stringify(review.note)}.` : '',
  // TKT-12, LV-P0-07: the blocking findings left open and the tree the last review saw, read back at the next gate.
  review ? `Write ${REVIEW_STATE} with exactly this JSON and nothing else, replacing the file if it exists: ${JSON.stringify({ tree: lastReviewedTree, blocking })}.` : '',
  followUps.length ? `Add a section "## 🔜 Follow-ups" to PROGRESS.md listing these non-blocking findings, one row each (file, what to change): ${JSON.stringify(followUpRows)}.` : '',
].filter(Boolean)
const scribeWork = scribeTasks.length
  ? agent(inHome(`Ticket ${ID}: ${scribeTasks.join(' ')} The Events table is already written: add no row to it.`),
    { agentType: 'scribe', phase: 'Finish', label: `scribe ${ID}` })
  : Promise.resolve(null)
let finished = null
let awaitingReview = false
if (done) {
  if (pushOnly) {
    await scribeWork
  } else {
    // TKT-14: EXPLAIN.md and IMPLEMENTATION.md are written beside the scribe's documents (different files).
    await Promise.all([
      scribeWork,
      agent(inHome(
        `Ticket ${ID} is done; its work is uncommitted in ${homeText()} (python3 .claude/scripts/tickets/ticket_tree.py diff --ticket ${ID} shows only its own files). Write docs/tickets/${ID}/EXPLAIN.md and ` +
        `docs/tickets/${ID}/IMPLEMENTATION.md following your instructions and the templates of .claude/skills/ticket/templates/. ` +
        `Decisions reported by the agents: ${JSON.stringify(decisions)}. ` +
        `Assumptions accepted by the reviewer: ${JSON.stringify(review.assumptions_accepted)}. ` +
        `Review note: ${JSON.stringify(review.note)}. ` +
        `Follow-ups (for EXPLAIN.md): ${JSON.stringify(followUpRows)}.`),
        { agentType: 'explainer', phase: 'Finish', label: `explainer ${ID}` },
      ),
    ])
  }
  // TKT-14: every file and line of EXPLAIN.md and IMPLEMENTATION.md is a working clickable link. ticket_tree.py docs
  // checks it deterministically; the explainer fixes what it reports once, and finish refuses to commit otherwise. After
  // the person's review it runs again, because a change they made can leave the table of changes out of date.
  for (let round = 0; round <= 1; round++) {
    const docsCheck = await runExactly(HOME, `python3 .claude/scripts/tickets/ticket_tree.py docs --ticket ${ID}`,
      { exit: 0, quiet: true }, { phase: 'Finish', label: `docs check ${ID} ${round + 1}` },
    )
    log(`Documents check ${round + 1}: ${docsCheck && docsCheck.passed ? 'passed' : `${docsCheck ? docsCheck.problems.length : '?'} problem(s)`}`)
    if (!docsCheck || docsCheck.passed || round === 1) break
    await agent(inHome(
      `Ticket ${ID}: fix only these problems of docs/tickets/${ID}/EXPLAIN.md and IMPLEMENTATION.md, so that every file and line ` +
      `they mention is a clickable link that opens it (TKT-14); when the table of changes is out of date, rewrite it with ` +
      `python3 .claude/scripts/tickets/ticket_tree.py changes --ticket ${ID} --write. Then run python3 .claude/scripts/tickets/ticket_tree.py docs --ticket ${ID} until it prints nothing: ` +
      `${JSON.stringify(docsCheck.problems)}`),
      { agentType: 'explainer', phase: 'Finish', label: `explainer ${ID} (fix links)` },
    )
  }
  // L-139: finish rebuilds the branch on origin/develop first when develop moved. On 2026-12-21 T8.03's finish refused on
  // two READMEs of qa/ that develop and the running tickets both changed, and its run ended without its pull request.
  // finish --mark-readmes now exits 3 with each written as at the gate (L-126): the integrator keeps both sides of each,
  // then runs finish again with them --resolved. Any other conflict still stops the run, as before.
  if (pushOnly) {
    finished = await agent(inHome(
      `Ticket ${ID} is done and the person reviewed its code and approved the push (TKT-18). First run ${TIMINGS}, ` +
      `then python3 .claude/scripts/tickets/ticket_tree.py finish --ticket ${ID} --mark-readmes: the ticket's single commit on ${BRANCH}, holding only its own files ` +
      `(the other running tickets stay uncommitted), pushed, with the pull request of ${BRANCH} to develop opened or updated (Closes its issue, ` +
      `label automerge); GitHub merges it once CI passes (TKT-15). ` +
      `If finish exits 3, develop moved and the only files that conflict with it are the READMEs it lists under readmes, nothing committed (L-139): ` +
      `ticket_tree.py wrote into each its three-way merge, every conflict between the lines ${README_MARKERS}. ${README_MERGE}, ` +
      `and run no git command. Then run finish --ticket ${ID} --mark-readmes again with --resolved <file> for each of those READMEs, ` +
      `and list them in conflicts_resolved. A README that needs a choice between the two sides, or any other refusal of finish, goes in blocked. ` +
      `Never push or merge yourself. Put anything that stops it in blocked, the commit in tree, and the pull request's URL in pull_request.`),
      { agentType: 'integrator', schema: MERGE, phase: 'Finish', label: `integrator finish ${ID}` },
    )
  } else {
    awaitingReview = true
    // LV-P0-04: the timings are one fixed command, for the runner rather than a scribe. Commit nothing (TKT-18).
    const timings = await runExactly(HOME, TIMINGS, { exit: 0, quiet: false }, { phase: 'Finish', label: `timings ${ID}` })
    if (!timings || !timings.passed) log(`progress.py timings did not write PROGRESS.md (exit ${timings ? timings.exit_code : '?'}): ${timings ? timings.problems.join(' | ') : 'no report'}`)
  }
} else {
  await scribeWork
}
const merged = Boolean(finished && !finished.blocked.length)
// TKT-19: a fix round whose hand-off was refused by a file no task owns stops the run for a plan change (L-44).
const planChange = planChanges.length ? planChangeOf(verdict && verdict.passed ? 'Review' : 'Verify', planChanges, []) : null
const pullRequest = finished && finished.pull_request ? finished.pull_request : ''
const openText = openFailures.length ? `The checks still fail: ${openFailures.map(shortOf).join('; ')}. ` : ''
const stoppedText = planChange ? planChange.stopped
  : untaken.length ? `Verify: no task can take ${untaken.length} failure(s) that name no file, the person decides: ${untaken.map(shortOf).join('; ')}` : ''

return {
  ticket: ID,
  done,
  published: merged,
  home: HOME,
  pullRequest,
  tasks: tasks.length,
  waves: waveCount,
  checks: verdict ? (verdict.passed ? 'passed' : `${verdict.failures.length} failing`) : 'not run',
  review: review ? (blocking.length ? `${blocking.length} blocking left` : 'approved') : 'not run',
  followUps: followUps.length,
  reviewNote: review ? `docs/tickets/${ID}/REVIEW.md` : 'not written',
  documents: done ? [`docs/tickets/${ID}/EXPLAIN.md`, `docs/tickets/${ID}/IMPLEMENTATION.md`] : [],
  assumptions,
  decisions: decisions.length,
  awaitingReview,
  ...(planChange ? { blockedBy: planChange.blockedBy } : {}),
  ...(stoppedText ? { stopped: stoppedText } : {}),
  ...(planProblems.length ? { planProblems } : {}),
  next: planChange ? planChange.next
    : awaitingReview
    ? `Review the code before anything is committed or pushed (TKT-18): it is uncommitted in ${HOME} on ${BRANCH} ` +
      `(python3 .claude/scripts/tickets/ticket_tree.py diff --ticket ${ID} shows only this ticket's files; VS Code's Source Control shows every running ticket), explained file by file in ` +
      `${HOME}/docs/tickets/${ID}/EXPLAIN.md. When it suits you, change "${PUSH_AWAITING}" to "${PUSH_APPROVED}" in ` +
      `${HOME}/docs/tickets/${ID}/PLAN.md and run /ticket-run ${ID}: it checks the code again, then commits and pushes it with its pull request.`
    : merged ? (pullRequest
      ? `Pull request ${pullRequest}: GitHub merges it into develop once CI passes, the issue closes and the card moves to 🏁 Done. Once every running ticket is merged, python3 .claude/scripts/tickets/tickets.py prune puts the main checkout back on develop.`
      : `One commit on ${BRANCH}, merged into develop locally (no remote).`)
    : done ? `The documents are written but the commit or the merge stopped: ${finished ? finished.blocked.join('; ') : 'the integrator did not report'}`
    : environmentFailure ? `Fix the environment (see the failing checks in ${HOME}/docs/tickets/${ID}/PROGRESS.md), then run /ticket-run ${ID} again. ${openText}The work stays uncommitted in ${HOME}.`
    : `${openText}See ${HOME}/docs/tickets/${ID}/PROGRESS.md. The work stays uncommitted in ${HOME} on ${BRANCH}.`,
}
