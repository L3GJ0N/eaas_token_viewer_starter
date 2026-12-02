// The comparison page is a view: it shows the view-model the back end returns
// and turns clicks into commands. It decides how things look, not what they
// are: every status, cause, count and score comes from Python. All text
// reaches the page through textContent, never as HTML, so an answer that
// contains markup is shown, never executed.
//
// The page follows the four steps of a comparison: 1. choose the experiment
// on each side; then, for one task, 2. the exact input, 3. the recorded
// output and 4. the executable verdicts. Every field the page does not draw
// appears under "More from the view-model", so a field you add in Python is
// shown without a change to this file.
import '../style.css'
import './humaneval.css'
import { ApiError, check, getViewModel, selectExperiment, selectRun, selectTask } from './api.ts'
import type { ComparisonViewModel, Side, SideView, TaskSide, VerdictCell } from './api.ts'
import type { components } from './schema.d.ts'

type Provenance = components['schemas']['Provenance']
type CheckResult = components['schemas']['CheckResult']
type Score = components['schemas']['Score']

// Find an element of humaneval.html and check its type.
function element<T extends HTMLElement>(id: string, type: new () => T): T {
  const found = document.getElementById(id)
  if (!(found instanceof type)) {
    throw new Error(`humaneval.html has no ${type.name} with the id ${id}`)
  }
  return found
}

const title = element('title', HTMLHeadingElement)
const storeLine = element('store', HTMLParagraphElement)
const notice = element('notice', HTMLParagraphElement)
const status = element('status', HTMLParagraphElement)
const statusText = element('status-text', HTMLSpanElement)
const retryButton = element('retry', HTMLButtonElement)
const sideSections: Record<Side, HTMLElement> = {
  left: element('side-left', HTMLElement),
  right: element('side-right', HTMLElement),
}
const comparisonNote = element('comparison-note', HTMLParagraphElement)
const taskCount = element('task-count', HTMLParagraphElement)
const taskTable = element('tasks', HTMLTableSectionElement)
const taskTitle = element('task-title', HTMLHeadingElement)
const taskHint = element('task-hint', HTMLParagraphElement)
const taskSection = element('task', HTMLElement)
const taskPrompt = element('task-prompt', HTMLPreElement)
const taskSides: Record<Side, HTMLDivElement> = {
  left: element('task-left', HTMLDivElement),
  right: element('task-right', HTMLDivElement),
}
const more = element('more', HTMLElement)
const moreText = element('more-text', HTMLPreElement)

const SIDES: readonly Side[] = ['left', 'right']

// The fields render() draws, as a tree: true for a field drawn whole, an
// object for one drawn in part, [spec] for a list whose items follow spec.
type Spec = { readonly [key: string]: true | Spec | readonly [Spec] }

const SENT: Spec = { name: true, value: true }
const CELL: Spec = { oracle: true, status: true, cause: true }
const CHECK: Spec = {
  checked_at: true,
  declared_revision: true,
  current_commit: true,
  weights_same: true,
  run_state: true,
  command: true,
  note: true,
}
const PROVENANCE: Spec = {
  declared_repo: true,
  declared_revision: true,
  route: true,
  model_id: true,
  routing: true,
  reported: [{ provider: true, model: true, answers: true }],
  mixed: true,
  thinking: true,
  sampling: [SENT],
  not_sent: true,
  runs: true,
  distinct_answer_sets: true,
  generation_identity: true,
  prompt_set: true,
  check: CHECK,
}
const SIDE: Spec = {
  side: true,
  experiment: true,
  run: true,
  runs: [{ key: true, label: true, state: true, answered: true, total: true, source: true }],
  provenance: PROVENANCE,
  scores: [
    {
      oracle: true,
      passed: true,
      denominator: true,
      pass_at_1: true,
      excluded: true,
      verdict_identity: true,
    },
  ],
  truncated: true,
  notices: true,
}
const TASK_SIDE: Spec = {
  input: { messages: [{ role: true, content: true }], sent: [SENT], prompt_tokens: true, note: true },
  output: {
    status: true,
    content: true,
    reasoning: true,
    reasoning_field: true,
    code: true,
    finish_reason: true,
    completion_tokens: true,
    attempts: true,
  },
  verdicts: [
    {
      oracle: true,
      status: true,
      cause: true,
      owner: true,
      seconds: true,
      limit_seconds: true,
      runner: true,
      detail: true,
    },
  ],
}
const DRAWN: Spec = {
  title: true,
  notice: true,
  store: { path: true, read_at: true },
  experiments: [{ key: true, name: true, runs: true, answered: true, total: true }],
  left: SIDE,
  right: SIDE,
  comparable: true,
  comparison_note: true,
  tasks: [{ task_id: true, left: [CELL], right: [CELL], shared: true, same_prompt: true }],
  task: {
    task_id: true,
    prompt: true,
    position: true,
    count: true,
    left: TASK_SIDE,
    right: TASK_SIDE,
  },
}

