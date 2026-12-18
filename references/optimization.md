# Automated prompt improvement

Use this for a recurring text generation task after discussing the user's standard. The assistant prepares the experiment. The user should be able to say “Use this judge for up to four hours, then show me the best candidate and the strongest reason to keep the original.”

## What runs

[The runner](../scripts/optimize.py) drives separate generate, judge and revise calls through [the Codex CLI adapter](../scripts/model_calls.py). It runs sequentially in the foreground on macOS or Linux with Python 3.10 or newer. A live run requires a signed-in Codex CLI with access to the selected models and the flags in the adapter. Model use consumes quota and may incur charges. The offline demo has no model dependency.

The runner proposes changes to text prompts. It never edits the active skill, publishes a result or schedules future work. Use a separate test environment for tools, deployments, file changes or other actions. Keep the computer awake and the process running for a long trial. A terminal closing or the computer sleeping can interrupt work.

### Try the mechanics offline

Run these commands from the skill directory. Use an existing private parent directory outside the repository and a new name for each trial.

```sh
python3 -B scripts/optimize.py demo ../handoff-demo
python3 -B scripts/optimize.py status ../handoff-demo
```

[The scripted example](../scripts/demo_model.py) tries labeling every handoff unassigned. This fixes a missing label but removes a real owner, so the runner rejects the change. A narrower rule wins. Three ties stop the search. The numbers exercise the code and say nothing about a real model's quality.

## Set up a real run

1. Copy [the example plan](../examples/plan.json) to a private directory. Replace the example prompts, cases and all three model identifiers. Pin the models and keep the surrounding CLI settings stable. A shared model across roles can share blind spots.
2. Put the original generation prompt in `prompt`. Supply the evaluation rules in `rubric` and a list of `criteria`. Each rating is an integer from 0 to 10 with a reason, or null for insufficient evidence. Specify which errors disqualify a result. Rates of these errors matter separately from scores.
3. Each case needs a unique `id`, a related-case `group`, an `input` for the writer, and `evidence` for the judge. Use only inputs appropriate for the configured provider. In the calibration group, add fixed outputs and agreed values for `expected` and `blocked`. Include acceptable work and a serious error. For a skipped human rating, resolve it against evidence or use a different control. A null target specifically tests whether the judge should abstain.
4. Keep related tasks in the same split. Use `development` for repeated trials and `holdout` for one final comparison. The runner rejects shared group names and identical normalized inputs across splits. Inspect near duplicates yourself. Optional `required` and `forbidden` lists apply case-sensitive literal checks to generated text. Use these for exact constraints only.
5. Set the budget and decision rules before inspecting results. Keep the original plan and the production copy separate. For a large run, test a small separate pilot first with its own final cases. Estimate elapsed time and quota from real calls.

### Score a question before revealing its answer

For structured outputs, optionally add a `first_pass` object at the top of the plan. Give every case a separate `context` string containing only the intended reader's background. The writer must return a JSON object with the listed fields. Each visible field must contain plain text or a list of strings. Remove answer markers and keep the answer key in a separate field. Calibration outputs must be strings containing the same JSON shape.

```json
{
  "criteria": ["clarity", "teaching"],
  "first_pass": {
    "fields": ["question", "choices"],
    "criteria": ["clarity"],
    "rubric": "Judge what a beginner can understand before seeing the answer. Name any missing context."
  },
  "rubric": "Judge teaching. Does the explanation tell the learner why the answer follows? Block a contradiction of the supplied evidence."
}
```

The first call gets the context and only the selected fields. The next call gets the full output, input and evidence and scores the remaining criteria. The first scores are already recorded. Check that the selected fields cannot reveal a key or hint. A missing field or invalid JSON disqualifies the output.

## Review and authorize

```sh
python3 -B scripts/optimize.py init ../my-plan.json ../trial
```

