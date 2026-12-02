// The comparison's API client: one function per route of its sub-application,
// which the back end mounts under /api/humaneval. As in ../api.ts, every
// request goes to the page's own origin, Vite passes /api on to FastAPI, and
// each command answers with the whole view-model.
import type { components } from './schema.d.ts'

// Types generated from /api/humaneval/openapi.json by npm run types:humaneval.
export type ComparisonViewModel = components['schemas']['ComparisonViewModel']
export type SideView = components['schemas']['SideView']
export type TaskRow = components['schemas']['TaskRow']
export type TaskSide = components['schemas']['TaskSide']
export type VerdictCell = components['schemas']['VerdictCell']
export type Side = SideView['side']
type Refusal = components['schemas']['Refusal']
type ValidationProblem = components['schemas']['HTTPValidationError']

// An answer the page cannot use: a status outside 200-299, or a body that is
// not JSON. The message is for the status line.
export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

const BASE = '/api/humaneval'

export function getViewModel(): Promise<ComparisonViewModel> {
  return send('GET', '/view-model')
}

export function selectExperiment(side: Side, key: string): Promise<ComparisonViewModel> {
  const body: components['schemas']['ExperimentChoice'] = { side, key }
  return send('POST', '/experiment', body)
}

export function selectRun(side: Side, key: string): Promise<ComparisonViewModel> {
  const body: components['schemas']['RunChoice'] = { side, key }
  return send('POST', '/run', body)
}

export function selectTask(taskId: string): Promise<ComparisonViewModel> {
  const body: components['schemas']['TaskChoice'] = { task_id: taskId }
  return send('POST', '/task', body)
}

export function check(side: Side): Promise<ComparisonViewModel> {
  const body: components['schemas']['CheckChoice'] = { side }
  return send('POST', '/check', body)
}

async function send(method: 'GET' | 'POST', path: string, body?: object): Promise<ComparisonViewModel> {
  let response: Response
  try {
    response = await fetch(BASE + path, {
      method,
      // FastAPI reads a request body only when it is declared as JSON.
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    // fetch gets no answer at all only when the page's own server, Vite, is down.
    throw new Error("No answer from the page's server. Is npm run dev still running?")
  }
  // When the back end is down, Vite's proxy answers 502 with an empty body.
  const data = parseJson(await response.text())
  if (!response.ok) {
    throw new ApiError(response.status, describeProblem(response, data))
  }
  if (data === null) {
    throw new ApiError(response.status, `the answer to ${BASE + path} is not JSON`)
  }
  return data as ComparisonViewModel
}

function parseJson(text: string): unknown {
  try {
    return JSON.parse(text)
  } catch {
    return null
  }
}

function describeProblem(response: Response, data: unknown): string {
  if (isRefusal(data)) {
    // 400: the controller refused the command. FastAPI's own errors, such as
    // 404 for a path the sub-application does not have, carry a string too.
    return data.detail
  }
  if (isValidationProblem(data)) {
    // 422: the JSON did not fit the request class, so the controller never ran.
    return (data.detail ?? [])
      .map((problem) => {
        const where = problem.loc.slice(1).join('.')
        return where === '' ? problem.msg : `${where}: ${problem.msg}`
      })
      .join('; ')
  }
  return response.statusText || 'no details'
}

function isRefusal(data: unknown): data is Refusal {
  return typeof data === 'object' && data !== null && typeof (data as Refusal).detail === 'string'
}

function isValidationProblem(data: unknown): data is ValidationProblem {
  return (
    typeof data === 'object' && data !== null && Array.isArray((data as ValidationProblem).detail)
  )
}
