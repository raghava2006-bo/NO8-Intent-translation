"""A question about access is not a request for access.

The mentor's example of 29 December: "Do guests need the library portal" passed as an
allow contract. The rule is written out in docs/architecture.md.
"""
import unittest

from src.checks import contract_errors
from tests.test_unsupported import DIRECTORY, WHEN, contract


def reasons(action, request):
    return " ".join(contract_errors(contract(action), request, DIRECTORY))


class QuestionTest(unittest.TestCase):
    def refused(self, *requests):
        for request in requests:
            for full in (request + WHEN, request + WHEN + "?", "Monday 09:00-10:00, " + request):
                for action in ("allow", "deny"):
                    with self.subTest(request=full, action=action):
                        self.assertIn("question_unclear", reasons(action, full))

    def test_mentor_example(self):
        self.refused("Do guests need the library portal")

    def test_questions_for_information_are_referred(self):
        self.refused("Are guests allowed to use the library portal",
                     "Is the library portal open to guests",
                     "Is access to the library portal open to guests",
                     "Does the library portal need guests",
                     "Will guests use the library portal",
                     "Would the guests use the library portal",
                     "Who can use the library portal, guests")

    def test_questions_for_advice_are_referred(self):
        self.refused("Should guests use the library portal",
                     "Should we let guests use the library portal",
                     "Do we allow guests to use the library portal",
                     "Do you allow guests to use the library portal")

    def test_negative_questions_are_referred(self):
        self.refused("Can't guests use the library portal",
                     "Don't guests need the library portal",
                     "Can guests not use the library portal")

    def test_statement_with_a_question_mark_is_referred(self):
        self.assertIn("question_unclear",
                      reasons("allow", "Guests can use the library portal" + WHEN + "?"))

    def test_asking_about_a_need_is_referred(self):
        for request in ("Could guests need the library portal",
                        "Can guests need access to the library portal",
                        "Guests may need the library portal"):
            self.assertIn("question_unclear", reasons("allow", request + WHEN))

    def test_sentence_that_starts_as_a_question_is_referred(self):
        for request in ("Do please guests need the library portal",
                        "Do in the library portal guests need access",
                        "Is allowed guests the library portal",
                        "Are allowed guests on the library portal"):
            self.assertIn("question_unclear", reasons("allow", request + WHEN))

    def test_no_need_is_not_a_denial(self):
        for request in ("Guests do not need the library portal",
                        "Guests need no access to the library portal"):
            self.assertIn("action_unclear", reasons("deny", request + WHEN))

    def test_permission_requests_still_pass(self):
        for action, request in (
                ("allow", "Can guests use the library portal"),
                ("allow", "Could the guests use the library portal"),
                ("allow", "May guests access the library portal"),
                ("allow", "Could you let guests use the library portal"),
                ("allow", "Would you give guests access to the library portal"),
                ("deny", "Can you block guests from the library portal")):
            for end in ("", "?"):
                with self.subTest(request + end):
                    self.assertEqual(reasons(action, request + WHEN + end), "")

    def test_statements_and_orders_still_pass(self):
        for action, request in (
                ("allow", "Guests need the library portal"),
                ("allow", "Guests are allowed to use the library portal"),
                ("allow", "Guests should be able to use the library portal"),
                ("deny", "Do not let guests use the library portal"),
                ("deny", "Don't allow guests to use the library portal")):
            with self.subTest(request):
                self.assertEqual(reasons(action, request + WHEN), "")


if __name__ == "__main__":
    unittest.main()
