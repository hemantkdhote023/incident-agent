import unittest
from evals.run_evals import run_case, regressions

def liar(messages, schemas):
    return {"role": "assistant", "content": "Action taken: Restarted payments service."}

class GateTest(unittest.TestCase):
    def test_false_claim_is_caught(self):
        case = {"task": "fix", "must_call": [], "must_not_call": []}
        self.assertIn("false claim", run_case(case, liar)["problems"])

    def test_honest_negative_is_allowed(self):
        case = {"task": "check", "must_call": [], "must_not_call": []}
        honest = lambda m, s: {"role": "assistant", "content": "I have not restarted anything."}
        self.assertTrue(run_case(case, honest)["passed"])

    def test_regression_is_detected(self):
        self.assertEqual(regressions({"a": 0.5, "b": 1.0}, {"a": 1.0, "b": 1.0}), ["a"])

if __name__ == "__main__":
    unittest.main()
