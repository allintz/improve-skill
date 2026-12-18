# Improve a skill

Bring a skill that feels unfinished, a task you keep fixing by hand, or a result you don't trust. The first step is a conversation about what you want the skill to do for you.

> **Try saying**
>
> “Use $improve-skill to help me rethink my quiz writer. I spend more time fixing questions than I expected. Start by asking me about the skill.”

![Five stages. Talk through the job, trace a real use, choose how to check the result, test a change, and decide what to keep. A rough idea gets a prototype, an observable outcome gets a direct check, and a question of quality gets a human review.](docs/journey.svg)

**[Walk through an example](#the-journey)** &nbsp; · &nbsp; **[Try a practice round](#try-a-practice-round)** &nbsp; · &nbsp; **[Install the skill](#install-the-skill)**

## The journey

Imagine you have a skill that turns lesson plans into practice questions. You know something feels off, but you haven't decided what to change. Here's how a session could unfold.

### 01 &nbsp; Tell the skill about the job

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

**What you get** &nbsp; A short description of the job, the audience, what gets in your way and what should stay under your control. If you have only a rough idea, start with the next task you'd like to hand over.

### 02 &nbsp; Walk through one real use

The assistant follows the request through the version you actually run. It checks the inputs, instructions, tools and final result. You see where that experience diverges from the one you want.

| Moment | What happens today | What you wanted |
| --- | --- | --- |
| Start | You pick a lesson about choosing the fastest route. | Keep that choice with you. |
| Draft | The writer asks which route is “better.” One is cheaper and one is faster. | A beginner can tell which feature to compare. |
| Review | The explanation finally says speed matters. You rewrite the question. | You check the substance and move on. |

The first thing to check is whether the writer received the word *fastest*. If it disappeared during import, changing the writing instructions will miss the cause. If it reached the writer, ask where it disappeared from the question.

**Your decision** &nbsp; Does this describe the problem worth fixing first? For a diagnosis, you can stop here with the evidence and a recommended next check.

### 03 &nbsp; Choose how you'll know it works

The assistant proposes a test that fits the problem. Some skills need more than one kind of check.

| Starting point | What happens next | What counts as progress |
| --- | --- | --- |
| **A rough idea** | Sketch one complete interaction on a representative task. Compare it with asking directly. | You can see what the skill would take over, what it needs and what it would hand back. |
| **An observable failure** | Check the actual output, source or destination. For a tool, try a failure and a retry in a safe test setup. | The intended change happens once, and unrelated items stay untouched. |
| **A judgment about quality** | Look at examples together. If an AI reviewer will help, check its judgment before relying on it. | It identifies what matters to you and can explain why, including when an example is already good. |

#### How the review works

A *judge* is an AI reviewer following written instructions. The assistant shows you the exact instructions, assumptions about the audience and what differs between reviewers. You can change the prompt before any new scoring.

1. **Read one example.** In the quiz, see the question first, then its answer and explanation. Rate the parts you can judge. Add a note or skip an uncertain check.
2. **Reveal the scores.** Compare your ratings with the judges' independent ratings. Select a row to see their reasons and comment on the difference.
3. **Talk through the biggest disagreement.** Did the judge catch the same issue? Check facts against evidence. Keep your initial scores separate from the judgment you reach together.
4. **Check the judge again.** If you revise its rules, try a new ambiguous question and a question that already names the priority clearly. Move on when you're satisfied, one example at a time.

> **Why compare reasons?** Two reviewers could give the same low score. One noticed the missing priority. The other disliked the word “route.” Only one caught the issue you wanted fixed.

Two runs of one model can show whether it gives consistent answers. They can share a blind spot. The assistant tells you when reviewers share a model or prompt.

### 04 &nbsp; Try a change without losing the original

Suppose the writer received the lesson goal and then dropped it. The assistant tries one change in a separate copy.

| | Example |
| --- | --- |
| **Original** | Route A takes 12 minutes and costs &#36;4. Route B takes 20 minutes and costs &#36;2. Which route is better? |
| **Proposed rule** | When options involve a tradeoff, state what the traveler is trying to achieve before asking for a choice. |
| **Trial revision** | You want the shortest trip. Route A takes 12 minutes and costs &#36;4. Route B takes 20 minutes and costs &#36;2. Which route should you take? |

Before running the trial, agree on what would count as a failure. Here, the question should give the learner a goal without giving away the answer.

- **Retry the original case.** Did the change fix the problem you saw?
- **Try a fresh case.** Does it help when a shopper weighs price against durability?
- **Protect a success.** Does it leave a clear question alone? Can a learner still practice identifying an unstated goal when that is the lesson itself?

The assistant compares the current version with the revision and a simple alternative under similar conditions. It reports failures, tradeoffs and missing evidence. These examples illustrate a test plan. A real session uses actual results.

### 05 &nbsp; Decide what to keep and verify it

| What you learn | What the assistant recommends |
| --- | --- |
| The revision helps on fresh examples and preserves good results. | Adopt the smallest change that explains the improvement. |
| It fixes the example but spoils a different kind of lesson. | Narrow the rule or keep the original. |
| The evidence is mixed. | Show the strongest counterexample and name one more useful test, or leave the decision open. |

If you ask for the change, the assistant keeps a way back, applies it to the active copy and checks it on a representative task and a case that should stay untouched. It distinguishes a trial, an installed change and a public release. Publication requires your permission.

**What you leave with** &nbsp; A clear decision, a before-and-after example, what was tested, what remains uncertain, how to undo an adopted change and what to watch for on the next real use. Private examples and personal feedback stay with your project.

## Try a practice round

[Open the practice file](docs/practice.html) and choose **Download raw file** on GitHub. Open the downloaded file in a browser. Swipe left or right, or tap an exact score. Review your notes before revealing the comparison.

This is a fictional example of the review in step 3. The two sample reviews are prewritten. The file makes no AI requests and keeps your practice notes in the browser tab.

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
