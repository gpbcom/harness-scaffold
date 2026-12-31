export const meta = {
  name: 'ticket-plan',
  description: 'Open a roadmap ticket and plan it as a parallel task graph, then stop for the person to approve the plan',
  whenToUse: 'Start a ticket of the Harness-Scaffold roadmap, for example /ticket-plan T1.07 (TKT rules in .claude/rules/tickets.md)',
  phases: [
    { title: 'Ticket', detail: 'ticket-writer writes TICKET.md and PROGRESS.md' },
    { title: 'Check', detail: 'check_ticket.py checks the IDs, links and sections of TICKET.md' },
    { title: 'Plan', detail: 'planner designs the task graph; waves and file ownership computed by plan.py write' },
    { title: 'Write', detail: 'plan.py write writes PLAN.md from the planner\'s answer, awaiting approval' },
  ],
}

const ID = String(typeof args === 'string' ? args : (args && args.ticket) || '').trim()
if (!/^T\d{1,2}\.\d{2}$/.test(ID)) throw new Error('Usage: /ticket-plan T1.07 (a ticket ID of the roadmap)')

const WORKERS = ['test-writer', 'implementer', 'frontend-implementer', 'doc-writer']

const TICKET_SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    title: { type: 'string' },
    criteria: { type: 'integer' },
    specs: { type: 'array', items: { type: 'string' } },
    assumptions: { type: 'array', items: { type: 'string' } },
  },
  required: ['id', 'title', 'criteria', 'specs', 'assumptions'],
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

const WRITE_SCHEMA = {
  type: 'object',
  properties: {
    written: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['written', 'problems'],
}

// check_plan.py refuses any other task id (TKT-3): the schema makes the planner return K01, K02... and never T01.
const TASK_ID_PATTERN = '^K\\d{2,}$'
// The engine refuses an empty field (plan.py write): a string holds a character other than a space.
const NOT_BLANK = '\\S'

const PLAN_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string', minLength: 1, pattern: NOT_BLANK },
    tasks: {
      type: 'array',
      minItems: 1,
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', pattern: TASK_ID_PATTERN },
          title: { type: 'string', minLength: 1, pattern: NOT_BLANK },
          agent: { type: 'string', enum: WORKERS },
          depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },
          files: { type: 'array', minItems: 1, items: { type: 'string', minLength: 1, pattern: NOT_BLANK } },
          brief: { type: 'string', minLength: 1, pattern: NOT_BLANK },
          done_when: { type: 'string', minLength: 1, pattern: NOT_BLANK },
          interface: { type: 'string' },
          changes: { type: 'array', items: { type: 'string', minLength: 1, pattern: NOT_BLANK } },
        },
        required: ['id', 'title', 'agent', 'depends_on', 'files', 'brief', 'done_when', 'interface', 'changes'],
      },
    },
    assumptions: { type: 'array', items: { type: 'string', minLength: 1, pattern: NOT_BLANK } },
  },
  required: ['summary', 'tasks', 'assumptions'],
}

phase('Ticket')
// TKT-23: a ticket already done (merged, or its issue closed on GitHub) or finished (its pull request open) is never
// planned again: tickets.py holds the one definition of done.
const notDone = await runExactly('', `python3 .claude/scripts/tickets/tickets.py done --ticket ${ID}`, { exit: 1, quiet: true },
  { label: `done check ${ID}` },
)
if (!notDone || !notDone.passed) {
  return { ticket: ID, stopped: (notDone && notDone.problems.join(' ')) || 'tickets.py done did not report', next: 'Nothing to plan.' }
}
// TKT-36, BR-F5-11: no agent and no worktree starts before the ticket is assigned to the person's verified account.
const claimed = await runExactly('', `python3 .claude/scripts/tickets/tickets.py claim --ticket ${ID}`, { exit: 0, quiet: false },
  { label: `claim ${ID}` },
)
if (!claimed || !claimed.passed) {
  return { ticket: ID, stopped: 'No verified assignee: nothing was started (TKT-36)',
    problems: claimed && claimed.problems.length ? claimed.problems : ['tickets.py claim did not report'],
    next: `Show the person these lines. When they confirm, call the tickets-claim skill with --ticket ${ID} --yes, then run /ticket-plan ${ID} again.` }
}
const ticket = await agent(
  `Open ticket ${ID} of the Harness-Scaffold roadmap: write docs/tickets/${ID}/TICKET.md and PROGRESS.md, keeping them if they already exist and are complete. ` +
  `TICKET.md must link at least one specification page of docs/specs/ (a use case UC-F6-01, screen S-F6-01, business rule BR-F6-01, ` +
  `entity E-F6-01, flow FL-F6-01, technical requirement REQ-T01-01 or decision D438, its ID in the link text) or a design page of docs/technical/ (TKT-2); ` +
  `return those links in specs.`,
  { agentType: 'ticket-writer', schema: TICKET_SCHEMA, label: `ticket-writer ${ID}` },
)
if (!ticket) throw new Error(`ticket-writer failed for ${ID}`)
if (!ticket.specs.length) {
  return {
    ticket: ID,
    stopped: 'TICKET.md links no specification page of docs/specs/ and no design page of docs/technical/ (TKT-2). Write or point to the specification the ticket builds on, then run /ticket-plan again.',
    assumptions: ticket.assumptions,
  }
}
log(`TICKET.md refers to ${ticket.specs.length} specification page(s)`)

