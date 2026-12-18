# Fair comparisons

## Design for the question

Pick the smallest comparison capable of changing the decision. Start from existing outputs if they answer it. When authoring trial instructions keep test inputs separate from answers and evaluation materials.

| Decision | Hold fixed | Vary | Watch for |
|---|---|---|---|
| Does this instruction help? | Case, job, tools, model, effort and answer allowance | One instruction at a time | Several edits together establish only the effect of the package |
| Should we use another model or more effort? | Exact task, input and allowed tools | Model or effort, with fresh repeats | Provider effort labels, timing and output length are different measurements |
| Does context help judges? | Same masked answers and sources | Independent judgment vs a domain briefing | Higher agreement can reflect a shared bias |
| Is synthesis worth it? | Same editor, task, evidence access and final length | Whether the editor sees prior answers after reading the source | Added reading time, a better editor or a changed assignment can account for gains |
| Does a tool workflow work? | Starting state and permitted actions | Skill, failure condition or retry | A plausible completion message can hide a wrong state |

Include a plain, goal-matched request. For a longer prompt, consider removing one suspected distraction. To test model diversity separately from prompt diversity, compare repeated reads, varied models with the same prompt, and varied prompts with the same model. Rotate assignments. Keep a repeated baseline to expose random variation when resources allow.

## Keep examples honest

A failure used to design an instruction is a regression case. Test it again to see if the fix works. For a claim of transfer, freeze candidates before evaluating unseen cases, ideally drawn from different kinds of tasks. Hold out related versions and near duplicates together. Include one case where the feared failure is prevented or no action is right. Once a case shapes the candidate, retire it from the untouched set. If data are scarce, report this limit.

For a substantial trial, a compact record might contain

- case and source version or hash, group, development or holdout status, target decision and unacceptable failure
- prompt and skill snapshots, wrapper, model, effort, tools, permissions, input and output limits, run ID and repeat
- result, error or refusal, truncation, measured resource use, actual side effects, reader burden and verification
- masked ballot, judgments, human corrections, decision, unresolved counterexample and rollback artifact

Keep stopped or incomplete trials visible. Distinguish duplicate files from independent identical responses. Avoid inferring settings from quality or prose.

## Blind where useful

Use fresh contexts for independent generation. Give each judge an independent randomized order and access only to the permitted evidence. With local UTF-8 .md or .txt copies, run `python3 scripts/casepack.py NEW_DIRECTORY FILE1 FILE2 ...` relative to this skill. Use a fresh private directory for each judge. Provide only reader/ copies and separate source materials. Keep private-key.json outside the judge's accessible inputs. The helper preserves bytes. Remove identifying headers on working copies first, check for leaks, and retain originals separately. A shared accessible workspace provides procedural blinding only.

## Interpret results

Use the case as the unit of comparison for transfer. Two answers per condition and seven judges yield 28 pairwise preferences on just four generated answers. Those are correlated observations on one case. Report the number of cases alongside any totals. Compare within the same task and source. Treat close calls and grading ceilings honestly.

For a split panel, show what changes under equal weight per judge, equal weight per model family or evaluator group, and direct pairwise preference. A choice of aggregation can change the winner. Never convert rank differences into percent improvement. For forecasts, expose assumed baseline, missed issues recovered, valid issues lost and serious errors introduced. Separate observation from extrapolation.

## Check the editor

Have the editor read the primary evidence first. Supply responses as hypotheses, hide vote counts, preserve supported minority findings and actively seek an omission shared by all inputs. Track each high-impact finding from source to output. Mark retained, narrowed, omitted, defeated or newly discovered. Check newly introduced claims directly. Compare the final deliverable with a fresh single read and the best practical baseline at similar reading cost. An editor can improve on the union by finding a new problem or lose value by dropping an important one.
