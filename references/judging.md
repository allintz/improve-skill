# Evaluate the result and the evaluator

## Calibrate with the user

### Ask first

Read the request and any relevant task context. Ask only about missing choices that would affect the judgment. Start with the most important one, then adapt to the reply. Useful questions include “What should a good result help someone do?”, “Who will use it and what can they already assume?” and “What mistake would make you reject an otherwise good result?” Ask one at a time. When the user has already answered these, summarize the working assumptions. Identify what the user wants to rate and what requires independent verification.

### Review the prompt

Show the exact instructions the judges will receive, including the audience, context, criteria, scale, evidence rules and response format. Keep the prompt readable and keep example answers, scores and hints out of it. For a long prompt, show the key rules inline and provide the complete text. Flag inferred or conflicting assumptions. Say which judges share a model, prompt or evidence and what actually varies. Repeated runs of one model test consistency.

Invite edits and wait for the user to proceed before running a new judge. Respect an explicit request for independent execution. Preserve the prompt used with each set of scores. If the user revises the prompt, keep old judgments labeled separately. Ask the judges for a short, concrete justification for each score, including high scores, and a source or uncertainty for factual claims.

### Compare one example at a time

1. Pick one real example. Give each judge the same relevant material as the user. Record independent scores and reasons without exposing the user's ratings or other verdicts. Keep those results hidden from the user.
2. Show the example in the order someone would encounter it. Collect the user's own scores and notes first. Leave skipped checks blank. Offer an interactive comparison when useful, with clear score direction, optional notes, a way to revise and an explicit reveal. When the user prefers swiping, show one rating at a time. Preview the value as they drag, allow a precise score by tap or keyboard, and support undo. Use labels as well as colors to show which judge scored higher or lower. A plain chat turn works too.
3. Reveal the original scores side by side with differences from the user's ratings and a brief justification from each judge. Identify any later explanations. Keep original notes visible and let the user comment on each difference separately. Check whether the judge noticed the same issue even when the numbers match. Verify disputed claims against sources.
4. Discuss the most consequential disagreement. Ask what judgment seems right. Wait for the user's decision or an explicit move to the next case. A side question leaves this case open. Keep the original scores, later comments, unresolved points and agreed changes separate.
5. If a difference exposes a bad rule, revise the evaluator first. Try a fresh case where the change should matter and a similar case where it should not, still one at a time. Cases used for tuning no longer count as independent tests. Agreement on one example does not establish reliability. Hold off on using the judge to change the target skill until the user is satisfied or asks to proceed independently.

## Turn a disagreement into a test

Record the disputed words or action and why they mattered to the user. Separate a missing fact from an unclear rule or a different preference. Keep the original verdict visible. Change the judge only if a general distinction follows. Write down a good example the new rule could wrongly penalize. Do not put the user's exact rating or the correct answer for a control into the judge prompt.

For a fresh set, compare each criterion against agreed ratings. Count missed serious errors, false alarms on acceptable work, abstentions and score differences. Check that the judge can rank a useful revision over a polished but faulty one. Repeat an identical input to estimate inconsistency. Explain the number and variety of cases and let the user inspect the reasons. A numeric pass alone cannot establish trust.

For example, a judge may reward a clear explanation that silently supplies information missing from a question. Check what the reader could infer before the explanation. Protect a question whose purpose is to identify missing information. Grade the quality of the question separately from the quality of the explanation.

After approval, keep the rubric fixed while [the prompt search](optimization.md) runs. If the judge fails a known case or starts rewarding shortcuts, stop. Discuss one disputed result, preserve the interrupted run and recalibrate before resuming optimization under a new plan.

## Before reading candidate answers

Define the task in terms of a real decision, the reference material, a good outcome, a consequential omission and a damaging false alarm. For a judge who needs context, describe the domain objective, relevant actors and incentives, time horizons, credible mechanisms, counterfactuals, trade-offs, evidence standards and limits. Keep candidate wording, model names, favorite conclusions and case answers out. Preserve an independent read with less context if shared assumptions may dominate. More context is a hypothesis to test.

For each case, have a reader examine primary evidence first and record the most important outcomes, constraints and reasons to refrain. Accept a new well-supported finding even if nobody anticipated it. Separate facts that an expert can verify from priorities the intended user must choose.

## Reusable instructions for an independent reviewer

> Read the source and record your leading concerns or expected outcomes before opening the anonymous answers. Treat the answers as evidence to check. What decision could each answer change? Find the strongest support and the strongest counterevidence for each important claim. Identify important omissions, including something every answer may miss. Allow defensible alternatives to your starting view. Explain the decisive difference in close comparisons. Judge only the requested objective and the cost of meaningful mistakes. Give evidence before revealing preferences. Do not infer the author's identity.

If testing actual actions, substitute expected state, observed state, authorization and recovery for claims where appropriate.

## Score the right unit

For discovery tasks, separate a **finding** from a **report**. A report can supply the best insight and still be a weak overall review.

1. Extract distinct findings from all answers and independent reads. Group by mechanism, consequence and condition that would defeat the claim. Merge restatements. Preserve differences that would change action. Keep frequency and provenance hidden during adjudication, then restore the mapping.
2. For each finding record evidence and location, limiting evidence, assumptions, consequence if missed, and status such as supported, conditional, contradicted or unresolved. An exact quote establishes the words, not the inference. Check the surrounding context. Mark partial mentions separately from explained mechanisms.
3. Use confirmed findings to compare how many high-impact issues are found, which top issue is missed, what each answer uniquely contributes, and serious false positives. Keep conditional claims separate. The combined set is provisional. A group can miss the same issue. Avoid calling this true recall.
4. At report level distinguish quality of the most important insight, breadth, accuracy, causal explanation, prioritization and usefulness for the intended reader. Choose the relevant subset. Give a reason and anchor each grade to the same standard across cases. Preserve material errors separately. Do not choose weights after seeing who wins.

For a disputed claim, ask two separate questions. Is it safe to repeat as written? Would its strongest supported version warrant a scarce investigation slot? Ask what it would displace and allow “already a priority.” A negative answer can mean the wording fails, the underlying issue is low value, or the team already knows it. When the distinction could change action, compare a judge’s report-level rationale with its later verdict on the same claim. Keep the original decisions visible.

If both an ordering and absolute grades matter, freeze the first judgment before the second. State whether a second pass reused the same judge. Retain disagreement instead of hiding it inside an average.

## Check the judges

For contentious comparisons, use a source-checked correct example, a matched answer with a consequential error, and a case where restraint is right. Keep intentional errors isolated and remove the controls from the actual results. Detecting a planted mistake tests one ability. It does not validate prioritization or completeness.

Compare a few important disputed findings with independent human judgments where available. Ask what would change a real decision and which overstatement would mislead. Distinguish conflicts about facts, assumptions, importance and taste. If a briefing merely increases agreement, the case for using it is still open. Escalate material uncertainty to the relevant human owner and report what could not be verified.