phase('Check')
// LV-P0-04, LV-P0-06: one runner step checks TICKET.md and gathers the planner's facts (the open tickets' files, the
// shared files, the folders near the folder limit, the interfaces of the prerequisites) into FACTS, deterministically.
const FACTS = `docs/tickets/${ID}/tests-evidences/planner-facts.md`
let facts = null
async function checkTicket() {
  const ran = await runSteps('', [
    { name: 'ticket', command: `python3 .claude/skills/ticket/scripts/check_ticket.py ${ID}` },
    { name: 'facts', command: `python3 .claude/scripts/tickets/planning/planner_facts.py --ticket ${ID}` },
  ], { label: `check TICKET.md ${ID}` })
  if (!ran) return null
  facts = verdictOf(ran.facts, { exit: 0, quiet: false })
  return verdictOf(ran.ticket, { exit: 0, quiet: true })
}
let ticketCheck = await checkTicket()
if (!ticketCheck || !ticketCheck.passed) {
  const first = (ticketCheck && ticketCheck.problems) || ['the verifier returned no result']
  log(`TICKET.md fails check_ticket.py: ${first.join(' | ')}`)
  await agent(
    `Fix only docs/tickets/${ID}/TICKET.md so that python3 .claude/skills/ticket/scripts/check_ticket.py ${ID} passes. ` +
    `Its problems: ${JSON.stringify(first)}. Change nothing else.`,
    { agentType: 'ticket-writer', schema: TICKET_SCHEMA, label: `ticket-writer fix ${ID}` },
  )
  ticketCheck = await checkTicket()
  if (!ticketCheck || !ticketCheck.passed) {
    return {
      ticket: ID,
      stopped: 'TICKET.md fails check_ticket.py',
      problems: (ticketCheck && ticketCheck.problems) || ['the verifier returned no result'],
    }
  }
}

phase('Plan')
const factsReady = Boolean(facts && facts.passed)
if (!factsReady) log(`planner_facts.py did not write the facts (exit ${facts ? facts.exit_code : '?'}): the planner finds them itself`)
const PLAN_RULES =
  `Number the tasks K01, K02, K03... in plan order, and use those ids in depends_on (TKT-3). ` +
  `Every brief links the specification pages of TICKET.md that its task applies (TKT-2). ` +
  `Write every files entry as a normalised path from the repository root: no . or .. segment, no //, no leading / or ./, no backslash (L-149). ` +
  `Name every folder of a files entry below src/hscaffold/ and tests/ with one singular word, and nest folders for several words: git/host, never git_hosts or windows (folder-names, L-150). ` +
  `In interface, pin for each test-writer task and for the implementer task its tests are for the same interface: module paths, classes, ` +
  `method signatures and exceptions, so that the tests and the code meet (LV-P0-03); leave it empty for a task that creates no module. ` +
  `A worker reads only its own brief, so write every interface in full: never "same text as K03" or another pointer to a task's interface. ` +
  `In changes, list each public name of a file the task owns that its callers must follow (renamed, moved, removed, another signature or made a coroutine), as package.module.Name or package.module.Class.method, ` +
  `and give every file that imports it an owner task (TKT-4); leave it empty otherwise.`
let plan = await agent(
  `Plan ticket ${ID} from docs/tickets/${ID}/TICKET.md as a task graph for parallel worker agents. ` +
  (factsReady
    ? `Read ${FACTS} first: the open tickets' files, the shared files, the folders near the folder limit and the interfaces of the prerequisites, ` +
      `gathered by a script just now. Use them as they are and do not search for them again (LV-P0-06). `
    : '') +
  PLAN_RULES,
  { agentType: 'planner', schema: PLAN_SCHEMA, label: `planner ${ID}` },
)
if (!plan || !plan.tasks.length) throw new Error(`planner returned no task for ${ID}`)