// What of a value render() does not draw, or undefined when it draws it all.
// A field the spec does not name is kept whole; a list keeps only the items
// with something left, under their index.
function leftover(value: unknown, spec: true | Spec | readonly [Spec]): unknown {
  if (spec === true || value === null || typeof value !== 'object') {
    return undefined
  }
  const rest: Record<string, unknown> = {}
  if (Array.isArray(spec)) {
    if (Array.isArray(value)) {
      value.forEach((item: unknown, index) => {
        const left = leftover(item, spec[0])
        if (left !== undefined) {
          rest[String(index)] = left
        }
      })
    }
  } else {
    const fields = spec as Spec
    for (const [key, field] of Object.entries(value)) {
      const inner = fields[key]
      const left = inner === undefined ? field : leftover(field, inner)
      if (left !== undefined) {
        rest[key] = left
      }
    }
  }
  return Object.keys(rest).length === 0 ? undefined : rest
}

// Small builders. Text always goes in through textContent.
function make<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  text: string | null = null,
  className = '',
): HTMLElementTagNameMap[K] {
  const made = document.createElement(tag)
  if (text !== null) {
    made.textContent = text
  }
  if (className !== '') {
    made.className = className
  }
  return made
}

function block(text: string | null, empty: string): HTMLPreElement {
  const shown = make('pre', text ?? empty, 'surface')
  shown.classList.toggle('muted', text === null)
  return shown
}

function terms(pairs: readonly (readonly [string, string])[]): HTMLDListElement {
  const list = make('dl', null, 'terms')
  for (const [term, description] of pairs) {
    list.append(make('dt', term), make('dd', description))
  }
  return list
}

function orNone(value: string | number | boolean | null): string {
  return value === null ? 'none' : String(value)
}

function percent(score: Score): string {
  return score.pass_at_1 === null ? 'no shared tasks' : `${(score.pass_at_1 * 100).toFixed(1)} %`
}

function cellText(cell: VerdictCell): string {
  if (cell.status === 'failed' && cell.cause !== null) {
    return cell.cause
  }
  return cell.status === 'not_graded' ? 'not graded' : cell.status
}

// The provenance line above a side, like the one in the HumanEval+
// introduction: what was run, what was only declared, what was reported.
function provenanceLine(provenance: Provenance): string {
  const declared =
    provenance.declared_repo === null
      ? 'nothing declared'
      : `declared ${provenance.declared_repo}` +
        (provenance.declared_revision === null ? '' : ` at ${provenance.declared_revision.slice(0, 8)}`)
  const reported =
    provenance.reported.length === 0
      ? 'nothing reported'
      : 'reported ' +
        provenance.reported
          .map((count) => `${count.model} (${count.answers}, provider: ${count.provider})`)
          .join(', ') +
        (provenance.mixed ? ', MIXED' : '')
  const sampling =
    provenance.sampling.length === 0
      ? 'no sampling fields'
      : provenance.sampling.map((field) => `${field.name} ${field.value}`).join(', ')
  return [
    `${provenance.model_id} via ${provenance.route}`,
    declared,
    reported,
    `thinking ${provenance.thinking}`,
    sampling,
    `${provenance.runs} run(s), ${provenance.distinct_answer_sets} distinct answer set(s)`,
  ].join('; ')
}

function checkTerms(result: CheckResult): HTMLDListElement {
  return terms([
    ['Checked at', result.checked_at],
    ['Declared revision', orNone(result.declared_revision)],
    ["Today's commit", orNone(result.current_commit)],
    ['Weights the same', result.weights_same === null ? 'not known' : result.weights_same ? 'yes' : 'no'],
    ['Run', result.run_state],
    ['Command', result.command],
    ['Note', result.note],
  ])
}

