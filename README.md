# Improve a skill

Build an automated judge you trust, then let it test and improve a prompt for hours. You decide what good work looks like, review one example at a time and set the limits. The skill handles the repeated trials and brings back a candidate for you to inspect.

> “Use $improve-skill to help me improve my quiz writer. Start by asking me about the skill. I want to check the judge together before it starts changing the prompt.”

![Five stages. Describe the job, teach the judge, test its decisions, run repeated trials with a fixed judge, and compare the strongest prompt with the original on untouched tasks.](docs/journey.svg)

**[Walk through an example](#the-journey)** &nbsp; · &nbsp; **[Try the review](#try-a-practice-round)** &nbsp; · &nbsp; **[Run the offline demo](#try-the-automated-loop)** &nbsp; · &nbsp; **[Install](#install-the-skill)**

## The journey

### 01 &nbsp; Start with the job

The assistant reads the instructions and uses what you already shared. Then it asks one question, listens, and chooses the next question based on your answer.

> **Assistant** &nbsp; When you reach for your quiz writer, what are you hoping it takes off your plate?
>
> **You** &nbsp; I want a first draft I can review quickly.
>
> **Assistant** &nbsp; What slowed you down last time?
>
> **You** &nbsp; I had to rewrite questions that made sense only after I read the answers.
>
> **Assistant** &nbsp; What part do you want to keep doing yourself?
>
> **You** &nbsp; Picking the concepts. I want it to handle the wording.

The assistant traces a real request from the lesson plan to the learner’s screen. One exercise asks which route is “better.” One route is cheaper and the other is faster. The explanation finally tells you that speed matters.

Did the writer receive the goal *choose the fastest route*? If it disappeared during import, fix the import and check the result. Suppose the goal reached the writer and was lost in the wording. That's a good place to test a prompt change.

### 02 &nbsp; Teach the judge what matters

A *judge* is an AI reviewer following written instructions. The assistant shows you the exact instructions, assumptions about the audience and what differs between reviewers. You can change the prompt before any new scoring.

1. **Read one example.** In the quiz, see the question first, then its answer and explanation. Rate the parts you can judge from 0 to 10. Higher is better. Add a note or skip an uncertain check.
2. **Reveal the scores.** Compare your ratings with the judges' independent ratings. Select a row to see their reasons and comment on the difference.
3. **Talk through the biggest disagreement.** Did the judge catch the same issue? Check facts against evidence. Keep your initial scores separate from the judgment you reach together.
4. **Check the judge again.** If you revise its rules, try a new ambiguous question and a question that already names the priority clearly. Move on when you're satisfied, one example at a time.

> **Why compare reasons?** Two reviewers could give the same low score. One noticed the missing priority. The other disliked the word “route.” Only one caught the issue you wanted fixed.

Two runs of one model can show whether it gives consistent answers. They can share a blind spot. The assistant tells you when reviewers share a model or prompt.

### 03 &nbsp; Test the judge and lock its rules

Try fresh examples and check the judge against decisions you’ve made. Include a clear question, an ambiguous one, a polished factual mistake and a case where the evidence is missing. Look at missed errors, false alarms, score differences and the reasons. A judge that gives reassuring numbers for the wrong reasons needs more work.

Keep three sets of examples separate.

| Set | Who sees it | What it tells you |
| --- | --- | --- |
| Judge checks | You and the judge. The judge never sees your scores. | Can it catch a serious error and recognize a good result? |
| Practice tasks | The writer, judge and prompt editor each see the parts they need. | Which changes help across different inputs? |
| Final test | Only the writer and judge, after the search ends. You see the results. | Does the improvement carry over to new tasks? |

**You decide when to trust the judge.** Once you approve it, the rules, models and test cases stay fixed for this run. If a rule changes, check the new judge and score the original prompt again.

### 04 &nbsp; Run the automated loop

> “Try up to 30 revisions over four hours, with a maximum of 300 model calls. Stop after three rounds without improvement. Show me the best prompt and the biggest thing it made worse.”

The runner first scores the original prompt. Then it repeats the following steps without asking you to approve every draft.

1. **Generate and judge.** Run the strongest prompt on the practice tasks. Score the results without revealing which prompt produced them. Save the ratings, reasons and examples.
2. **Revise.** Give a separate editor the current prompt, its results and the last rejected change. Ask for one change and a prediction about what it will fix.
3. **Retest.** Run the new prompt on the same tasks. Keep it only if the gain is large enough, the good cases hold up and every critical check passes. A factual error can veto a higher average.
4. **Repeat or stop.** Continue from the best qualifying prompt. Save progress after each call. Stop for review if the judge starts missing known cases. Stop the search when progress stalls or a limit is reached.

| | Example |
| --- | --- |
| **Original** | Route A takes 12 minutes and costs &#36;4. Route B takes 20 minutes and costs &#36;2. Which route is better? |
| **Proposed rule** | When options involve a tradeoff, state what the traveler is trying to achieve before asking for a choice. |
| **Trial revision** | You want the shortest trip. Route A takes 12 minutes and costs &#36;4. Route B takes 20 minutes and costs &#36;2. Which route should you take? |

A rule to *always* state the goal might spoil exercises where spotting missing information is the point. Include one such exercise in the practice set. The editor can use a rejected trial to propose a narrower rule.

### 05 &nbsp; Verify on untouched tasks

Freeze the strongest candidate and compare it with the original on the reserved tasks. Does the change also help when a shopper weighs price against durability? Inspect the best gain, worst loss and any uncertain facts. A tie, a failed check or an unfinished comparison leaves the original in place.

**You decide what to keep.** The runner saves a candidate and its history. It never replaces the active prompt. If you choose to adopt a change, the assistant keeps a way back and checks the installed version. Publishing requires your permission.

## Try a practice round

[Open the practice file](docs/practice.html) and choose **Download raw file** on GitHub. Open the downloaded file in a browser. Swipe left or right, or tap an exact score. Review your notes before revealing the comparison.

This is a fictional example of the review in step 2. The two sample reviews are prewritten. The file makes no AI requests and keeps your practice notes in the browser tab.

## Try the automated loop

From the skill directory on macOS or Linux with Python 3.10 or later, run the following command with a new destination folder.

```sh
python3 -B scripts/optimize.py demo ../handoff-demo
```

This scripted demo uses no model calls. It tries a change that labels every task unassigned, rejects it because it erases a real owner, then keeps a narrower rule. Three ties end the search. The runner tests the winner on fresh tasks.

For a live trial, follow the [run guide](references/optimization.md). It covers the [example plan](examples/plan.json), judge review, time and call limits, pausing and resuming. The runner uses a signed-in Codex CLI and runs while the process and computer stay active. Calls consume quota and may incur charges. Keep private plans, examples and results outside the repository.

## Install the skill

If you use Codex and don't already have an `improve-skill` folder, run these commands in a terminal.

```sh
mkdir -p "$HOME/.codex/skills"
git clone https://github.com/allintz/improve-skill.git "$HOME/.codex/skills/improve-skill"
```

Start a new session and ask **“Use $improve-skill to help me improve …”** You can bring a rough idea, a working skill or an existing judge. Ask for a plan only, a quick diagnosis or an independent run if that's all you need.

## Inside the skill

| File | When you'd use it |
| --- | --- |
| [Skill instructions](SKILL.md) | Follow the whole workflow. |
| [Discovery examples](references/discovery.md) | Work out what a rough skill should do or trace a failure. |
| [Judge guide](references/judging.md) | Review the prompt and resolve disagreements one example at a time. |
| [Comparison guide](references/comparisons.md) | Choose a fair comparison, protect fresh examples and interpret mixed results. |
| [Working lessons](references/lessons.md) | Decide when an observation is worth keeping. |
| [Optional Python helper](scripts/casepack.py) | Make shuffled, neutrally named copies of text answers. Keep the private key separate and check the text for identifying details. |
| [Automated trials](scripts/optimize.py) | Check a judge, run a bounded prompt search and save the final comparison. |
| [Offline tests](tests/test_optimize.py) | Run `python3 -B -m unittest discover -s tests` to check the runner. |
