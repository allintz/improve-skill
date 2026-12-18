---
name: improve-skill
description: Build and calibrate an automated judge, then use it to iteratively improve prompts, reusable AI skills, agents and workflows. Use when a skill feels unfinished, results vary, actions go wrong, a judge needs checking or the user wants to compare approaches. Use the domain skill for ordinary execution and one-off content reviews.
---

# Improve a skill

For prompt improvement, build an automated judge the user can trust. First improve the judge with human feedback. Then freeze the judge and let it drive repeated revisions of the working prompt. The user sets the standard and decides what to adopt. The assistant performs the intermediate trials. Keep the two prompts, their versions and their scores separate.

## 1. Understand the job

Read the request and available instructions first. Locate the version the user actually runs, including its trigger, helper scripts and tools. Check for a second copy before editing. If the target is unclear, ask which skill they mean.

For an open-ended improvement, start a short conversation. Ask **one concrete, open question at a time** and wait. Use what's already known. Adapt the next question to their answer.

- Start with the job. “When you reach for this skill, what are you hoping it will take care of?”
- For an existing skill, ask about one real use. “What did you still have to fix by hand?”
- If the skill is rough or has no examples, ask about the desired experience. “What would you hand it, and what would you want back?”
- Clarify the audience, what already works, which choices the person wants to keep and what the skill must leave alone, only where an answer changes the design.

If the user is unsure, use a concrete example from the task and offer a tentative interpretation in plain language. Don't make them design a scoring system. Respect a direct request for a specific edit, a plan, an independent run or a review of an existing judge. Resume an ongoing conversation at the unresolved decision.

### Trace one real use

Trace one example from the user's request through the actual inputs, handoffs, tools and result. Use existing work first. Reproduce safely if needed. Inspect the output or the destination itself. Separate what you observed from what you inferred.

Map the current experience alongside the desired one. Include who does what, where the user waits or intervenes and what counts as finished. If there is no working version, sketch a representative input and a first useful output. Label invented examples. See [examples of different starting points](references/discovery.md).

Show the first consequential gap and a success worth preserving. Distinguish a missing step, an unclear requirement, a failed tool, poor output, a delivery problem and a bad evaluation. Consider a simpler workflow, including removing a step. If several goals compete, recommend the first one to address and explain the tradeoff. Let the user correct the picture before investing in a large trial. For diagnosis only, stop with evidence and the next useful check.

## 2. Build the judge with the user

Turn the gap into concrete grading rules. Collect representative inputs, good results, bad results and difficult cases. Include an attractive answer with a consequential error and a good answer a strict rule might punish. Identify the right unit of judgment. For example, a single question cannot establish whether a course progresses well.

Write a runnable judge prompt with the audience, prior knowledge, evidence, scoring anchors, serious failures and uncertainty rules. Require a specific reason for every score. Separate factual checks from preferences. A good average cannot excuse a material error. If a learner sees the question first, record the first judgment before showing the answer.

Follow [the judge guide](references/judging.md#calibrate-with-the-user). Show the actual prompt and let the user change it. Review one example at a time. Hide the judge's scores and reasons until the user has given their own assessment. Discuss the most consequential difference. Preserve the user's original score, the judge's score, their explanations and the agreed outcome. Revise the judge first. Repeat with new examples until the user is satisfied or explicitly asks for independent work.

## 3. Check the judge and freeze the rules

Test against fresh human judgments, including a good case and a serious failure. Report which mistakes it missed, which good results it rejected, how far the scores differed and whether it gave the right reasons. A small pilot establishes limited evidence. Reuse a trusted judge only for a matching task. Keep three separate groups of cases.

- **Calibration** checks the judge against decisions settled with the user. Keep expected ratings private from all model roles.
- **Development** supplies repeated feedback to the prompt writer. Include old successes to protect.
- **Final test** stays out of the search. Reserve whole related groups together. Retire the examples after opening them.

Freeze the accepted judge prompt, model, evidence, checks, cases and decision rules. Record a time and call budget, how much improvement is meaningful, how much loss is tolerable and how long to continue without progress. Do not start unattended optimization until the user trusts the judge and the run is authorized. A changed judge starts a new evaluation with a rescored baseline.

## 4. Run the automated prompt loop

For a text prompt, prepare a private plan and use [the optimization runner](references/optimization.md). The agent handles setup and monitoring. Use the bundled offline demo to test the mechanics without model calls. Keep private plans and results outside the skill and its repository. If running in chat, use the same procedure with separate, fresh model contexts. State the actual execution method and any limits on unattended operation.

1. Preserve the original prompt. Run it on the development set and record outputs, independent scores, reasons and objective checks.
2. Give a separate editor the best prompt, development failures and the last rejected change. Ask for one targeted revision and a testable hypothesis. Keep control labels and final cases hidden.
3. Generate new outputs under matched conditions. Let the fixed judge score each without version names or other ratings. Repeat across the full development set, including protected examples. Check facts and hard constraints directly where possible.
4. Keep a challenger only if it achieves the agreed improvement without critical failures, unknowns or unacceptable losses. Preserve rejected trials. Repeat from the strongest qualifying prompt. Never rewrite the judge to rescue a candidate.
5. Stop at the agreed limits or a plateau. Pause for human review if the judge slips on control cases or the task changes. Save checkpoints, account for interrupted calls and report incomplete runs honestly. A normal rejected round does not require another user decision.

For an unfinished skill, prototype a complete path before comparing prompts. For a directly observable fault, inspect the actual result and use a deterministic check. For actions, use a mock destination and test a failure, retry and near miss. Use [the comparison guide](references/comparisons.md) for larger studies, simple alternatives, model and effort comparisons, masking and synthesis.

## 5. Verify on untouched tasks and decide

Freeze the finalist before using the reserved cases. Compare it with the original once under matched conditions. Show the strongest gain, worst regression, remaining uncertainty, resources used and recommended action. A development win alone is insufficient. If results conflict or are tied, keep the original pending stronger evidence. A further search needs fresh final cases.

For an authorized change, reconcile concurrent edits, apply only the agreed scope and keep a rollback copy. Validate the files and rerun a representative example against the active version. Check a case that should stay untouched. Distinguish a staged trial, an installed change and a published release. Publishing or other external actions require authorization.

Close with the decision, evidence, what actually changed, how to undo it and what to watch on the next real use. Keep the original and agreed judgments separate. Follow [the evidence and update rules](references/lessons.md) for transferable lessons. Keep private material, project-specific examples and disputed judgments in their project. Change reusable guidance only with authorization.
