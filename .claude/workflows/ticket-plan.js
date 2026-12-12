export const meta = {
  name: 'ticket-plan',
  description: 'Open a roadmap ticket and plan it as a parallel task graph, then stop for the person to approve the plan',
  whenToUse: 'Start a ticket of the Harness-Scaffold roadmap, for example /ticket-plan T1.07 (TKT rules in .claude/rules/tickets.md)',
  phases: [
    { title: 'Ticket', detail: 'ticket-writer writes TICKET.md and PROGRESS.md' },
    { title: 'Check', detail: 'check_ticket.py checks the IDs, links and sections of TICKET.md' },
    { title: 'Plan', detail: 'planner designs the task graph; waves and file ownership computed in code' },
    { title: 'Write', detail: 'scribe writes PLAN.md, awaiting approval' },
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
function stepLine(step) {
  const run = `echo "${STEP_MARK}${step.name}"; ( ${step.command} ) 2>&1; HS_E_${step.name}=$?; echo "${EXIT_MARK}${step.name}:$HS_E_${step.name}"`
  if (!step.when || !step.when.length) return run
  return `if ${step.when.map(n => `[ "$HS_E_${n}" = 0 ]`).join(' && ')}; then ${run}; fi`
}
function batchLine(dir, steps) {
  const body = steps.map(stepLine).join('; ')
  return dir ? `cd ${JSON.stringify(dir)} && { ${body}; }` : body
}
// Each step's output and exit code, read from the marks only; a step whose marks are missing has exit_code null and
// never passes. A single command whose closing mark is missing falls back on the runner's exit_code, as before.
function parseSteps(lines, names, reported) {
  const out = {}
  let current = null
  for (const raw of lines) {
    const l = String(raw)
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
// TKT-7: a runner that reports nothing (no result, an empty output, or lines without the marks of the steps the shell
// ran) did not report: that is never a verdict. A T1.39 gate got {"exit_code": 0, "output": []} and stopped on "Plan
// not approved" although the plan was approved. Its step runs once more, the same command line for the same runner
// (every harness command can run again, TKT-23), and null after a second silence, which each caller reports as such.
async function runSteps(dir, steps, opts) {
  const prompt =
    `Run exactly this one command line, in one Bash call, and nothing else: ${batchLine(dir, steps)}\n` +
    `Report every line it printed, in order, the ${STEP_MARK} and ${EXIT_MARK} lines included, and in exit_code the number after the last ${EXIT_MARK}.`
  for (let attempt = 1; attempt <= 2; attempt++) {
    const ran = await agent(prompt, { agentType: 'runner', schema: RUN, ...opts })
    const lines = ran && Array.isArray(ran.output) ? ran.output : []
    const parsed = parseSteps(lines, steps.map(s => s.name), ran ? ran.exit_code : null)
    const missing = unreportedOf(parsed, steps)
    if (ran && !missing.length) return parsed
    log(`The runner of ${(opts && opts.label) || 'a step'} did not report ${missing.join(', ') || 'its result'} (attempt ${attempt} of 2)`)
  }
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
const TASK_ID_PATTERN = '^K\\d{2}$'

const PLAN_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    tasks: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', pattern: TASK_ID_PATTERN },
          title: { type: 'string' },
          agent: { type: 'string', enum: WORKERS },
          depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },
          files: { type: 'array', items: { type: 'string' } },
          brief: { type: 'string' },
          done_when: { type: 'string' },
          interface: { type: 'string' },
        },
        required: ['id', 'title', 'agent', 'depends_on', 'files', 'brief', 'done_when', 'interface'],
      },
    },
    assumptions: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'tasks', 'assumptions'],
}

