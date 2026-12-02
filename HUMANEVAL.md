# HumanEval+ comparison

The second exercise turns this repository into a small HumanEval+ comparison: a second page beside the token viewer, where two experiments stand side by side, task by task, in the four steps of a comparison. Choose the experiment, inspect the exact input, inspect the recorded output, check the executable verdict. Above each side, a provenance line says what was run and what was only declared. The task is in [HUMANEVAL_TASK.md](HUMANEVAL_TASK.md), in this repository, and [samples/](samples/) holds one task with its answers.

Starter: like the token viewer, the comparison runs end to end before any of your code exists. A fake controller answers every command with made-up runs, verdicts and scores. Everything the task asks for can be done in Python, because the page shows whatever the view-model carries. In the code, notes that begin with `Yours:` mark where your work goes, as in the token viewer.

## 1. What the comparison adds

The comparison is a second MVC triple in the same repository:

| Role | In this repository | May not |
|---|---|---|
| Model | _yours_: the store with its import and export, the registry, the identities, the routes to the providers, generating, extracting from the starter's `extract_code` on, the runner, counting | import a view, FastAPI or a UI library |
| Controller | the interface in `humaneval/controller.py` and your class; `humaneval/wiring.py` chooses it | render anything, call a provider, run model code |
| View | the page `frontend/humaneval.html` with its routes in `humaneval/api.py`; your terminal commands | contain domain logic |

The processes:

- **The back end**, uvicorn, serves both pages' routes: the token viewer's under `/api`, the comparison's as a sub-application under `/api/humaneval`, with a lock and a description of its own. It reads the store again on every command, because another process writes it. It never calls a provider and never runs model code.
- **Your terminal commands** run the long stages, each in a process of its own: generate, import, grade, export, status. A provider's 164 answers take minutes; inside a route they would block the page.
- **The runner environment** in `runner/` is a third Python environment, with numpy and nothing else. Your runner starts one child process of it per answer and oracle (section 6).

What the starter provides, and what is yours:

| Part | The starter provides | Yours |
|---|---|---|
| Page, `frontend/humaneval.html` and `frontend/src/humaneval/` | two sides, the four steps, the provenance line, the task list, the notices; every further field of the view-model as JSON | nothing: change it only for nicer drawing |
| Routes, `backend/src/token_viewer/humaneval/api.py` | five routes with their own lock, 400 and 422 answers | routes for the commands you add |
| View-models, `humaneval/view_models.py` | a first version | extend them, then regenerate the types |
| Controller, `humaneval/controller.py` | the interface; a fake controller with a stand-in model in `humaneval/fake_controller.py` | your controller on your store, plugged in at `humaneval/wiring.py` |
| Vocabulary, `humaneval/vocabulary.py` | the answer statuses, the causes with their owners, the oracles, the thinking values | use them, and detect each case |
| Echo, `humaneval/echo.py` | a chat answer built from a task's prompt and reference solution | the echo route in your generate command |
| Extraction, `humaneval/extract.py` | `extract_code`: three minimal rules that cut the code out of an answer, with tests in `backend/tests/test_humaneval_extract.py` | use it; find the answers it turns into false zeros, and improve it under a new version (section 6) |
| Registry, `backend/registry.toml` | its format and two entries | reading it; entries of your own |
| Sources, `backend/sources.toml` | pinned URLs, sizes, SHA-256, licences and published counts | downloading and checking |
| Runner environment, `runner/` | Python 3.13.7 with numpy 2.5.5, locked | the runner and its child script |
| Store, identities, provider clients, generation, runner, counting, import and export, terminal commands, their tests | nothing | everything |

Keep `humaneval/fake_controller.py` when your own controller works: the comparison's route tests use it. When you add a command to `ComparisonController` or a field to a view-model, add it to the fake too.

The command `check` belongs to the menu item **Check**. Without that item, your controller's `check` raises `CommandError` with a sentence that says so; the page shows it as "HTTP 400" with your sentence.

## 2. Run it