Initialization makes no model calls. It creates a private directory with the original prompt, frozen plan, run ID and `judge.json`. Show the fixed instructions and the applicable rubrics to the user. To revise them, edit the source plan and initialize a new trial. Editing the displayed brief invalidates the run. The [adapter](../scripts/model_calls.py) appends only the rubric, criterion names, case input, evidence and output as JSON for each judgment. It starts a fresh, ephemeral read-only CLI process in a temporary directory for each call and disables common tools. Use a trusted CLI configuration. Local hooks, custom tools and server-side model changes can affect isolation or reproducibility.

After the user has reviewed the instructions, run the calibration checks.

```sh
python3 -B scripts/optimize.py calibrate ../trial
```

The status report counts missed serious mistakes, false alarms, abstentions and the mean absolute gap for numeric pairs. Inspect `initial-controls.json` with the user, one example at a time. Compare scores and reasons, including false alarms, missed blockers and uncertainty. The program requires the expected blocker status, scores within tolerance and matching abstentions. If a check fails, preserve the run, repair the evaluation and start a new directory. If it passes, wait for the user's trust decision. A pass alone never starts the search.

Only after approval, use the printed run ID in place of `RUN_ID`.

```sh
python3 -B scripts/optimize.py run ../trial --trust RUN_ID
```

The ID identifies the frozen run. The assistant is responsible for obtaining permission. Changing the plan or runner code invalidates the run. Keep the original tool version available if you need to resume after an update.

## Limits and decisions

An optional top-level `limits` object overrides the following defaults.

| Key | Default | Meaning |
| --- | ---: | --- |
| `minutes` | 120 | Active time across calibration and search. Waiting for user approval is excluded. |
| `calls` | 300 | Maximum attempted model invocations, including failed calls and final tests. This is not a dollar or token cap. |
| `timeout` | 180 | Seconds allowed for one model call, also limited by remaining time. |
| `rounds` | 12 | Maximum proposed revisions. |
| `patience` | 3 | Stop after this many consecutive rounds without an accepted revision. |
| `repeats` | 2 | Independent generations per case for each tested prompt. |
| `tolerance` | 1 | Maximum absolute score difference for each control criterion. |
| `min_gain` | 0.25 | Required mean gain on the 0–10 scale. |
| `max_drop` | 1 | Largest allowed fall for any case and criterion, relative to both the original and current best. |

The runner rechecks the controls before each revision and before the final test. It saves the baseline and reuses completed measurements during development. Only development feedback goes to the editor. One candidate gets a new full set of generations each round. It needs a higher mean across equally weighted cases and criteria, no excessive drop, no unknown ratings, and no blocked output on any repeat. The score alone cannot detect every shortcut. Inspect the actual wording, evidence and worst regression.

Before another round, the runner reserves calls for the final comparison and estimates the time needed from the mean duration so far plus a 25% margin. A slowdown can still interrupt verification. The runner checks the remaining time before each call. It compares the frozen finalist against the original on untouched tasks with fresh generations. A rejection, lack of improvement or incomplete comparison gives no new recommendation. Never optimize further on opened final examples. Start with different reserved examples next time.

## Monitor, pause and recover

From a second terminal, use the following commands as needed.

```sh
python3 -B scripts/optimize.py status ../trial
python3 -B scripts/optimize.py pause ../trial
python3 -B scripts/optimize.py resume ../trial
```

Pause takes effect before the next uncached model call. Resume after the worker exits. A directory lock prevents two workers from updating the same trial. Completed requests are cached. A call interrupted before saving may run again and counts against the budget. A hard interruption conservatively charges the outstanding timeout. A failed control requires a new calibration. Exhausted or completed runs cannot resume.

- `state.json` tracks approval, time, attempts, accepted and rejected revisions and the final decision.
- `best.txt` is the development leader. Inspect the final verdict before using it. `original.txt` preserves the starting prompt.
- `round-*.json`, `final-*.json` and `calls/` contain private outputs, reasons and inputs. Keep them out of version control.

The judge measures performance on this test design. It cannot establish a human learning outcome or guarantee that a prompt transfers to a different task.