phase('Write')
// UC-F5-02, D47: the engine writes PLAN.md from the planner's answer, never an agent: plan.py write checks the answer,
// computes the waves (a task runs after its dependencies, two tasks of a wave never share a file, TKT-4), folds each
// interface into its brief and writes the page. Its last output line is {"tasks", "waves", "widest"}; an answer it
// refuses (exit 1) prints each problem and writes nothing.
async function writePlan(label) {
  const ran = await runExactly('', `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}`,
    { exit: 0, quiet: false }, { label })
  if (!ran) return { ok: false, problems: ['the runner returned no result'] }
  const lines = ran.problems.map(l => String(l).trim()).filter(Boolean)
  if (ran.passed) {
    try {
      const last = JSON.parse(lines[lines.length - 1])
      if (Number.isInteger(last.tasks) && Number.isInteger(last.waves) && Number.isInteger(last.widest)) {
        log(`${last.tasks} tasks in ${last.waves} waves, widest wave ${last.widest} (at most 8 agents run at once)`)
        return { ok: true, tasks: last.tasks, waves: last.waves, widest: last.widest }
      }
    } catch (error) {
      log(`plan.py write printed no JSON last line: ${lines.join(' | ')}`)
    }
    return { ok: false, problems: ['plan.py write printed no {"tasks", "waves", "widest"} last line'] }
  }
  return { ok: false, problems: lines.length ? lines : [`plan.py write exited ${ran.exit_code}`] }
}
let shape = await writePlan(`plan.py write ${ID}`)
if (!shape.ok) {
  log(`plan.py write refuses the planner's answer: ${shape.problems.join(' | ')}: the planner answers again`)
  const again = await agent(
    `Your answer for ticket ${ID} is refused by python3 .claude/scripts/tickets/plan.py write --ticket ${ID}. Its problems: ${JSON.stringify(shape.problems)}. ` +
    `Return the whole answer again, with the same summary, assumptions and task graph, changed only where these problems say. ` +
    `Your summary was: ${JSON.stringify(plan.summary)}. Your assumptions were: ${JSON.stringify(plan.assumptions)}. ` +
    `Your graph was: ${JSON.stringify(plan.tasks)}. ` + PLAN_RULES,
    { agentType: 'planner', schema: PLAN_SCHEMA, label: `planner answer ${ID}` },
  )
  if (again && again.tasks && again.tasks.length) {
    plan = again
    shape = await writePlan(`plan.py write again ${ID}`)
  }
  if (!shape.ok) {
    return { ticket: ID, stopped: 'The planner answer is refused by plan.py write: no PLAN.md written', problems: shape.problems }
  }
}

