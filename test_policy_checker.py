import json
import unittest
from pathlib import Path

from policy_checker import check_answer

ROOT = Path(__file__).parent


class PolicyCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = (ROOT / "examples" / "policy.txt").read_text(encoding="utf-8")
        cls.answers = json.loads((ROOT / "examples" / "answers.json").read_text(encoding="utf-8"))

    def test_three_example_cases(self):
        supported = check_answer(self.policy, self.answers["supported"])
        unsupported = check_answer(self.policy, self.answers["unsupported"])
        in_between = check_answer(self.policy, self.answers["in_between"])
        self.assertEqual([item["verdict"] for item in supported], ["supported", "supported"])
        self.assertEqual([item["verdict"] for item in unsupported], ["unsupported", "unsupported"])
        self.assertEqual([item["verdict"] for item in in_between], ["supported", "unsupported"])
        self.assertTrue(all(item["evidence"] for item in supported + unsupported + in_between))

    def test_negation_variants_override_to_unsupported(self):
        for negated in ("cannot", "can't", "won't", "don't"):
            with self.subTest(negated=negated):
                result = check_answer("Gift cards can be returned.", f"Gift cards {negated} be returned.")[0]
                self.assertEqual(result["verdict"], "unsupported")


if __name__ == "__main__":
    unittest.main()