Start the back end as in section 1 of the [README](README.md#1-run-everything): it serves the comparison too. Start the page with `npm run dev` as there, and open <http://localhost:5173/humaneval.html>. The token viewer stays at <http://localhost:5173>. <http://127.0.0.1:8000/api/humaneval/docs> lists the comparison's routes.

Set up the runner environment once, in a terminal in **repository**:

```console
cd runner
uv sync
```

**Your terminal commands.** A command is a Python function that your back end's project names. Add a table such as

```toml
[project.scripts]
humaneval = "token_viewer.humaneval.cli:main"
```

to `backend/pyproject.toml`, with `main` in a module of your own, run `uv sync` once in `backend`, and start the command there, as `uv run humaneval ...`. Python's `argparse`, with one subcommand per stage, keeps the arguments readable. A command runs in the back end's environment, with `backend` as its working folder: paths such as `downloads/` are relative to it, and the runner environment lies at `../runner` from there.

Your terminal commands: _yours, the commands and what each one does. They live here, where the presentation starts; your README points here._

**Debugging the comparison.** For one click, stop the back end, keep Vite running, and start **Full stack: back end + comparison page** under **Run and Debug**, as in section 3 of the README. First breakpoints: in the page, the handler for a click on a task, in `drawTasks` in `frontend/src/humaneval/main.ts`; in the back end, the route `select_task` in `humaneval/api.py`, then your controller's `select_task`.

For one grading, add a configuration of your own to `backend/.vscode/launch.json`, like **Back end: uvicorn** but with your command's module and arguments, for example:

```json
{
    "name": "Command: grade",
    "type": "debugpy",
    "request": "launch",
    "module": "token_viewer.humaneval.cli",
    "args": ["grade", "echo"],
    "python": "${workspaceFolder}/.venv/bin/python",
    "windows": { "python": "${workspaceFolder}/.venv/Scripts/python.exe" },
    "cwd": "${workspaceFolder}",
    "console": "integratedTerminal",
    "envFile": ""
}
```

This configuration starts your module as `python -m` does, so the module must end with `if __name__ == "__main__":` and a call of `main()` below it; `uv run humaneval` does not need these lines, the debugger does. Keep `"envFile": ""`, as **Back end: uvicorn** does: without it, the debugger loads `backend/.env` into the command's environment, and a runner that passes that environment on hands your keys to the model's code. Your commands read the key themselves (section 3).

The runner's child process is a program of its own: the debugger stays in the parent. A breakpoint where your runner starts the child shows what it passes. To step through the child, give it a configuration of its own: the runner environment's interpreter as `python`, `${workspaceFolder}/../runner/.venv/Scripts/python.exe` on Windows and `${workspaceFolder}/../runner/.venv/bin/python` elsewhere; your child script as `program`; as `args`, what your runner passes for one stored answer; and `"envFile": ""` here too.

### Try the starter

All the data comes from the fake controller until `humaneval/wiring.py` builds your own.

- A notice says that the data is made up and that the scores are invented, not counted.
- The left side shows the experiment "fake model A, greedy" with its provenance line and its scores; under **Run**, it has two runs, the second a made-up repeat with different answers. The right side shows an experiment imported from a made-up archive: nothing declared, no provider reported.
- The task list shows each made-up task with the verdicts of both sides. Click a task: below the list, steps 2 to 4 show it side by side. For the imported side, step 2 says that no request was recorded.
- Choose "fake model A, sampled, thinking on" on one side: its tasks show every answer status, among them an answer cut off at `max_tokens`, an empty one, one whose every attempt failed, and one never requested.
- Click **Check**: a made-up check result appears under the provenance line. The fake sends nothing to Hugging Face.

## 3. The registry

`backend/registry.toml` holds one table per experiment. Every value in it is what you send or what you claim, never a measurement.

| Field | Meaning |
|---|---|
| `route` | `echo`, `nvidia_build` or `openrouter` |
| `model` | the model's id at that route; `reference` for the echo |
| `routing` | optional, OpenRouter only: the provider object to send, such as an order of endpoints without fallbacks |
| `thinking` | `on`, `off` or `unavailable`: what the switch means, not how a route spells it. Each route spells it its own way, as the table of the two routes below shows |
| `prompt_template` | the name of a prompt template, with its version |
| `declared` | what you claim about the checkpoint: `repo` and `revision` on Hugging Face, and the `quantization` |
| `sampling` | exactly the fields to send, with their values; a field left out is not sent, and the provider chooses it. The fields that count as sampling and length, for "not sent" on the page: `temperature`, `top_p`, `top_k`, `min_p`, `presence_penalty`, `frequency_penalty`, `repetition_penalty`, `seed`, `max_tokens` |
| `price` | USD per million `input` and `output` tokens, with its `source` and the day it was `read_on` |

The starter ships two entries:

- `echo`: the route that answers every task with its own reference solution (section 4).
- `nemotron-nvidia-build-greedy`: Nemotron 3.5 Lightning on NVIDIA Build, thinking off, temperature 0, `top_p` 1, `seed` 1234, `max_tokens` 2048. It declares the NVFP4 repository at the revision the course repository's `token_lab` pins, in [tokenize_chat.py](https://github.com/L3GJ0N/engineering_agentic_ai_systems_hs_aalen/blob/main/token_lab/src/eaas_token_lab/tokenize_chat.py). NVIDIA Build does not say which checkpoint it serves, so this is a claim.

The two routes to Nemotron 3.5 Lightning, as the course repository's [llm_inference](https://github.com/L3GJ0N/engineering_agentic_ai_systems_hs_aalen/tree/main/llm_inference) shows them, with one request each on 29 November 2026:

| | NVIDIA Build | OpenRouter |
|---|---|---|
| URL | `https://integrate.api.nvidia.com/v1/chat/completions` | `https://openrouter.ai/api/v1/chat/completions` |
| `base_url` for the OpenAI SDK | `https://integrate.api.nvidia.com/v1` | `https://openrouter.ai/api/v1` |
| `model` | `nvidia/nemotron-3.5-lightning-30b-a3b` | `nvidia/nemotron-3.5-lightning:free` |
| Key in `backend/.env` | `NVIDIA_API_KEY` | `OPENROUTER_API_KEY` |
| Header | `Authorization: Bearer` and the key | the same |
| Thinking off | `"chat_template_kwargs": {"enable_thinking": false}` | `"reasoning": {"enabled": false}` |
| Reasoning text, when thinking is on | `message.reasoning_content` | `message.reasoning`, and `message.reasoning_details` with entries of type `reasoning.text` |
| Reasoning tokens | `usage.completion_tokens_details.reasoning_tokens` | the same |

With thinking off, NVIDIA Build sent no reasoning field and OpenRouter sent `"reasoning": null`; both counted 0 reasoning tokens. Read the current terms and limits of your route before a run, on NVIDIA Build's [model page](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) or in OpenRouter's [Limits](https://openrouter.ai/docs/api_reference/limits); the task sheet names those of 29 November 2026.

**Your key.** Create it under **Settings > API keys** on [build.nvidia.com](https://build.nvidia.com/settings/api-keys), or under **API Keys** on [openrouter.ai](https://openrouter.ai); the course repository's walkthroughs show each screen (October 2026). Copy `backend/.env.example` to `backend/.env`, which Git ignores, and put the key after its name. Python does not read `.env` by itself: load it in your commands, for example with `python-dotenv` (`uv add python-dotenv` in `backend`, then `from dotenv import dotenv_values` and `dotenv_values(".env")`), as `llm_inference` does. The back end needs no key: it never calls a provider.

**Your HTTP client.** Add the one you use with `uv add requests` or `uv add openai` in `backend`. Requests brings no type information of its own, so add it for the strict type check of section 8 too: `uv add --dev types-requests`. With Requests, `requests.post(url, headers=..., json=body, timeout=60)` retries nothing unless you add it. With the OpenAI SDK, `OpenAI(base_url=..., api_key=..., timeout=60, max_retries=0)` switches its retries off, and fields outside OpenAI's schema, such as `chat_template_kwargs` or `reasoning`, go into `extra_body`.

The prompt template `humaneval-chat-v1` is one user message. Its content is the line `Complete the following Python function. Reply with the complete function in one Python code block.`, a blank line, a line with three backticks and `python`, the task's prompt exactly as the dataset holds it (it ends with a line break), and three backticks. A template of your own gets a name of its own.

## 4. The data and the echo

`backend/sources.toml` pins everything the comparison downloads, with URL, size and SHA-256:

- **HumanEval+**, release v0.1.10 of `evalplus/humanevalplus_release`: three of its files, each with all 164 tasks. HumanEval+ is under Apache-2.0; HumanEval itself, from `openai/human-eval`, under MIT. Which file and which field hold which tests is yours to find out (section 10).
- **The shared run**: GPT-4's greedy answers to all 164 tasks, as EvalPlus published them in the release v0.1.0 of `evalplus/evalplus`, as one archive. Every group imports and grades the same answers, so your counts can be compared with other groups' and with the ones EvalPlus publishes: 88.4 on HumanEval and 79.3 on HumanEval+, as pass@1 in percent, which is 145 and 130 of 164 tasks. EvalPlus counts HumanEval/32 in both; no count of 163 rounds to 79.3. The archive holds one top folder named after the run, `gpt-4_temp_0.0/`, with one folder per task, `HumanEval_<n>/0.py`, and the generation's arguments in `args.txt`, a printed Python `Namespace(...)`: read it as text, never with `eval`. Each program is bare code, without a code block, written after EvalPlus's own extraction of 2023; nothing of the request or the raw answer was recorded. Your import reads that layout.
- **Two more sample sets** of the same release, for the menu of the task sheet, with their published counts.

Download each file into `backend/downloads/`, which Git ignores, and check its size and SHA-256 before you read it. Never re-host these files in your repository: point to them, as `sources.toml` does.

**The echo.** `echo_completion(prompt, canonical_solution)` in `humaneval/echo.py` returns the body of a chat answer whose content is the task's prompt followed by its reference solution, in one Python code block, with `finish_reason` `stop` and usage counts of 0. That is the complete function with the helper functions and imports the prompt holds: in four tasks, HumanEval/10, /32, /38 and /50, more than one function. It sends nothing and extracts nothing: your generate command reads the task from the dataset, passes the two texts in, and stores the body as the route `echo`'s answer. With a correct extraction and runner, your echo run passes 164 of 164 tasks with the base tests and 163 of 163 with the plus tests: one task is left out of plus, and the task sheet asks you to find out why.

## 5. The vocabulary

`humaneval/vocabulary.py` fixes the words the page knows. The generated TypeScript types turn each into a string union.

Answer statuses, for one task's request:

| Status | When |
|---|---|
| `ok` | an answer with text, `finish_reason` `stop`; an imported answer with text, which records no finish reason |
| `length` | cut off at `max_tokens`, `finish_reason` `length`; its content may be `null` |
| `empty` | `finish_reason` `stop` with `null` or an empty string |
| `error` | every attempt failed: an HTTP error, a timeout, a 200 with `error` in the body or in `choices[0]`, NVIDIA's 202 |
| `missing` | never requested |

Answers with status `error` or `missing` are not graded and do not enter a denominator. A verdict's status is `passed`, `failed`, `excluded` or `not_graded`. Its cause says why, and `OWNER` says whose fault the cause is:

| Cause | Owner | When |
|---|---|---|
| `passed` | none | the tests ran to the end |
| `assertion_failed` | model | an assertion of the tests failed |
| `runtime_error` | model | the code raised an exception, `SystemExit` included |
| `syntax_error` | model | the code does not compile |
| `missing_entry_point` | model | no callable with the task's entry point name |
| `recursion_error` | model | the recursion limit was reached |
| `import_error` | model | the code imports a module that does not exist |
| `no_code` | model | the answer is complete but holds no code your extraction accepts |
| `cut_off` | limits | the answer was cut off at `max_tokens` before usable code |
| `timeout` | limits | the time limit was reached |
| `memory_error` | limits | the process ran out of memory |
| `environment_error` | environment | the runner environment's own package is missing: numpy, the only one it holds. A missing module of any other name is the model's `import_error` |
| `test_load_error` | pipeline | the tests do not compile or load |
| `no_result` | pipeline | the child process ended without a result |
| `excluded` | none | these tests are not valid for this task |

## 6. The tests without Docker

**From an answer to code.** The tests call a Python function; a chat answer is text. `extract_code` in `humaneval/extract.py` cuts the code out of an answer's content with three minimal rules: the first closed Python block; else the whole content, if it holds no backticks at all, as EvalPlus's archive does; else no code. On the echo's answers and on the shared run, these rules find the code. They are not enough everywhere: an answer can be right as text and still give no code, or the wrong code, because its form is not what the rules expect, and the verdict then blames the model for the parser's failure. Such false zeros change your counts and every comparison built on them. The extraction's tests show two such answers. Find more, decide what to do about them, give every change a new `EXTRACTOR_VERSION`, and never search the reasoning for code.

Your runner executes model code. The task sheet lists what it must do: one child process of the runner environment per answer and oracle, a time limit, a fresh temporary folder, an environment without any key, and never in the back end's process. Start the runner environment's interpreter directly, `runner/.venv/Scripts/python.exe` on Windows and `runner/.venv/bin/python` elsewhere, never through `uv run` for each task. These paths start at the repository folder: from a command in `backend`, they begin with `../runner`.

The time limit: some plus tests take seconds even for the reference solution. The slowest, HumanEval/139, took 6 to 8 s on a recent laptop under load. Start with 30 s per task, or measure your echo run's slowest task and keep a wide margin; an echo task that times out is a limit to raise, not a fault of the model.

What this does not protect: a child process can read and write every file your account can, open network connections, and, on Windows, use all the memory there is. HumanEval+ answers are harmless in practice. A container, as the instructor's evaluation tool uses, would add these protections; this exercise does without one on purpose, and your README says so.

Ruff's security rules flag the runner, as they should: `S603` for starting a process, `S102` for `exec`. Expect them, and suppress them only line by line, with a comment that says why the line is safe enough, as a second comment after the directive, for example `# noqa: S603  # a fixed interpreter and script, no shell`. Ruff 0.17 refuses a colon after the code, as in `# noqa: S603: ...`, and then reports the line anyway. Never switch a rule off for a whole file.

## 7. The exchange format, version 1

Runs travel in one format of their own: from the member who has a key to the others, with a member to a new group, and between groups that compare the same experiment. The format names no store: your store is your own design, and your import and export translate between the two. One folder per run:

```text
<run>/
    run.json              the description
    answers.jsonl         one line per task that has an answer record, in the dataset's order
    verdicts/<short>/     one folder per verdict identity
        verdict.json      the verdict identity in full
        verdicts.jsonl    one line per task
```

`run.json`:

| Field | Meaning |
|---|---|
| `format`, `version` | `"eaas-humaneval-run"` and `1` |
| `run_id` | the run's id, unique in your store |
| `source` | `"generated"` or `"imported"` |
| `created`, `updated` | ISO 8601 with a time zone |
| `generation_identity` | `hash` (64 hex digits), `short` (its first 12) and `fields`, the object you hashed. The hash is SHA-256 over the UTF-8 bytes of `fields` as canonical JSON: keys sorted, separators `,` and `:` without spaces, characters not escaped to ASCII, no NaN. In Python: `json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)`. Which fields you hash is yours |
| `dataset` | `name`, `release`, `file` and `sha256` of the file the prompts came from |
| `tasks` | `total`, `answered` and `status`, a count per answer status |
| `provenance` | `declared` as in the registry, or as an import's source declares it; `measured`: `reported`, a list of `provider`, `model` and `answers`, and `mixed` |
| `tool` | `name` and `version` of the program that wrote the folder |

A line of `answers.jsonl`:

| Field | Meaning |
|---|---|
| `task_id`, `prompt_sha256` | the task, and the SHA-256 of the UTF-8 bytes of the dataset's prompt the answer was given for, before any template, or `null` if not known |
| `request` | the body as sent, without any header; `null` if not recorded |
| `attempts` | each request: `n`, `sent_at`, `http_status`, `status` (`"answered"` or `"failed"`), `retry_after` (the `Retry-After` header's text as received, or `null`), `seconds`, `error`, `response` as received |
| `final` | `status` (an answer status), `content`, `reasoning`, `reasoning_field`, `finish_reason`, `usage`, `reported_model`, `reported_provider` |

An imported answer records only what its archive holds: `request` is `null`, `attempts` an empty list, `prompt_sha256` the prompt's hash only if you know which prompt the answer was given for, and in `final` the status, the content and `null` for everything else. `samples/humaneval_0_answer_imported.json` shows one.

`verdict.json` holds `format` (`"eaas-humaneval-verdicts"`), `version` (`1`), `hash`, `short` and `fields`: the generation identity, the oracle, a SHA-256 of the oracle's test code (computed as you choose, so that it changes when the tests change), the versions of your extraction and your runner, the time limit, and the runner environment's Python and numpy versions. A line of `verdicts.jsonl` holds `task_id`, `code_sha256`, `code`, `status`, `cause`, `seconds` and `detail`.

A made-up example: the first lines of a `run.json`, and one line of `answers.jsonl`, wrapped here for reading. Every value is invented.

```json
{
  "format": "eaas-humaneval-run",
  "version": 1,
  "run_id": "2026-12-01T10-15-00",
  "source": "generated",
  "created": "2026-12-01T10:15:00+01:00",
  "updated": "2026-12-01T10:22:31+01:00",
  "generation_identity": {"hash": "4f0c…", "short": "4f0c1d2e3a4b", "fields": {"route": "echo", "model": "reference"}},
  "tasks": {"total": 164, "answered": 2, "status": {"ok": 2, "length": 0, "empty": 0, "error": 0, "missing": 162}}
}
```

```json
{"task_id": "HumanEval/0", "prompt_sha256": "9a1b…", "request": {"model": "reference", "messages": [{"role": "user", "content": "…"}]},
 "attempts": [{"n": 1, "sent_at": "2026-12-01T10:15:00+01:00", "http_status": null, "status": "answered", "retry_after": null,
 "seconds": 0.0, "error": null, "response": {"object": "chat.completion", "model": "reference", "choices": ["…"]}}],
 "final": {"status": "ok", "content": "```python\n…```", "reasoning": null, "reasoning_field": null, "finish_reason": "stop",
 "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}, "reported_model": "reference", "reported_provider": null}}
```

Before you hand a run on, search it for keys and for your own paths: the format holds no request header, and of the response headers only the text of `Retry-After`, but an error text can quote a header, and a traceback names the folders of the machine it ran on, your user name among them.

## 8. Checks

The checks of the README cover the comparison's back end: `uv run pytest` runs its route and contract tests too. In `frontend`, one more check:

```console
cd frontend
npm run build
npm run types:check
npm run types:humaneval:check
```

`npm run build` builds both pages. `npm run types:humaneval` and `npm run types:humaneval:check` read `/api/humaneval/openapi.json` from the running back end, as `npm run types` reads the token viewer's; restart the back end after a change to the view-models first. The token viewer's `npm run types:check` is not affected by the comparison: the sub-application has a description of its own.

## 9. Adding the comparison to an existing repository

A group that starts from the template's version 2 has all of this already. A group that keeps a member's token viewer copies the comparison into that repository instead. Get the files of the template's `main` branch, for example with **Code > Download ZIP** on the template's page, and copy these into your repository, at the same paths:

- `HUMANEVAL.md`, `HUMANEVAL_TASK.md` and `samples/`; `backend/registry.toml`, `backend/sources.toml`, `backend/.env.example`
- `backend/src/token_viewer/humaneval/`, the whole folder
- `backend/tests/test_humaneval_routes.py`, `backend/tests/test_humaneval_contract.py`, `backend/tests/test_humaneval_extract.py`
- `frontend/humaneval.html`, `frontend/src/humaneval/`, the whole folder
- `runner/`, the whole folder
- `SETUP_PROMPT.md`, in place of yours if you have one: the new one also sets up the runner and the comparison page

Then three edits to files you have:

1. `backend/src/token_viewer/api.py`: after the line `from token_viewer.controller import CommandError, Controller`, add

   ```python
   from token_viewer.humaneval.api import comparison_app
   ```

   and after the last line, `app: FastAPI = create_app(build_controller())`, add

   ```python
   # The HumanEval+ comparison, outside create_app: its own routes, lock and
   # description at /api/humaneval/openapi.json (HUMANEVAL.md).
   app.mount("/api/humaneval", comparison_app())
   ```

2. `frontend/package.json`: after the script `types:check`, add a comma and two scripts:

   ```json
   "types:humaneval": "openapi-typescript http://127.0.0.1:8000/api/humaneval/openapi.json -o src/humaneval/schema.d.ts",
   "types:humaneval:check": "openapi-typescript http://127.0.0.1:8000/api/humaneval/openapi.json -o src/humaneval/schema.d.ts --check"
   ```

3. `frontend/vite.config.ts`: at the start of the object passed to `defineConfig`, add

   ```ts
   build: {
     rolldownOptions: {
       input: { main: 'index.html', humaneval: 'humaneval.html' },
     },
   },
   ```

Needed for the presentation's breakpoints: the debug configuration **Comparison page: integrated browser** in `frontend/.vscode/launch.json` and its compound **Full stack: back end + comparison page** in `token_viewer.code-workspace`, copied from the template into the files you have. Recommended, in `backend/.gitignore`: `runs/`, if your store lives there, and the template's comment above `.env` in place of yours, which says the project needs no credentials. Then run every check of section 8. If your own tests restrict what `api.py` may import, as an architecture test or an import-linter contract can: right after these edits nothing breaks, because the comparison only reaches its fake. Once your comparison's model enters, extend the checks instead of loosening them. With import-linter, add `token_viewer.humaneval.api` and your comparison's terminal views as source modules of your views contract, allow exactly their import of `token_viewer.humaneval.wiring`, as for the token viewer's `wiring.py`, and add the comparison's controllers to your controllers contract.

## 10. Decisions

Starter: four questions are left open on purpose. Decide them, and record what you chose and why in a section of your README for the comparison, beside the token viewer's decisions:

- **Identity.** What belongs in your generation identity, and what only in the provenance? Do you recognise "already run" by the Hugging Face commit or by the weight files' hashes?
- **Interruptions.** How does your run survive an interruption, and how do your files stay whole on Windows, where `os.replace` (or `Path.replace`, which the repository's Ruff rules ask for) fails while another process holds the target open?
- **Oracles and extraction.** Which HumanEval+ file and field is which oracle? Which answers does the starter's extraction turn into false zeros, and what do you change?
- **pass@1.** What does a pass@1 at n = 1 and temperature 0 tell you, and what does it not?

## 11. Troubleshooting

| What you see | Check |
|---|---|
| <http://localhost:5173/humaneval.html> does not load | Vite is not running: start it in `frontend` with `npm run dev`. |
| The comparison page says "Waiting for the back end to start (HTTP 502)…" | The back end is not running: start it, or the debugger, as for the token viewer. |
| `npm run types:humaneval` stops with "ECONNREFUSED 127.0.0.1:8000" | The back end is not running. Start it, then run the command again. |
| `npm run types:humaneval:check` fails after you changed a view-model | The types no longer match: restart the back end, run `npm run types:humaneval`, and commit `src/humaneval/schema.d.ts`. |
| A command on the comparison page fails with HTTP 500 | Python raised an exception in your controller: a bug. uvicorn prints the traceback in its terminal. |
| On Windows, an answer that prints characters such as emoji fails with `UnicodeEncodeError` and `'charmap'` | Not the model's fault: the child process writes to a pipe in the Windows code page. Start it in UTF-8 mode, with `-X utf8`, and read its output as UTF-8. |
| On Windows, writing a file of your store fails with `PermissionError` and "WinError 5" | Another process, such as the back end reading the store, holds the target open. Keep files open only briefly, and try the replacement (`Path.replace`) again after a moment. |
| `uv sync` in `runner` cannot find Python 3.13.7 | uv downloads it when it may; otherwise run `uv python install 3.13.7` first. |
