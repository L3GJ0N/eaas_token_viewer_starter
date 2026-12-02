# Exercise: a HumanEval+ comparison

## In short

Build a tool that shows how well two models write code. It sends the 164 tasks of HumanEval+ to the course model, Nemotron, stores every answer, runs each task's unit tests on the answers, and sets Nemotron beside GPT-4's published answers, task by task, on the page the starter gives you. In five steps, each of which ends with something that runs:

1. **Store:** every answer on disk; a stored answer is never requested again. The echo answers every task without a model, so you start without a key.
2. **Test:** each answer against the base tests and the plus tests, in a child process of its own.
3. **Nemotron:** a run of at least 20 tasks, with your own client.
4. **Compare:** Nemotron against GPT-4 on the page, and a run exported to the other members.
5. **Your own part:** at least two items of the menu, and a small research question that your tool answers.

You present your repository live in class, in 10 minutes; its README records your decisions.

Fixed are only these rules:

- Model code runs in a child process with a time limit, in a temporary folder, without keys, never in the back end.
- Keys stay out of code, commits, runs and prompts.
- Thinking stays off, except in experiments about thinking, and every pass@1 names its denominator.
- AI tools give you hints, not your solution; every prompt goes into `AI_USAGE.md`.

**How you build it is yours.** The rest of this sheet and `HUMANEVAL.md` describe one way through, in detail, because the exercise is hard: use them as a map, not as a recipe. Where you see a better way, take it: another design, another model, a question of your own, a page that draws more. Your README says what you did differently and why.

## The task in detail