function drawSide(viewModel: ComparisonViewModel, side: SideView): void {
  const section = sideSections[side.side]
  const experimentSelect = make('select')
  experimentSelect.id = `experiment-${side.side}`
  experimentSelect.replaceChildren(
    ...viewModel.experiments.map(
      (option) =>
        new Option(
          `${option.name} (${option.key}): ${option.runs} run(s), ${option.answered} of ${option.total} answered`,
          option.key,
        ),
    ),
  )
  // With no experiment chosen, select nothing: the browser would otherwise
  // show the first option as if it were chosen.
  experimentSelect.value = side.experiment ?? ''
  experimentSelect.addEventListener('change', () => {
    void run(() => selectExperiment(side.side, experimentSelect.value))
  })
  const runSelect = make('select')
  runSelect.id = `run-${side.side}`
  runSelect.replaceChildren(
    ...side.runs.map(
      (option) =>
        new Option(
          `${option.label}: ${option.state}, ${option.answered} of ${option.total}, ${option.source}`,
          option.key,
        ),
    ),
  )
  runSelect.value = side.run ?? ''
  runSelect.addEventListener('change', () => {
    void run(() => selectRun(side.side, runSelect.value))
  })
  const checkButton = make('button', 'Check')
  checkButton.type = 'button'
  checkButton.id = `check-${side.side}`
  checkButton.addEventListener('click', () => {
    void run(() => check(side.side))
  })
  const experimentLabel = make('label', 'Experiment ')
  experimentLabel.append(experimentSelect)
  const runLabel = make('label', 'Run ')
  runLabel.append(runSelect)
  const controls = make('div', null, 'row')
  controls.append(experimentLabel, runLabel, checkButton)

  const parts: HTMLElement[] = [make('h3', side.side === 'left' ? 'Left' : 'Right'), controls]
  const provenance = side.provenance
  if (provenance === null) {
    parts.push(make('p', 'No provenance: choose an experiment.', 'muted'))
  } else {
    parts.push(make('p', provenanceLine(provenance), 'provenance'))
    const details = make('details')
    details.append(
      make('summary', 'Provenance in full'),
      terms([
        ['Declared repository', orNone(provenance.declared_repo)],
        ['Declared revision', orNone(provenance.declared_revision)],
        ['Route', provenance.route],
        ['Model', provenance.model_id],
        ['Routing as sent', orNone(provenance.routing)],
        [
          'Reported',
          provenance.reported.length === 0
            ? 'nothing'
            : provenance.reported
                .map((count) => `${count.provider}, ${count.model}: ${count.answers} answer(s)`)
                .join('\n'),
        ],
        ['Mixed', provenance.mixed ? 'yes: more than one provider or model' : 'no'],
        ['Thinking', provenance.thinking],
        ['Sampling as sent', provenance.sampling.map((field) => `${field.name} = ${field.value}`).join('\n') || 'nothing'],
        [
          'Not sent',
          provenance.not_sent === null ? 'not known' : provenance.not_sent.join(', ') || 'nothing',
        ],
        ['Runs', String(provenance.runs)],
        ['Distinct answer sets', String(provenance.distinct_answer_sets)],
        ['Generation identity', provenance.generation_identity],
        ['Prompt set', orNone(provenance.prompt_set)],
      ]),
    )
    parts.push(details)
    if (provenance.check !== null) {
      const checked = make('div', null, 'check')
      checked.append(make('strong', 'Check'), checkTerms(provenance.check))
      parts.push(checked)
    }
  }

  const table = make('table', null, 'scores')
  const head = make('tr')
  for (const name of ['Oracle', 'Passed', 'pass@1', 'Excluded', 'Verdict identity']) {
    head.append(make('th', name))
  }
  table.append(make('thead'), make('tbody'))
  table.tHead?.append(head)
  for (const score of side.scores) {
    const row = make('tr')
    for (const text of [
      score.oracle,
      `${score.passed} of ${score.denominator}`,
      percent(score),
      score.excluded.join(', ') || 'none',
      orNone(score.verdict_identity),
    ]) {
      row.append(make('td', text))
    }
    table.tBodies[0]?.append(row)
  }
  parts.push(table)
  if (side.scores.length === 0) {
    parts.push(make('p', 'No scores: nothing graded on both sides yet.', 'muted'))
  }
  parts.push(make('p', `Cut off at max_tokens: ${side.truncated} answer(s).`, 'muted'))
  if (side.notices.length > 0) {
    const list = make('ul', null, 'notices')
    list.append(...side.notices.map((text) => make('li', text)))
    parts.push(list)
  }
  section.replaceChildren(...parts)
}

