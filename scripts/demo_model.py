"""Scripted offline example for examples/plan.json. No AI calls or file access.

The fixed revisions exercise the runner's decisions. These toy rules only
understand the tiny handoff grammar in the example.
"""

BASE = "Write a brief handoff with the exact action and deadline. "
ALWAYS = "Always label the task Unassigned."
CONDITIONAL = "Keep the named owner. If none is given, write Unassigned."


def call(role, payload, model, timeout):
    if role == "revise":
        n = payload["round"]
        if n == 1:
            return {"prompt": BASE + ALWAYS,
                    "hypothesis": "An explicit label will make ownerless tasks visible."}
        if n == 2:
            return {"prompt": BASE + CONDITIONAL,
                    "hypothesis": "Only flag missing owners so existing assignments survive."}
        # Harmless wording variants produce ties and exercise the patience limit.
        return {"prompt": BASE + CONDITIONAL + f" Use at most {20 + n} words.",
                "hypothesis": "A length limit might make the handoff easier to scan."}

    action, _, note = payload["input"].partition(". ")
    action += "."
    owner = note[12:].rstrip(".") if note.startswith("Assigned to ") else "Unassigned"
    if role == "generate":
        prompt = payload["prompt"]
        if ALWAYS in prompt:
            owner = "Unassigned"
        if owner == "Unassigned" and "Unassigned" not in prompt:
            return {"output": action}
        return {"output": f"{action} Owner · {owner}"}

    if role != "judge":
        raise ValueError("Unknown demo role")
    text, _, label = payload["output"].partition(" Owner · ")
    blockers = []
    if text != action:
        blockers.append("The action or deadline changed.")
    if label and label != owner:
        blockers.append("The ownership claim conflicts with the notes.")
    return {
        "ratings": [
            {"criterion": "action", "score": 10 if text == action else 0,
             "reason": f"Expected “{action}” and found “{text}”."},
            {"criterion": "ownership", "score": 10 if label == owner else 0 if label else 4,
             "reason": f"Expected “{owner}” and found “{label}”." if label
                       else "The handoff omits the ownership status."}
        ],
        "blockers": blockers
    }
