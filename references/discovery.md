# From a vague request to a useful test

Choose the example closest to the request. Keep these as conversation aids. Avoid turning them into a questionnaire.

## When someone says “it feels underbaked”

Ask what a good session would let them do. If there is no concrete example, ask about the next real use. Sketch the desired path before prescribing details.

| Moment | What to learn |
| --- | --- |
| Start | What triggers the skill? What does the user bring? What should it find for itself? |
| Work | Which choices should the skill make? Which require the user's judgment? Where does it have to wait? |
| Result | What should the user see or be able to do? What should change elsewhere? What should stay untouched? |
| Recovery | What should happen with missing inputs, uncertain facts, tool failure or a repeated request? |

Show a compact comparison. For example, “Today you paste meeting notes and get a summary. You need a handoff the next shift can act on. The missing step is identifying the next action and whether anyone owns it.” Make the first trial small. If the notes never name an owner, leaving the owner unknown is a success. Also test a complete handoff so an extra question does not become mandatory.

## When someone dislikes the output

Ask for a recent example and something they would like to keep. If they cannot put the difference into words, offer two short alternatives that differ in one relevant way. Let them prefer either, both or neither. Record what they noticed before proposing a general rule.

If stories feel repetitive, compare several stories across prompts. Check whether plots vary while voice and age fit survive. If a quiz is hard to follow, show the question before the explanation. Test whether the learner had already encountered the required idea. A confusing phrase and an idea introduced too late call for different repairs.

## When the skill acts on something

Inspect the starting state, intended change and resulting state. A retry after a timeout may repeat an action that already succeeded. In a mock destination, simulate failure before the write and a lost response after it. Confirm exactly one intended change, no unrelated changes and no write for an out-of-scope request. If the tool cannot establish the state, stop retries that could duplicate the action and report the uncertainty.

## When the user wants to assess a judge directly

Start with the judgment the person needs to trust. Read the actual prompt and check whether it matches that job. Follow [the calibration guide](judging.md#calibrate-with-the-user). A judge can agree with a score for the wrong reason. Ask which issue each reviewer noticed and what they would change.