This task sheet is part of your repository, beside `HUMANEVAL.md`, the guide to the comparison, and `samples/`, one task with its answers. Apart from the downloads that `backend/sources.toml` pins, your provider key, your route's current terms, and the pages that single choices and menu items name, everything the exercise needs is here. Its current version is always on the template's `main`, [HUMANEVAL_TASK.md](https://github.com/L3GJ0N/eaas_token_viewer_starter/blob/main/HUMANEVAL_TASK.md); a correction during the semester is made there.

Turn your group's repository into a small HumanEval+ comparison. Run HumanEval+ on the course model, Nemotron 3.5 Lightning, yourselves, and store every answer, so that a task with an answer is never requested again unless you repeat a run on purpose. Import a shared run, GPT-4's answers to the same 164 tasks as EvalPlus published them. Run the HumanEval+ tests on the stored answers, with the base tests and the extended plus tests, and compare your counts for GPT-4 with the ones EvalPlus publishes. Then compare your Nemotron run with the shared run side by side, task by task, on the page the starter gives you: which input each model received, what it wrote, and what the tests decided. Above each side, a provenance line says what was run and what was only declared.

The page follows the four steps of a comparison from the HumanEval+ introduction: choose the experiment, inspect the exact input, inspect the recorded output, check the executable verdict.

Start without a provider. Once the files that `backend/sources.toml` pins are downloaded, an echo source answers every task with its reference solution, so you can build your store and your tests before any request goes to a model. You need a provider account only from step 3 on, and one member's account is enough: a run travels to the others as an export.

The exercise is introduced in class; most of it is homework, for about a week. You write Python. The comparison page is written in TypeScript and already runs; it shows whatever your Python code sends it, as in the first exercise.

Two words used throughout. An **oracle** is one set of tests that decides pass or fail: here **base**, HumanEval's original tests, and **plus**, HumanEval+'s extended ones. **pass@1** is the share of graded tasks whose one answer passes: tasks passed divided by tasks graded.

## Seven questions

Seven questions run through the exercise. The introduction in class discusses them before you start, and each step below answers part of them. You do not answer them separately: the decisions in your README answer them step by step, and questions 6 and 7 only if you choose their menu items. Every group does step 3's check that thinking stayed off.

1. **How do the tasks get through a model?** Which format you read them from, how a task becomes a request, and how the code comes back out of the answer: step 1 with the echo, step 2 for cutting the code out, step 3 with Nemotron, and the menu item with tasks of your own. In class only, with no answer in your README: how does a coding agent such as Claude Code get code into a file without cutting it out of text?
2. **How do you store what comes back,** when every provider and model answers a little differently, a request fails or a run is interrupted? Steps 1, 3 and 4.
3. **How do you run the dataset's unit tests** on an answer, and how safely? Step 2.
4. **What do you store, under which identity, and what must never go into a run?** And where does the first exercise's MVC still fit? Steps 1 to 4, and `HUMANEVAL.md`, section 1.
5. **What makes a comparison fair,** between two runs and against published counts, and what does the page need for it? Steps 1, 2 and 4.
6. **How likely was each token the model generated, and which other tokens were likely in its place?** Can your route tell you at all, and what would such a view take? A menu item of step 5.
7. **Can you get at the model's reasoning?** How do you recognize it as a user, how would you show it, and what would it take? A menu item of step 5.

Of the four questions that `HUMANEVAL.md`, section 10, leaves open, Identity belongs to question 4, Interruptions to question 2, Oracles and extraction to questions 3 and 1, and pass@1 to question 5.

Reasoning stays out of your comparisons; only question 7's menu item and the extra that compares thinking on and off switch it on. Every other experiment of yours switches thinking off where its model has a switch, because the chat templates of Nemotron and of Qwen3.6 turn thinking on unless you switch it off; step 3 checks that it stayed off. Choose no model that always thinks. The starter's fake shows thinking on only to fill the page.

## Get started

The comparison is version 2 of the starter template, [L3GJ0N/eaas_token_viewer_starter](https://github.com/L3GJ0N/eaas_token_viewer_starter), on its `main` branch. Groups change during the semester, so there are two ways in, and both lead to the same layout:

- **A fresh repository.** One member creates it with **Use this template** on the template's page, as in the first exercise, and adds the others as collaborators. It has the token viewer's starter and the comparison.
- **A member's token viewer.** Keep that repository and copy the comparison into it: [HUMANEVAL.md, section 9](HUMANEVAL.md#9-adding-the-comparison-to-an-existing-repository) lists the files, the three small edits to files you have, and the debug configuration the presentation needs. Your token viewer keeps working; the comparison needs no finished token viewer.

Then, in your repository, following [HUMANEVAL.md, section 2](HUMANEVAL.md#2-run-it):

1. Start the back end and the page as for the token viewer, and open <http://localhost:5173/humaneval.html>. A fake controller fills the page with made-up runs; try it first, as `HUMANEVAL.md` describes.
2. Set up the runner environment once: in a terminal in **repository**, `cd runner`, then `uv sync`. It is a uv project of its own, with Python 3.13.7 and numpy 2.5.5 and nothing else: the interpreter your tests will run model code with.
3. Read `backend/sources.toml`, `backend/registry.toml` and the rest of `HUMANEVAL.md`: what the starter gives you, the vocabulary of statuses and causes, the exchange format, and four questions left open on purpose.
4. Start a section of your README for the comparison, beside the token viewer's; in a fresh repository, leave the token viewer's _Yours_ lines and Starter notes as they are. Your decisions and their reasons go there, step by step: [What your README holds](#what-your-readme-holds) lists them.

If you work in WSL, do all of this inside WSL, in the WSL file system, and never share `.venv` with Windows.

## What else you use

- **The providers.** `HUMANEVAL.md`, section 3, lists both routes to Nemotron: the URL, the model's id, the name of the key in `backend/.env` and how each route switches thinking off. Your key goes into your repository's `backend/.env`, which Git ignores; never into code, a prompt or a run you share. The course repository's [llm_inference](https://github.com/L3GJ0N/engineering_agentic_ai_systems_hs_aalen/tree/main/llm_inference) shows both routes in running code, with Requests and with the OpenAI SDK, and how to create an account and a key.
- **The data.** `backend/sources.toml` pins every file the comparison downloads, with its URL, size and SHA-256: three files of HumanEval+ v0.1.10, the shared run, and two more sample sets for the menu. Nothing is re-hosted apart from the one task in `samples/`; download each file yourselves and check it.
- **One task on its way to the tests.** [samples/](samples/) holds HumanEval/0 as the dataset holds it, the echo's answer to it and a made-up model's answer, both as records of the exchange format. Section [Samples](#samples) explains them.
- **The shared run.** GPT-4's greedy answers to all 164 tasks, from EvalPlus's release [v0.1.0](https://github.com/evalplus/evalplus/releases/tag/v0.1.0) of 3 May 2023, "Pre-Generated LLM Code Samples for HumanEval+", which EvalPlus published for reuse. Every group grades the same answers, so your counts can be set beside the other groups' and beside EvalPlus's [leaderboard](https://evalplus.github.io/leaderboard.html), which lists "GPT-4 (May 2023)" with 88.4 on HumanEval and 79.3 on HumanEval+ (read 29 November 2026): 145 and 130 of 164 tasks.

## What to deliver, in this order

Each step ends with something that runs, so your group can stop at any point and present what works.

### 1. Your store, filled twice

- Download the HumanEval+ files and the shared run first, and check each against `sources.toml` before you read it: the generate command needs the dataset even for the echo. Python's `hashlib`, PowerShell's `Get-FileHash -Algorithm SHA256` or `sha256sum` compute a SHA-256.
- Design your store: where runs live, one file per task or one file per run, how a file stays whole when a process dies or when Windows holds it open. Your choice, with a reason in your README.
- A generate command takes a registry entry and a list of tasks, and stores one answer per task. With the `echo` entry it needs neither network nor key. A second call stores nothing new; an interrupted call continues where it stopped.
- An import command brings the shared run into your store from EvalPlus's own layout: one top folder with a folder per task and its program, and the generation's settings in `args.txt`. Nothing about the requests was recorded, and your provenance says so.
- The comparison page shows the echo run and the shared run side by side, through your own comparison controller, plugged in with one change in `humaneval/wiring.py`.

<details>
<summary>Check your reasoning</summary>

Run your generate command twice in a row. The second call must request nothing and report every complete task as reused. If it requests again, something in what your store compares changes between two calls, such as a time stamp, or a value that is read anew each time; find it and leave it out of the comparison.

Stop the command in the middle and run it again: it must continue, not start over, and not lose the tasks it had. The echo answers all 164 tasks faster than you can press Ctrl+C, so test it in a test of your own that stops the command after a few answers, and again by hand in step 3, when the requests take seconds.

</details>

### 2. The tests

- A runner executes an answer's code with the base tests or the plus tests, in a child process of the runner environment, with a time limit per task, in a fresh temporary folder, and with an environment that holds no key. Never in the back end's process.
- The extraction: the starter's `extract_code` in `humaneval/extract.py` cuts the code out of an answer's content with three minimal rules, never out of its reasoning. Use it, find the answers it gets wrong, and improve it; its version enters your verdict identity (`HUMANEVAL.md`, sections 6, 7 and 10). [Samples](#samples) shows three answers and the code in each.
- On the echo run: base 164 of 164 and plus 163 of 163. One task is left out of plus: find out why, and say so in your README.
- The shared run, graded with both oracles. Its failures are real, among them a program that does not parse. Compare your counts with EvalPlus's published ones, and explain any difference.
- Each verdict is stored with its cause, from the vocabulary in `humaneval/vocabulary.py`, and beside the run, so that a later step only reads it. Store it under a verdict identity: a corrected runner or a longer time limit grades again without generating again.
- pass@1 per oracle, over the tasks both sides share, with the denominator named. A second grading of the same run grades nothing again.

**A good answer in the wrong form.** The tests call a Python function; a model answers with text. An answer can be right as text and still be lost on the way: when its form is not what your extraction expects, it gives no code or the wrong code, and the verdict blames the model for your parser's failure. Two forms the starter's rules miss: closing backticks right after the last line of code, and an example before the function. Such false zeros change your counts and every comparison built on them, so look at the failures your extraction causes before you trust a number. A coding agent does not need this guess: question 1 asks how it gets code into a file.

Ruff's security rules will flag your runner: `S603` for starting a process, `S102` for `exec`. That is expected. Suppress them only line by line, with a reason, as `HUMANEVAL.md`, section 6, shows.

<details>
<summary>Check your reasoning</summary>

The echo answers every task with its own reference solution. If your runner passes fewer than 164 of 164 base tasks for it, the fault is in your extraction, your runner or your runner environment, never in the model: look at the causes of the failures first.

If your plus count for the shared run is the same as your base count, or higher, check which file's `test` field you grade as plus. HumanEval+ has many more inputs per task than HumanEval; they must be able to fail an answer that passes base.

If many answers of one model fail with `no_code`, `syntax_error` or `missing_entry_point`, open a few of them: if the code is right and only its form is unusual, the fault is your extraction's, not the model's.

If a base test fails with a `NameError` for a function that the task's prompt defines, such as `encode_cyclic` in HumanEval/38, the model is not at fault: check what your runner executes.

If an answer that uses `np` without ever importing numpy passes the plus tests, your answer and your tests share more than they should. Neither the echo nor the shared run holds such an answer: write one yourselves to check.

If the echo times out on a plus task, your time limit is too short: some plus tests take seconds even for the reference solution.

</details>

### 3. Nemotron for real

- A client for your route to Nemotron behind the same generate command, and a registry entry for your experiment.
- Every failed attempt is recorded and tried again on the next call: HTTP 429 (with `Retry-After`, if sent), 5xx, timeouts, a 200 with `error` in the body or in `choices[0]`, and NVIDIA's 202. An answer cut off at `max_tokens` and an empty answer are answers: stored with their status and not retried. Within one call, a failed task is not tried again: after a 429, stopping and saying when to call again spares your limit; after other failures, go on with the next task or stop, as you decide and say in your README. NVIDIA's 202 means accepted but still pending: the answer would have to be polled with the request id in `NVCF-REQID`, which this exercise does not ask for, so record it as a failed attempt.
- Your generation identity: everything that decides the answers, so that "already run" can be recognised per task.
- At least 20 tasks, graded with both oracles. A second call requests nothing new.

<details>
<summary>Check your reasoning</summary>

With a small `max_tokens`, an answer can stop in the middle of the function, with `finish_reason` `length`. If your command asks for such tasks again and again, it treats an answer as a failure: a larger `max_tokens` is a new experiment, not a retry. Grade such an answer all the same: when the cut leaves no usable code, with the cause that `HUMANEVAL.md`, section 5, has for an answer cut off by your limit; a complete code block before the cut is graded as usual. The starter's entry, with 2048 tokens, may never reach its limit, so check this offline too, in a test whose route answers with `finish_reason` `length`: the second call must request nothing.

Check that no answer came back with reasoning: no reasoning text in the message, and `reasoning_tokens` 0 where the route reports it; `HUMANEVAL.md`, section 3, names the fields of both routes. If one did, your switch did not reach the model: keep the answer, do not ask for it again, name the tasks in your README, and find out why before you compare.

If your store holds an `Authorization` header or a key anywhere, in a request, an attempt or an error text, remove it and change the code that wrote it: a run is meant to be shared.

</details>

### 4. Nemotron against the shared run

- The page compares your Nemotron run with the shared GPT-4 run, with pass@1 per oracle over the shared tasks and the denominator.
- The provenance line is filled: declared repository and revision, route, the provider and model the answers reported (a run with more than one is marked mixed), thinking, the sampling fields as sent and those not sent, the number of runs and of distinct answer sets.
- Terminal commands for every stage, and a status command that says what is complete, partial or missing.
- Export of a run in the exchange format of `HUMANEVAL.md`, section 7, and its import: a run made with one member's key reaches the others. Your store stays out of Git; commit an export only after the key scan of section 7, for example under `exports/`.

<details>
<summary>Check your reasoning</summary>

If your provenance line names the checkpoint NVIDIA Build served, check where that value comes from. A hosted provider's answer names a model, not a revision: a Hugging Face revision for a hosted model is a declaration, and your line must say so.

</details>

### 5. Menu: at least two of these

- A second Nemotron experiment of your own, on the same tasks, compared with the first: the card's sampling, another route, another prompt template or another `max_tokens`. Done when both runs are graded and side by side on the page, and your README says what changed and what it did to pass@1.
- A second sample set from EvalPlus's release v0.1.0, from `sources.toml` or another of the release: graded and compared with its published counts. Done when it is imported, graded with both oracles and on the page, and your README sets your counts beside the published ones and explains every difference.
- Tasks of your own: at least five, in a JSONL file of your own in HumanEval+'s shape: `task_id`, `prompt`, `entry_point`, a `canonical_solution` that continues the `prompt` (the echo joins the two), and one `test` your runner can run. Your runs name the file and its SHA-256 as their dataset. Grade the test as base; plus has none and lists the tasks as excluded. Done when the echo passes all of them and a Nemotron run of them is graded and shown beside the echo run. Does your pipeline work beyond HumanEval+?
- A Qwen model, such as Qwen3.6, through OpenRouter with a pinned endpoint, with credits of your own; thinking off, as for Nemotron. Qwen3.6's id there is `qwen/qwen3.6-35b-a3b`; the registry's `routing` holds the provider object that pins an endpoint, such as `{"order": ["coreweave/fp8"], "allow_fallbacks": false}` (an endpoint listed on 29 November 2026: check the model's endpoint list on the day, which OpenRouter's API gives without a key at `https://openrouter.ai/api/v1/models/<id>/endpoints`). Done when a run of at least 20 tasks is graded and beside your Nemotron run on the page, with the endpoint in its provenance.
- A deliberate repeat of your Nemotron run: a second run of the same identity that bypasses reuse, and "N run(s), M distinct answer set(s)" on the page. Done when the page shows both runs and the count, and your README says what the count means for one pass@1.
- **Check** on the page: the declared revision against today's commit and the weight files' hashes, from the Hugging Face API without a key, cached with a time stamp. The API answers at `https://huggingface.co/api/models/<repository>/revision/<revision>?blobs=true`: the commit as `sha`, and for each weight file its SHA-256 under `lfs`; with `main` as the revision, today's commit. Done when **Check** shows, for each side, today's commit, whether the weight files are the same, and the time of the answer.
- A verdict cache for identical code, with reused verdicts marked. Done when a second grading of the same code reuses its verdict, marked on the page or in your status command, and your README says when reuse is safe.
- Step 2 of the comparison rebuilt with your token viewer: the prompt after the chat template and a local token count beside the provider's, labelled as a reconstruction. Done when the page's step 2 shows both for at least one task. It needs a working token viewer, so it suits a group that keeps a member's.
- Token probabilities: can your route show how likely each generated token was, and which other tokens were likely in its place? Probe it once with `logprobs` and `top_logprobs`, and record in your README the day, the route, what you sent and what came back: values per token, nothing, or an error ([what you can access](https://github.com/L3GJ0N/engineering_agentic_ai_systems_hs_aalen/blob/main/token_lab/what_you_can_access.md), section 3). A key `"logprobs": null` proves nothing: both Nemotron routes sent it unasked on 29 November 2026. Then say in your README what such a view would take: a route that returns them, and at what cost; what your store, your export and your generation identity would have to hold; what the page would draw. For Nemotron, NVIDIA Build's reference lists no `logprobs` (18 October 2026), and on 29 November 2026 OpenRouter's free endpoint listed none, while three of its six paid endpoints listed both (the course repository's `what_you_can_access.md` counted three of four on 18 October). The shared run and the echo carry none. Done when your README holds the probe and what such a view would take. Building the view is optional: with credits of your own and an endpoint you pin, or with another model on a free route whose endpoint list shows `logprobs` on the day; a view-model field of your own shows on the page as JSON until you draw it.
- Reasoning: can you get at the model's reasoning? Run at least five tasks with thinking on, as an experiment of its own, and two of them again with a small `max_tokens`, as a second one; grade both and open them on the page, outside your comparisons. Find out how a user recognizes reasoning: where your route puts the text and where the other route does (`HUMANEVAL.md`, section 3, names both), what `usage` counts, and what the small `max_tokens` did. How would you notice reasoning if a route kept the text back, and how does a member who imports your run tell whether it thought? The page's step 3 shows the text and the field it came from: decide what it should show besides, and draw it or describe it. Done when both runs are stored, graded and on the page, and your README answers these questions and says what reasoning takes: the switch per route, `max_tokens`, timeouts, space in your store, and an extraction that never looks into it. Comparing pass@1 with thinking on and off is the extra.
- Another group's export of the same Nemotron experiment, imported: are the identities the same, and the answers? Done when it is imported and on the page, and your README says whether identities and answers matched, and why.

### 6. Extras

- `HumanEvalPlus-Mini` as a third oracle. It has no `test` field: the expected outputs come from the reference solution, compared with `atol`. Add it to `Oracle` in `humaneval/vocabulary.py` and regenerate the types: its scores and the page's step 4 show it at once, the task list only once you draw a third column.
- A stage started from the page as a process of its own, its progress read from the store.
- Thinking on and off as two experiments of the same model, on the same tasks, compared on the page.
- Can a model fool your runner? Write an answer that reads the expected values or writes a forged result, see what your runner reports, and say what would stop it.

## Where you choose

1. **Your route to Nemotron:** NVIDIA Build, or OpenRouter's free variant `nvidia/nemotron-3.5-lightning:free`. On 29 November 2026, NVIDIA Build stated up to 40 requests per minute and 10,000 per day; OpenRouter's free variants allowed 20 per minute and 50 per day without purchased credits. Both can change: read the current terms before a run, on NVIDIA Build's [model page](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) or in OpenRouter's [Limits](https://openrouter.ai/docs/api_reference/limits), and do not rely on any access staying free.
2. **Your Nemotron experiment:** the starter's greedy entry, or the model card's sampling (the card of the declared repository, [huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4); its values, and the day you read them, in your README), another prompt template, another `max_tokens`; thinking stays off.
3. **Your store's design**, with a reason.
4. **Your checkpoint key:** the Hugging Face commit or the weight files' SHA-256, with a reason; the menu item **Check** names the API that gives both.
5. **Which tasks you run:** at least 20, or all 164.
6. **Your HTTP client:** Requests or the OpenAI SDK, with automatic retries switched off; `HUMANEVAL.md`, section 3, says how for each.
7. **At least two items from the menu**, and any extras.
8. **A small research question** that you answer with your own tool in the presentation. From this list, or your own: Does plus change which model is ahead? Where do Nemotron and GPT-4 fail differently, and whose fault is it? Why do your counts for GPT-4 differ from EvalPlus's? How far does pass@1 move between greedy and the card's sampling? Is temperature 0 deterministic on your route? Does the same model answer the same on two routes? How many good answers of a model does the starter's extraction lose?

## What your runner does not protect

A child process with a time limit, a temporary folder and an environment without keys is the minimum, and it is what this exercise asks for. It does not stop the code it runs from reading or writing your files, from opening network connections, or, on Windows, from using all the memory there is. HumanEval+ answers are harmless in practice, which is why this is enough here; say plainly in your README what your runner does not protect. A container, as the instructor's evaluation tool uses, would add these protections, and costs a container runtime on every laptop. EvalPlus's own evaluator sets its time limits with Unix signals and does not run natively on Windows; that is one reason you write your own small runner.

## Coding agents: for hints only

As in the first exercise:

- Asking a coding agent or a chatbot for explanations, pointers to documentation or a hint is allowed. Letting it write the solution is not.
- Every prompt goes into `AI_USAGE.md` in your repository, when you send it.
- Editor AI suggestions stay off: the starter's workspace switches them off.
- Never put a key, an access token or a password into a prompt, the log or the repository.

## The presentation

Each group presents in class, in 10 minutes, from its own repository, live: the editor, the terminal and the page, not slides. Every member speaks. In this order:

1. **Run it from `HUMANEVAL.md`:** the back end, the comparison page, one terminal command.
2. **Show what works**, in the order of the steps above, with your base and plus counts for the shared run.
3. **Follow one click and one grading with breakpoints:** from the page through Vite and the sub-application into your comparison controller and the store read; and one grading command into your runner's child process.
4. **Show the AI-use log:** two or three prompts, and what you took from them.
5. **Answer your research question** with your tool.

## What your README holds

Your README's section for the comparison is the written record your presentation relies on. It holds, in the order of the steps:

1. **How to run it:** the back end, the page, and a pointer to your terminal commands, which you write with what each does in `HUMANEVAL.md`, section 2, where the presentation starts.
2. **What works**, step by step, and what does not yet.
3. **Step 1:** your store's design and how reuse and an interrupted call work.
4. **Step 2:** which task is left out of plus, and why; your extraction's versions and what each changed; your counts for the shared run beside EvalPlus's, with every difference explained.
5. **Step 3:** your route and your experiment; how a call deals with failures; any task that came back with reasoning, and why.
6. **Step 4:** how an export reaches the other members.
7. **Where MVC fits:** your comparison's model, controllers and views, as `HUMANEVAL.md`, section 1, divides them, and the one change in `humaneval/wiring.py` that put your controller behind the page.
8. **The four decisions** that `HUMANEVAL.md`, section 10, leaves open: identity, interruptions, oracles and extraction, pass@1.
9. **Your choices** with their reasons, as "Where you choose" lists them, the model card's values and the day you read them included if you chose them.
10. **What your runner does not protect.**
11. **Your menu items**, each with what its done line asks for.
12. **Your research question** and its answer.

The AI-use log stays in `AI_USAGE.md`.

## Samples

[samples/](samples/) shows one task, HumanEval/0, on its way to the tests. Use the files in your own tests: they need no network and no download.

- [humaneval_0_task.json](samples/humaneval_0_task.json): the task's `task_id`, `prompt`, `entry_point` and `canonical_solution`, as all three HumanEval+ files of release v0.1.10 hold them. Each file holds further fields, among them the tests: which file and which field hold which tests is yours to find out.
- [humaneval_0_answer_echo.json](samples/humaneval_0_answer_echo.json): the echo's answer to the task, as one record of `answers.jsonl` in the exchange format (`HUMANEVAL.md`, section 7). Its texts are real: the request that the template `humaneval-chat-v1` builds from the prompt, and the body that `echo_completion` returns. Only its time is an example.
- [humaneval_0_answer_made_up.json](samples/humaneval_0_answer_made_up.json): a made-up chat model's answer to the same task, in the same format: a first attempt that failed with HTTP 429, then an answer on the next call. Every value in it is invented; no model wrote it.
- [humaneval_0_answer_imported.json](samples/humaneval_0_answer_imported.json): an answer as your import records it from an archive of bare programs, such as the shared run: no request, no attempts, the program as its content, and `null` for everything the archive does not hold. Its program is made up, not EvalPlus's.

In the dataset's files and in `answers.jsonl`, each record is one line of JSON; the samples are spread over several lines for reading. The echo's and the made-up answer carry the same `prompt_sha256`, the SHA-256 of the UTF-8 bytes of the task's prompt: a value to check your own code against. The imported one has `null` there, because its archive did not record the prompt.

The starter's `extract_code` cuts the code out of an answer's `content`. Out of the echo's answer, that is the task's prompt followed by its reference solution:

```python
from typing import List


def has_close_elements(numbers: List[float], threshold: float) -> bool:
    """ Check if in given list of numbers, are any two numbers closer to each other than
    given threshold.
    >>> has_close_elements([1.0, 2.0, 3.0], 0.5)
    False
    >>> has_close_elements([1.0, 2.8, 3.0, 4.0, 5.0, 2.0], 0.3)
    True
    """


    sorted_numbers = sorted(numbers)
    for i in range(len(sorted_numbers) - 1):
        if sorted_numbers[i + 1] - sorted_numbers[i] < threshold:
            return True
    return False

```

Out of the made-up answer, it is the code between the fences, without the sentences around them:

```python
from typing import List


def has_close_elements(numbers: List[float], threshold: float) -> bool:
    for i, first in enumerate(numbers):
        for second in numbers[i + 1:]:
            if abs(first - second) < threshold:
                return True
    return False
```

Out of the imported answer, which has no backticks at all, the starter's second rule takes the whole content.

The tests call the function that `entry_point` names. With a correct extraction and runner, the echo's answer passes the base and the plus tests of HumanEval/0. What else your runner needs around the code to run it against the tests is part of step 2.

## Sources and licences

- HumanEval+ is published by EvalPlus under the Apache-2.0 licence, release v0.1.10 of [evalplus/humanevalplus_release](https://github.com/evalplus/humanevalplus_release/releases/tag/v0.1.10). It extends OpenAI's HumanEval, published under the MIT licence in [openai/human-eval](https://github.com/openai/human-eval).
- `samples/humaneval_0_task.json` holds four fields of HumanEval/0 from `HumanEvalPlus.jsonl.gz` of that release, Apache-2.0; the task itself comes from OpenAI's HumanEval, MIT. The echo's answer in `samples/` is built from that task by the starter's `echo.py`; the made-up and the imported answer are the course's own invention.
- The shared run and the further sample sets are EvalPlus's, from the release [v0.1.0](https://github.com/evalplus/evalplus/releases/tag/v0.1.0) of [evalplus/evalplus](https://github.com/evalplus/evalplus), Apache-2.0.
- Liu, Xia, Wang and Zhang, [Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models for Code Generation](https://arxiv.org/abs/2305.01210), NeurIPS 2023, introduces HumanEval+.
