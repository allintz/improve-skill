---
name: improve-skill
description: Help a user understand, redesign, test or improve a reusable AI skill, prompt, agent or workflow. Use when a skill feels unfinished, results vary, actions go wrong, a judge needs checking or the user wants to compare approaches. Use the domain skill for ordinary execution and one-off content reviews.
---

# Improve a skill

Start by understanding what the skill is for. Help the user decide what should change, then gather the smallest amount of evidence that could change that decision. Keep the user involved where their judgment matters. Do the inspection, preparation and testing yourself when authorized.

## 1. Ask about the skill

Read the request and available instructions first. Locate the version the user actually runs, including its trigger, helper scripts and tools. Check for a second copy before editing. If the target is unclear, ask which skill they mean.

For an open-ended improvement, start a short conversation. Ask **one concrete, open question at a time** and wait. Use what's already known. Adapt the next question to their answer.

- Start with the job. “When you reach for this skill, what are you hoping it will take care of?”
- For an existing skill, ask about one real use. “What did you still have to fix by hand?”
- If the skill is rough or has no examples, ask about the desired experience. “What would you hand it, and what would you want back?”
- Clarify the audience, what already works, which choices the person wants to keep and what the skill must leave alone, only where an answer changes the design.

If the user is unsure, use a concrete example from the task and offer a tentative interpretation in plain language. Don't make them design a scoring system. Respect a direct request for a specific edit, a plan, an independent run or a review of an existing judge. Resume an ongoing conversation at the unresolved decision.

## 2. Walk through the current and ideal experience

Trace one example from the user's request through the actual inputs, handoffs, tools and result. Use existing work first. Reproduce safely if needed. Inspect the output or the destination itself. Separate what you observed from what you inferred.

Map the current experience alongside the desired one. Include who does what, where the user waits or intervenes and what counts as finished. If there is no working version, sketch a representative input and a first useful output. Label invented examples. See [examples of different starting points](references/discovery.md).

Show the first consequential gap and a success worth preserving. Distinguish a missing step, an unclear requirement, a failed tool, poor output, a delivery problem and a bad evaluation. Consider a simpler workflow, including removing a step. If several goals compete, recommend the first one to address and explain the tradeoff. Let the user correct the picture before investing in a large trial. For diagnosis only, stop with evidence and the next useful check.

## 3. Choose how to tell whether it improved

State the proposed outcome, one unacceptable regression and what would change your recommendation. Match the check to the job.

- **Unfinished workflow.** Prototype the smallest complete path. Compare against the current draft or a plain request. Treat the result as provisional until tested on real uses.
- **Observable behavior.** Check the actual result, facts, format or state directly. For actions, use a mock destination when appropriate. Test a normal case, a near miss, a failure and a retry. Inspect unintended changes too.
- **Quality or taste.** Use the user's own judgment where practical. If a judge will guide the decision, [review the judge with the user](references/judging.md#calibrate-with-the-user) before relying on it. Show the exact prompt, flag assumptions, explain how the judges differ and invite edits. Take one example at a time. Collect the user's ratings before revealing the judges' scores and reasons. Resolve consequential differences together. Recheck the judge on fresh cases before using it to rank versions or tune the generator. Reuse matching calibration or respect an explicit request to proceed independently.

Combine checks when needed. A good score cannot override an observed error. Judge the right unit, such as a set of lessons for progression or repeated runs for reliability.

## 4. Try a change in isolation

Keep a snapshot of the original. Form a specific hypothesis about where a change will help and where it might hurt. Try a working alternative in a separate copy before replacing a default. Use a broader redesign when the workflow itself is missing a step. Keep unrelated changes out of the comparison.

Compare against the active version and the simplest credible alternative under comparable conditions. Test the original problem, a new case that did not shape the fix and a case that should stay good. When evidence is scarce, report the limit. Keep unsuccessful attempts visible. If an issue persists, revisit the diagnosis before adding more rules.

Use [the comparison guide](references/comparisons.md) for larger trials, hiding version identities, comparing models or effort, evaluating synthesis, and keeping a record of inputs, settings, costs and outcomes. Protect private examples and results. If identifying the best answer could bias the review, have fresh reviewers judge anonymized outputs before revealing the versions.

## 5. Decide, apply and verify

Show the most informative before-and-after example. Explain what improved, what got worse, what stayed the same and what remains uncertain. Recommend adopting the change, narrowing it, running a specific additional test or keeping the original. Include the strongest counterexample. Do not force a winner.

For an authorized change, reconcile concurrent edits, apply only the agreed scope and keep a rollback copy. Validate the files and rerun a representative example against the active version. Check a case that should stay untouched. Distinguish a staged trial, an installed change and a published release. Publishing or other external actions require authorization.

Close with the decision, evidence, what actually changed, how to undo it and what to watch on the next real use. Keep the original and agreed judgments separate. Follow [the evidence and update rules](references/lessons.md) for transferable lessons. Keep private material, project-specific examples and disputed judgments in their project. Change reusable guidance only with authorization.
