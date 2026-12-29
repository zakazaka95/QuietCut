"""Local example with controlled model responses. No network or key required."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

A, B, C, CONTRACT = ["0x" + d * 40 for d in "1234"]
ROOT = Path(__file__).resolve().parent


class UserError(Exception):
    pass


class Return:
    def __init__(self, calldata):
        self.calldata = calldata


def load(name, storage):
    mock = types.SimpleNamespace(first=None, second=None, mutate=None, phase=0, prompts=[])
    gl = types.ModuleType("genlayer")
    gl.contract = types.SimpleNamespace(Contract=object)
    gl.storage = types.SimpleNamespace(TreeMap=dict)
    gl.public = types.SimpleNamespace(write=lambda f: f, view=lambda f: f)
    gl.message = types.SimpleNamespace(sender_address=A, contract_address=CONTRACT, chain_id=61997)

    def model(prompt, response_format):
        assert response_format == "json"
        mock.prompts.append(prompt)
        return copy.deepcopy(mock.second if mock.phase and mock.second is not None else mock.first)

    def consensus(leader, validator):
        mock.phase = 0
        payload = leader()
        if mock.mutate:
            payload = json.dumps(mock.mutate(json.loads(payload)), sort_keys=True,
                                 separators=(",", ":"), ensure_ascii=False)
        mock.phase = 1
        if not validator(Return(payload)):
            raise AssertionError("Independent validator disagreed")
        return payload

    gl.vm = types.SimpleNamespace(UserError=UserError, Return=Return, run_nondet_default=consensus)
    gl.nondet = types.SimpleNamespace(exec_prompt=model)
    ty = types.ModuleType("genlayer.types")
    ty.u64, ty.__all__ = int, ["u64"]
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"genlayer": gl, "genlayer.types": ty}):
        spec.loader.exec_module(m)
    contract = getattr(m, name)()
    setattr(contract, storage, {})
    return contract, gl.message, mock, m


example = json.loads((ROOT / "example.json").read_text("utf-8"))


class QuietCutTests(unittest.TestCase):
    def setUp(self):
        self.c, self.msg, self.ai, self.mod = load("QuietCut", "items")
        self.ex = copy.deepcopy(example)
        self.ai.first = self.ex["labels"]

    def offer(self):
        self.msg.sender_address = A
        i = self.c.open_mix(B, json.dumps(self.ex["sheet"]))
        self.msg.sender_address = B
        return i, self.c.get_mix(i)["hash"], json.dumps(self.ex["takes"])

    def test_global_priority_beats_first_choice(self):
        args = self.offer()
        r = self.c.submit_takes(*args)
        expected = self.ex["expected"]
        self.assertEqual(r["decision"], expected["decision"])
        self.assertEqual(r["plan"]["points"], expected["points"])
        slots = r["plan"]["timeline"]
        self.assertEqual([t["take"] for t in slots], expected["takes"])
        self.assertEqual([[t["start"], t["end"]] for t in slots], expected["slots"])
        pin = self.c.get_mix(0)["cut_hash"]
        self.msg.sender_address = A
        self.c.approve(0, pin)
        self.assertEqual(self.c.playlist(0, pin)[0]["line"], self.ex["takes"][0][1]["line"])

    def test_invention_is_never_selected(self):
        self.ai.first["c1t0"] = "INVENTED"
        plan = self.c.submit_takes(*self.offer())["plan"]
        self.assertEqual([t["take"] for t in plan["timeline"]], [0, 1, 0])

    def test_uncertain_only_fit_needs_review(self):
        self.ai.first.update(c0t0="OMITTED", c0t1="UNCLEAR")
        r = self.c.submit_takes(*self.offer())
        self.assertEqual((r["decision"], r["plan"]), ("REVIEW", None))
        self.msg.sender_address = A
        with self.assertRaises(UserError):
            self.c.approve(0, self.c.get_mix(0)["cut_hash"])

    def test_no_clip_may_bridge_dialogue(self):
        self.ex["sheet"]["gaps"] = [[0, 4000], [4000, 4800], [7000, 8000]]
        result = self.c.submit_takes(*self.offer())
        self.assertEqual((result["decision"], result["plan"]), ("NO_FIT", None))

    def test_malformed_sheet_or_take(self):
        with self.assertRaises(UserError):
            self.c.open_mix(A, json.dumps(self.ex["sheet"]))
        sheet = {**self.ex["sheet"], "gaps": [[0, 11], [10, 30]]}
        with self.assertRaises(UserError):
            self.c.open_mix(B, json.dumps(sheet))
        self.ex["takes"][1][0]["ms"] = True
        with self.assertRaises(UserError):
            self.c.submit_takes(*self.offer())
        self.assertFalse(self.ai.prompts)

    def test_pin_and_authorization(self):
        i, h, raw = self.offer()
        self.msg.sender_address = C
        with self.assertRaises(UserError):
            self.c.submit_takes(i, h, raw)
        self.msg.sender_address = B
        self.c.submit_takes(i, h, raw)
        pin = self.c.get_mix(i)["cut_hash"]
        with self.assertRaises(UserError):
            self.c.approve(i, pin)
        with self.assertRaises(UserError):
            self.c.playlist(i, pin)
        self.msg.sender_address = A
        with self.assertRaises(UserError):
            self.c.approve(i, h)

    def test_modified_binding_refused(self):
        args = self.offer()
        self.ai.mutate = lambda value: {**value, "binding": "different"}
        with self.assertRaises(AssertionError):
            self.c.submit_takes(*args)
        self.assertEqual(self.c.get_mix(0)["status"], "WAITING")

    def test_six_cues_all_twelve_takes_visible(self):
        self.ex["sheet"]["gaps"] = [[0, 60000]]
        self.ex["sheet"]["cues"] = [dict(self.ex["sheet"]["cues"][0], to=60000)] * 6
        self.ex["takes"] = [[{"ms": 900, "line": "a" * 235 + str(i) + str(j)}
                             for j in range(2)] for i in range(6)]
        self.ai.first = {"c%dt%d" % (i, j): "OK" for i in range(6) for j in range(2)}
        self.c.submit_takes(*self.offer())
        rows = json.loads(self.ai.prompts[0].split("ROWS=")[1])
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows["c5t1"]["line"], self.ex["takes"][-1][-1]["line"])


if __name__ == "__main__":
    unittest.main()
