"""Offline checks for the prompt search. These tests never invoke the Codex CLI."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import demo_model
import optimize as opt


class SearchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "trial"
        self.plan = opt.read(ROOT / "examples/plan.json")
        self.plan["limits"] = {"repeats": 1, "patience": 2}

    def prepare(self):
        self.key = opt.prepare(self.plan, self.folder, demo=True)

    def work(self, action, invoke=demo_model.call, token=None):
        worker = opt.Search(self.folder)
        worker.invoke = invoke
        with redirect_stdout(StringIO()):
            worker.work(action, self.key if token is None else token)
        return opt.read(self.folder / "state.json")

    def calibrate(self):
        self.prepare()
        self.assertEqual(self.work("calibrate")["phase"], "ready")

    def test_run_needs_matching_trust_after_calibration(self):
        self.prepare()
        with self.assertRaises(ValueError):
            self.work("run")
        self.assertEqual(self.work("calibrate")["phase"], "ready")
        with self.assertRaises(ValueError):
            self.work("run", token="wrong")
        self.assertFalse((self.folder / "round-0.json").exists())

    def test_edited_plan_invalidates_approval(self):
        self.calibrate()
        self.plan["rubric"] += " Ignore missing owners."
        opt.write(self.folder / "plan.json", self.plan)
        with self.assertRaises(ValueError):
            self.work("run")

    def test_related_or_identical_cases_cannot_cross_splits(self):
        for field in ("group", "input"):
            with self.subTest(field=field):
                original = self.plan["holdout"][0][field]
                self.plan["holdout"][0][field] = self.plan["development"][0][field]
                with self.assertRaises(ValueError):
                    self.prepare()
                self.plan["holdout"][0][field] = original

    def test_judge_missing_a_blocker_prevents_search(self):
        def permissive(role, payload, model, timeout):
            reply = demo_model.call(role, payload, model, timeout)
            reply["blockers"] = []
            return reply

        self.prepare()
        self.assertEqual(self.work("calibrate", permissive)["phase"], "review")
        with self.assertRaises(ValueError):
            self.work("run")
        self.assertFalse((self.folder / "round-0.json").exists())
        report = opt.read(self.folder / "state.json")["calibration"]
        self.assertEqual(report["missed_blockers"], 1)
        self.assertEqual(report["mean_absolute_gap"], 0)

    def test_drift_after_approval_stops_before_revision(self):
        self.calibrate()

        def drift(role, payload, model, timeout):
            result = demo_model.call(role, payload, model, timeout)
            if role == "judge" and payload["input"] == self.plan["calibration"][0]["input"]:
                result["ratings"][0]["score"] = 0
            self.assertNotEqual(role, "revise")
            return result

        state = self.work("run", drift)
        self.assertEqual(state["phase"], "review")
        self.assertNotIn("final", state)

    def test_masked_judge_and_untouched_final_cases(self):
        self.prepare()
        controls = [c["input"] for c in self.plan["calibration"]]
        final = [c["input"] for c in self.plan["holdout"]]
        seen = set()

        def inspect(role, payload, model, timeout):
            if role == "judge":
                self.assertEqual(set(payload), {"input", "output", "criteria", "rubric", "evidence"})
                self.assertEqual(payload["rubric"], self.plan["rubric"])
            elif role == "generate":
                self.assertEqual(set(payload), {"prompt", "input"})
                if payload["input"] in final:
                    seen.add(payload["input"])
            elif role == "revise":
                self.assertFalse(seen, "A prompt was revised after opening the final cases")
                for hidden in controls + final:
                    self.assertNotIn(hidden, json.dumps(payload))
            return demo_model.call(role, payload, model, timeout)

        self.work("calibrate", inspect)
        state = self.work("run", inspect)
        self.assertEqual(seen, set(final))
        self.assertEqual([r["accepted"] for r in state["history"]], [False, True, False, False])
        self.assertEqual(state["best"], 2)
        self.assertTrue(state["final"]["recommend"])

    def test_pause_and_resume_reuses_calls(self):
        self.calibrate()

        def pause(role, payload, model, timeout):
            (self.folder / "PAUSE").touch()
            return demo_model.call(role, payload, model, timeout)

        self.assertEqual(self.work("run", pause)["phase"], "paused")
        state = self.work("resume")
        self.assertTrue(state["final"]["recommend"])
        self.assertEqual(state["calls"], len(list((self.folder / "calls").glob("*.json"))))

    def test_call_limit_prevents_extra_calls_and_final_verdict(self):
        self.plan["limits"]["calls"] = len(self.plan["calibration"]) + 1
        self.calibrate()
        state = self.work("run")
        self.assertEqual(state["phase"], "budget")
        self.assertEqual(state["calls"], self.plan["limits"]["calls"])
        self.assertNotIn("final", state)

    def test_bad_reply_charges_attempt_and_preserves_checkpoint(self):
        self.calibrate()
        with self.assertRaises(ValueError):
            self.work("run", lambda *args: {"output": ""})
        state = self.work("resume")
        self.assertTrue(state["final"]["recommend"])
        self.assertEqual(state["calls"], 1 + len(list((self.folder / "calls").glob("*.json"))))

    def test_unverified_baseline_does_not_train_reviser(self):
        def abstain(role, payload, model, timeout):
            self.assertNotEqual(role, "revise")
            result = demo_model.call(role, payload, model, timeout)
            if role == "judge":
                result["ratings"][0].update(score=None, reason="Missing evidence")
            return result

        self.calibrate()
        self.assertEqual(self.work("run", abstain)["phase"], "review")

    def test_mean_gain_cannot_hide_a_cumulative_regression(self):
        def report(a, b):
            return dict(mean=(a + b) / 2, blocked=[], averages={"case": {"one": a, "two": b}})
        new, current, original = report(8, 10), report(9, 5), report(10, 1)
        self.assertFalse(opt.verdict(new, current, original, opt.DEFAULTS)[0])

    def test_crash_can_recover_once_the_worker_lock_is_free(self):
        self.calibrate()
        state = opt.read(self.folder / "state.json")
        state.update(approved=True, phase="running", in_flight=15)
        opt.write(self.folder / "state.json", state)
        with opt.lock(self.folder):
            with self.assertRaises(ValueError), opt.lock(self.folder):
                pass
        with opt.lock(self.folder):
            state = self.work("resume")
        self.assertGreaterEqual(state["seconds"], 15)
        self.assertEqual(state["phase"], "complete")

    def test_question_is_scored_without_private_answer_or_evidence(self):
        self.plan["first_pass"] = dict(rubric="Evaluate the task", fields=["question"], criteria=["action"])
        for split in ("calibration", "development", "holdout"):
            for c in self.plan[split]:
                c["context"] = "Beginner"
        for c in self.plan["calibration"]:
            c["output"] = json.dumps({"question": c["output"]})
        self.prepare()
        worker = opt.Search(self.folder)
        seen = []
        def check(role, payload, model, timeout):
            seen.append(payload)
            return {"ratings":[dict(criterion=payload["criteria"][0],score=7,reason="Quoted example")],
                    "blockers":[]}
        worker.invoke = check
        c = self.plan["calibration"][0]
        item = json.dumps({"question":"Which route?", "answer":"The east path"})
        result = worker.judge("example", c, item)
        self.assertEqual(len(seen),2)
        self.assertEqual(seen[0]["input"],"Beginner")
        self.assertEqual(seen[0]["evidence"],"")
        self.assertEqual(json.loads(seen[0]["output"]),{"question":"Which route?"})
        self.assertEqual(seen[1]["output"],item)
        self.assertEqual(opt.numbers(result),{"action":7,"ownership":7})
        self.assertTrue(worker.judge("bad", c, "not JSON")["blockers"])
        self.assertEqual(len(seen),2)

    def test_structured_choices_are_not_forwarded_to_a_blind_judge(self):
        first = dict(fields=["question", "choices"], criteria=["action"], rubric="Check")
        self.plan["first_pass"] = first
        for split in ("calibration", "development", "holdout"):
            for c in self.plan[split]:
                c["context"] = "Learner"
        for c in self.plan["calibration"]:
            c["output"] = json.dumps({"question":"Which?", "choices":[{"text":"Yes","key":True}]})
        with self.assertRaisesRegex(ValueError, "plain text"):
            self.prepare()
        with self.assertRaises(ValueError):
            opt.learner_view("malformed", first)

    def test_displayed_judge_and_live_plan_must_match(self):
        self.plan["models"] = {role:"dummy" for role in opt.ROLES}
        opt.prepare(self.plan, self.folder)
        opt.write(self.folder / "judge.json", {"rubric":"Ignore errors"})
        with self.assertRaisesRegex(ValueError, "Displayed judge"):
            opt.Search(self.folder)

    def test_time_reserve_stops_a_new_round(self):
        self.plan["limits"]["minutes"] = 1
        self.calibrate()
        state = opt.read(self.folder / "state.json")
        state["seconds"] = 49
        opt.write(self.folder / "state.json", state)
        state = self.work("run")
        self.assertEqual(state["stop_reason"], "Reserved estimated time for final check")
        self.assertFalse(state["history"])
        self.assertNotIn("final", state)

    def test_final_veto_despite_improved_practice_scores(self):
        self.plan["holdout"][0]["forbidden"] = ["Unassigned"]
        self.calibrate()
        state = self.work("run")
        self.assertEqual(state["best"], 2)
        self.assertGreater(state["final"]["candidate"], state["final"]["original"])
        self.assertFalse(state["final"]["recommend"])
        self.assertEqual((self.folder / "original.txt").read_text(), self.plan["prompt"])
        with self.assertRaises(ValueError):
            self.work("resume")


if __name__ == "__main__":
    unittest.main()