function verdictCell(cell: VerdictCell | undefined): HTMLTableCellElement {
  const td = make('td', cell === undefined ? '' : cellText(cell))
  if (cell !== undefined) {
    td.className = `verdict ${cell.status}`
    td.title = `${cell.oracle}: ${cell.status}${cell.cause === null ? '' : `, ${cell.cause}`}`
  }
  return td
}

function drawTasks(viewModel: ComparisonViewModel): void {
  const selected = viewModel.task?.task_id ?? null
  taskTable.replaceChildren(
    ...viewModel.tasks.map((task) => {
      const row = make('tr')
      row.classList.toggle('selected', task.task_id === selected)
      const choose = make('button', task.task_id, 'link')
      choose.type = 'button'
      choose.id = `task-${task.task_id}`
      choose.addEventListener('click', () => {
        void run(() => selectTask(task.task_id))
      })
      const first = make('td')
      first.append(choose)
      const byOracle = (cells: VerdictCell[], oracle: string): VerdictCell | undefined =>
        cells.find((cell) => cell.oracle === oracle)
      row.append(
        first,
        verdictCell(byOracle(task.left, 'base')),
        verdictCell(byOracle(task.left, 'plus')),
        verdictCell(byOracle(task.right, 'base')),
        verdictCell(byOracle(task.right, 'plus')),
        make('td', task.shared ? 'yes' : 'no'),
        make('td', task.same_prompt === null ? 'not known' : task.same_prompt ? 'yes' : 'NO'),
      )
      return row
    }),
  )
  const shared = viewModel.tasks.filter((task) => task.shared).length
  taskCount.textContent = `${viewModel.tasks.length} tasks; both sides answered ${shared} of them.`
}

function drawTaskSide(container: HTMLDivElement, heading: string, taskSide: TaskSide): void {
  const parts: HTMLElement[] = [make('h3', heading), make('h4', '2. The exact input')]
  const input = taskSide.input
  if (input === null) {
    parts.push(make('p', 'No answer for this task on this side.', 'muted'))
  } else {
    parts.push(make('p', input.note, 'muted'))
    for (const message of input.messages) {
      parts.push(make('strong', message.role), block(message.content, ''))
    }
    parts.push(
      terms([
        ['Other fields as sent', input.sent.map((field) => `${field.name} = ${field.value}`).join('\n') || 'none'],
        ['Prompt tokens, as reported', orNone(input.prompt_tokens)],
      ]),
    )
  }
  parts.push(make('h4', '3. The recorded output'))
  const output = taskSide.output
  if (output === null) {
    parts.push(make('p', 'No answer for this task on this side.', 'muted'))
  } else {
    parts.push(
      terms([
        ['Status', output.status],
        ['Finish reason', orNone(output.finish_reason)],
        ['Completion tokens, as reported', orNone(output.completion_tokens)],
        ['Attempts', String(output.attempts)],
      ]),
      make('strong', 'Content as received'),
      block(output.content, 'none'),
      make('strong', `Reasoning${output.reasoning_field === null ? '' : `, from the field ${output.reasoning_field}`}`),
      block(output.reasoning, 'none'),
      make('strong', 'Code, as extracted for grading'),
      block(output.code, 'none'),
    )
  }
  parts.push(make('h4', '4. The executable verdicts'))
  if (taskSide.verdicts.length === 0) {
    parts.push(make('p', 'No verdicts.', 'muted'))
  }
  for (const verdict of taskSide.verdicts) {
    const box = make('div', null, `surface verdict-box ${verdict.status}`)
    // Passed and excluded say it all; a failure names its cause and owner.
    const failed = verdict.status === 'failed'
    const cause = failed && verdict.cause !== null ? `, ${verdict.cause}` : ''
    const owner = failed && verdict.owner !== null ? ` (owner: ${verdict.owner})` : ''
    box.append(
      make('strong', `${verdict.oracle}: ${verdict.status === 'not_graded' ? 'not graded' : verdict.status}${cause}${owner}`),
      terms([
        ['Seconds', `${orNone(verdict.seconds)} of a limit of ${orNone(verdict.limit_seconds)}`],
        ['Runner', orNone(verdict.runner)],
      ]),
    )
    if (verdict.detail !== '') {
      box.append(block(verdict.detail, ''))
    }
    parts.push(box)
  }
  container.replaceChildren(...parts)
}