// LV-P0-04, LV-P0-09: what follows the plan is fixed commands, in one runner step, each verdict its own exit code: the
// event row (progress.py event, TKT-10), the references of TICKET.md copied into PLAN.md and PROGRESS.md (TKT-2), the
// timings, the three checks of the written plan: check_plan.py (TKT-3, TKT-21, LV-P0-03), ticket_refs.py check (TKT-2)
// and plan.py check (the view is up to date), and the card moved to 📝 Planned (TKT-17).
// L-72: the card moves only when check_plan.py passes (its `when` guard), so a plan the check refuses is never shown as
// planned; and such a plan goes back to the planner once with the check's problems, as TICKET.md goes back to the
// ticket-writer, before the run stops and says so.
async function checkWritten(row, label) {
  return runSteps('', [
    { name: 'event', command: `python3 .claude/scripts/reports/progress.py event --ticket ${ID} --row ${shellQuote(row)}` },
    { name: 'sync', command: `python3 .claude/scripts/tickets/ticket_refs.py sync --ticket ${ID}` },
    { name: 'timings', command: `python3 .claude/scripts/reports/progress.py timings --ticket ${ID} --write` },
    { name: 'plan', command: `python3 .claude/skills/ticket/scripts/check_plan.py ${ID}` },
    { name: 'board', command: `python3 .claude/scripts/github/board.py move --ticket ${ID} --status planned`, when: ['plan'] },
    { name: 'refs', command: `python3 .claude/scripts/tickets/ticket_refs.py check --ticket ${ID}` },
    { name: 'view', command: `python3 .claude/scripts/tickets/plan.py check --ticket ${ID}` },
    { name: 'warnings', command: `python3 .claude/skills/ticket/scripts/check_plan.py ${ID} --warnings`, when: ['plan'] },
  ], { label })
}
// TKT-11: a checkout whose progress.py has no event command yet exits non-zero, and the scribe writes the row instead.
async function writeRow(ran, row, label) {
  if (ran && ran.exit_code === 0) return
  log(`progress.py event did not write "${row}" (exit ${ran ? ran.exit_code : '?'}): the scribe writes it (TKT-11)`)
  await agent(`Append to the Events table of docs/tickets/${ID}/PROGRESS.md this row (Event | By | Result): ${row} Change nothing else.`,
    { agentType: 'scribe', schema: WRITE_SCHEMA, label })
}
async function checkRound(row, label) {
  const checks = await checkWritten(row, `check PLAN.md ${label}`)
  await writeRow(checks && checks.event, row, `scribe events ${label}`)
  const verdict = checks ? verdictOf(checks.plan, { exit: 0, quiet: true }) : null
  return { checks, verdict }
}
const rowOf = (verb, s) => `| Plan ${verb}: ${s.tasks} tasks, ${s.waves} waves | ticket-plan | ⏳ Awaiting approval |`
let round = await checkRound(rowOf('written', shape), ID)
if (!round.verdict || !round.verdict.passed) {
  const first = (round.verdict && round.verdict.problems) || ['the verifier returned no result']
  log(`PLAN.md fails check_plan.py: ${first.join(' | ')}: the planner fixes it (L-72)`)
  const fixed = await agent(
    `Your task graph for ticket ${ID} fails python3 .claude/skills/ticket/scripts/check_plan.py ${ID}. Its problems: ${JSON.stringify(first)}. ` +
    `Return the whole task graph again, with the same summary and assumptions, changed only where these problems say, so that the check passes. ` +
    `Your graph was: ${JSON.stringify(plan.tasks)}. ` + PLAN_RULES,
    { agentType: 'planner', schema: PLAN_SCHEMA, label: `planner fix ${ID}` },
  )
  if (fixed && fixed.tasks && fixed.tasks.length) {
    plan = fixed
    const rewritten = await writePlan(`plan.py write fix ${ID}`)
    if (rewritten.ok) {
      shape = rewritten
      round = await checkRound(rowOf('fixed', shape), `fix ${ID}`)
    } else {
      log(`plan.py write refuses the fixed answer of ${ID}: ${rewritten.problems.join(' | ')}: the first plan stays`)
    }
  } else {
    log(`the planner fix of ${ID} returned no task: the first plan stays`)
  }
}
const { tasks, waves, widest } = shape
const writtenChecks = round.checks
// A card that cannot move (gh missing or offline) and timings that cannot be measured never stop the plan (TKT-24). A
// card held back by a failed check_plan.py was rightly not moved.
for (const n of ['timings', 'board']) {
  if (writtenChecks && writtenChecks[n].exit_code !== null && writtenChecks[n].exit_code !== 0) log(`${n} step exited ${writtenChecks[n].exit_code}: ${writtenChecks[n].output.join(' | ')}`)
}
// TKT-4: an importer outside the ticket's areas refuses nothing: its warnings go to the person with the plan.
const warned = writtenChecks && writtenChecks.warnings
const importerWarnings = warned && warned.exit_code === 0 ? warned.output.map(l => String(l).trim()).filter(Boolean) : []
if (importerWarnings.length) log(`Files outside the ticket's areas import a changed name: ${importerWarnings.join(' | ')}`)
const problems = [
  ...(writtenChecks
    ? ['sync', 'refs', 'view'].flatMap(n => { const v = verdictOf(writtenChecks[n], { exit: 0, quiet: n !== 'sync' }); return v.passed ? [] : (v.problems.length ? v.problems : [`${n} check exited ${v.exit_code}`]) })
    : ['the runner returned no result']),
]
if (problems.length) log(`PLAN.md, PROGRESS.md or TICKET.md fails its checks: ${problems.join(' | ')}`)

let planCheck = 'passed'
if (!round.verdict || !round.verdict.passed) {
  const planProblems = (round.verdict && round.verdict.problems) || ['the verifier returned no result']
  planCheck = planProblems
  log(`PLAN.md still fails check_plan.py: ${planProblems.join(' | ')}`)
  const failedRow = `| Plan check failed: ${planProblems.length} problems | ticket-plan | ⚠️ |`
  const ran = await runExactly('', `python3 .claude/scripts/reports/progress.py event --ticket ${ID} --row ${shellQuote(failedRow)}`,
    { exit: 0, quiet: false }, { label: `event plan check ${ID}` })
  await writeRow(ran, failedRow, `scribe plan check ${ID}`)
}

const result = {
  ticket: ID,
  title: ticket.title,
  tasks,
  waves,
  widestWave: widest,
  specs: ticket.specs,
  planCheck,
  plannerFacts: factsReady ? FACTS : 'not written',
  checks: problems.length ? problems : 'passed',
  importerWarnings,
  assumptions: [...ticket.assumptions, ...plan.assumptions],
  next: `Review docs/tickets/${ID}/PLAN.md, change its status to "**Plan:** 🟢 Approved", then run /ticket-run ${ID}: it runs in the main checkout on feature/tickets, beside the other running tickets (TKT-16)`,
}
if (planCheck !== 'passed') {
  result.stopped = 'PLAN.md fails check_plan.py'
  result.next = `PLAN.md fails check_plan.py after one fix by the planner, and its card stays where it was: fix the problems in planCheck, or run /ticket-plan ${ID} again; tickets.py approve leaves it out until the check passes`
}
return result