// Waves: a task runs after all its dependencies; two tasks of one wave never share a file (TKT-4).
function computeWaves(tasks) {
  const byId = Object.fromEntries(tasks.map(t => [t.id, t]))
  for (const t of tasks) {
    const known = t.depends_on.filter(d => byId[d] && d !== t.id)
    if (known.length !== t.depends_on.length) log(`${t.id}: unknown dependencies dropped`)
    t.depends_on = known
  }
  const wave = {}
  const visiting = new Set()
  function level(t) {
    if (wave[t.id] !== undefined) return wave[t.id]
    if (visiting.has(t.id)) throw new Error(`Dependency cycle through ${t.id}`)
    visiting.add(t.id)
    wave[t.id] = 1 + Math.max(0, ...t.depends_on.map(d => level(byId[d])))
    visiting.delete(t.id)
    return wave[t.id]
  }
  tasks.forEach(level)
  let changed = true
  while (changed) {
    changed = false
    const owners = {}
    for (const t of [...tasks].sort((a, b) => wave[a.id] - wave[b.id] || a.id.localeCompare(b.id))) {
      for (const d of t.depends_on) {
        if (wave[t.id] <= wave[d]) { wave[t.id] = wave[d] + 1; changed = true }
      }
      const clash = t.files.find(f => owners[`${wave[t.id]}|${f}`] && owners[`${wave[t.id]}|${f}`] !== t.id)
      if (clash) {
        log(`${t.id} shares ${clash} with ${owners[`${wave[t.id]}|${clash}`]}: moved to wave ${wave[t.id] + 1}`)
        wave[t.id] += 1
        changed = true
        break
      }
      t.files.forEach(f => { owners[`${wave[t.id]}|${f}`] = t.id })
    }
  }
  return tasks.map(t => ({ ...t, wave: wave[t.id] })).sort((a, b) => a.wave - b.wave || a.id.localeCompare(b.id))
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
  `In interface, pin for each test-writer task and for the implementer task its tests are for the same interface: module paths, classes, ` +
  `method signatures and exceptions, so that the tests and the code meet (LV-P0-03); leave it empty for a task that creates no module. ` +
  `A worker reads only its own brief, so write every interface in full: never "same text as K03" or another pointer to a task's interface.`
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
// LV-P0-03: the pinned interface goes into the brief too, which the worker reads (plan.py task) and the person sees.
function shapeOf(planned) {
  for (const t of planned.tasks) {
    t.interface = String(t.interface || '').trim()
    if (t.interface && !t.brief.includes(t.interface)) t.brief = `${t.brief}\n\nInterface (the tests and the code meet on it): ${t.interface}`
  }
  const graph = computeWaves(planned.tasks)
  const waves = Math.max(...graph.map(t => t.wave))
  const widest = Math.max(...Array.from({ length: waves }, (_, i) => graph.filter(t => t.wave === i + 1).length))
  log(`${graph.length} tasks in ${waves} waves, widest wave ${widest} (at most 8 agents run at once)`)
  return { graph, waves, widest }
}
let shape = shapeOf(plan)

phase('Write')
async function writePlan(label) {
  return agent(
    `Write docs/tickets/${ID}/PLAN.md for ticket ${ID} (${ticket.title}) with the status line "**Plan:** 🟡 Awaiting approval", ` +
    `this summary: ${JSON.stringify(plan.summary)}, the assumptions ${JSON.stringify([...ticket.assumptions, ...plan.assumptions])}, ` +
    `then a "## Task graph" heading and this task graph in a json block, exactly: ${JSON.stringify(shape.graph)}. ` +
    `Then run python3 .claude/scripts/tickets/plan.py render --ticket ${ID}, which pretty-prints the json block and writes from it the waves table, ` +
    `the dependency graph and one section per task for the person; it must print nothing. Write nothing else: the Events table, the ` +
    `references, the timings and the board are written by commands after you. ` +
    `Return in problems every line plan.py render printed (none when all is well).`,
    { agentType: 'scribe', schema: WRITE_SCHEMA, label },
  )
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
  ], { label })
}
// TKT-11: a checkout whose progress.py has no event command yet exits non-zero, and the scribe writes the row instead.
async function writeRow(ran, row, label) {
  if (ran && ran.exit_code === 0) return
  log(`progress.py event did not write "${row}" (exit ${ran ? ran.exit_code : '?'}): the scribe writes it (TKT-11)`)
  await agent(`Append to the Events table of docs/tickets/${ID}/PROGRESS.md this row (Event | By | Result): ${row} Change nothing else.`,
    { agentType: 'scribe', schema: WRITE_SCHEMA, label })
}
async function writeAndCheck(row, label) {
  const scribed = await writePlan(`scribe ${label}`)
  const checks = await checkWritten(row, `check PLAN.md ${label}`)
  await writeRow(checks && checks.event, row, `scribe events ${label}`)
  const verdict = checks ? verdictOf(checks.plan, { exit: 0, quiet: true }) : null
  return { scribed, checks, verdict }
}
const rowOf = (verb, s) => `| Plan ${verb}: ${s.graph.length} tasks, ${s.waves} waves | ticket-plan | ⏳ Awaiting approval |`
let round = await writeAndCheck(rowOf('written', shape), ID)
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
    shape = shapeOf(plan)
    round = await writeAndCheck(rowOf('fixed', shape), `fix ${ID}`)
  } else {
    log(`the planner fix of ${ID} returned no task: the first plan stays`)
  }
}
const { graph, waves, widest } = shape
const written = round.scribed
const writtenChecks = round.checks
// A card that cannot move (gh missing or offline) and timings that cannot be measured never stop the plan (TKT-24). A
// card held back by a failed check_plan.py was rightly not moved.
for (const n of ['timings', 'board']) {
  if (writtenChecks && writtenChecks[n].exit_code !== null && writtenChecks[n].exit_code !== 0) log(`${n} step exited ${writtenChecks[n].exit_code}: ${writtenChecks[n].output.join(' | ')}`)
}
const problems = [
  ...((written && written.problems) || ['the scribe returned no result']),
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
  tasks: graph.length,
  waves,
  widestWave: widest,
  specs: ticket.specs,
  planCheck,
  plannerFacts: factsReady ? FACTS : 'not written',
  checks: problems.length ? problems : 'passed',
  assumptions: [...ticket.assumptions, ...plan.assumptions],
  next: `Review docs/tickets/${ID}/PLAN.md, change its status to "**Plan:** 🟢 Approved", then run /ticket-run ${ID}: it runs in the main checkout on feature/tickets, beside the other running tickets (TKT-16)`,
}
if (planCheck !== 'passed') {
  result.stopped = 'PLAN.md fails check_plan.py'
  result.next = `PLAN.md fails check_plan.py after one fix by the planner, and its card stays where it was: fix the problems in planCheck, or run /ticket-plan ${ID} again; tickets.py approve leaves it out until the check passes`
}
return result