function experimentName(viewModel: ComparisonViewModel, key: string | null): string {
  return viewModel.experiments.find((option) => option.key === key)?.name ?? 'no experiment'
}

// Draw the whole page from one view-model. Every command's answer comes here.
function render(viewModel: ComparisonViewModel): void {
  // Keep the keyboard focus on the same control when it is drawn again.
  const focused = document.activeElement?.id ?? ''
  lastViewModel = viewModel
  title.textContent = viewModel.title
  storeLine.textContent =
    viewModel.store === null
      ? 'No store read.'
      : `Store ${viewModel.store.path}, read at ${viewModel.store.read_at}`
  notice.hidden = viewModel.notice === null
  notice.textContent = viewModel.notice
  for (const side of SIDES) {
    drawSide(viewModel, viewModel[side])
  }
  const note = viewModel.comparable
    ? viewModel.comparison_note
    : `Not comparable task by task. ${viewModel.comparison_note ?? ''}`
  comparisonNote.hidden = note === null
  comparisonNote.textContent = note
  drawTasks(viewModel)

  const task = viewModel.task
  taskSection.hidden = task === null
  taskHint.hidden = task !== null
  if (task === null) {
    taskTitle.textContent = 'Steps 2 to 4: one task, side by side'
  } else {
    taskTitle.textContent = `Steps 2 to 4: ${task.task_id}, task ${task.position} of ${task.count}`
    taskPrompt.textContent = task.prompt ?? 'The dataset is not at hand.'
    for (const side of SIDES) {
      const heading = `${side === 'left' ? 'Left' : 'Right'}: ${experimentName(viewModel, viewModel[side].experiment)}`
      drawTaskSide(taskSides[side], heading, task[side])
    }
  }

  const rest = leftover(viewModel, DRAWN)
  more.hidden = rest === undefined
  moreText.textContent = rest === undefined ? '' : JSON.stringify(rest, null, 2)
  if (focused !== '') {
    document.getElementById(focused)?.focus()
  }
}

function showStatus(message: string | null, canRetry = false): void {
  status.hidden = message === null
  statusText.textContent = message
  retryButton.hidden = !canRetry
}

function describe(error: unknown): string {
  if (error instanceof ApiError) {
    return `HTTP ${error.status}: ${error.message}`
  }
  return error instanceof Error ? error.message : String(error)
}

// The last view-model drawn: a failed command draws it again, which undoes
// the choice in a selector.
let lastViewModel: ComparisonViewModel | null = null

// One command at a time. While the back end works, or waits at a
// breakpoint, the page says so and ignores further commands.
let busy = false

async function run(command: () => Promise<ComparisonViewModel>): Promise<void> {
  if (busy) {
    if (lastViewModel !== null) {
      render(lastViewModel) // an ignored command changes nothing
    }
    return
  }
  busy = true
  const waiting = setTimeout(() => showStatus('Waiting for the back end…'), 300)
  try {
    render(await command())
    showStatus(null)
  } catch (error) {
    if (lastViewModel !== null) {
      render(lastViewModel)
    }
    showStatus(describe(error))
  } finally {
    clearTimeout(waiting)
    busy = false
  }
}

// The first view-model. As on the token viewer's page: until uvicorn listens,
// Vite's proxy answers 502, so the page asks again, for up to 20 seconds.
async function firstLoad(): Promise<void> {
  if (busy) {
    return
  }
  busy = true
  let waiting = setTimeout(() => showStatus('Waiting for the back end…'), 300)
  try {
    for (let attempt = 1; attempt <= 40; attempt += 1) {
      try {
        render(await getViewModel())
        showStatus(null)
        return
      } catch (error) {
        clearTimeout(waiting)
        if (!(error instanceof ApiError && error.status === 502)) {
          showStatus(describe(error), true)
          return
        }
        const starting = 'Waiting for the back end to start (HTTP 502)…'
        if (statusText.textContent !== starting) {
          showStatus(starting)
        }
        await new Promise((resolve) => setTimeout(resolve, 500))
        waiting = setTimeout(() => showStatus('Waiting for the back end…'), 300)
      }
    }
    showStatus('The back end does not answer (HTTP 502).', true)
  } finally {
    clearTimeout(waiting)
    busy = false
  }
}

retryButton.addEventListener('click', () => {
  void firstLoad()
})

void firstLoad()
