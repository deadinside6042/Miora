"""Tests for Miora's deterministic conversation judgment."""
import unittest
from types import SimpleNamespace

from conversation_judgment import analyze_conversation, build_conversation_guidance


def turn(role, content):
    return SimpleNamespace(role=role, content=content)


class ConversationJudgmentTests(unittest.TestCase):
    def test_safety_pattern_matches_real_language(self):
        plan = analyze_conversation([turn("user", "I'm thinking about suicide")])
        self.assertTrue(plan["safety_override"])
        self.assertEqual(plan["primary_job"], "safety_support")

    def test_safety_overrides_short_follow_up(self):
        plan = analyze_conversation([
            turn("assistant", "Are you thinking about hurting yourself right now?"),
            turn("user", "Yes"),
        ])
        self.assertEqual(plan["primary_job"], "safety_follow_through")
        self.assertTrue(plan["safety_override"])

    def test_all_of_it_is_accepted_as_contextual_follow_through(self):
        plan = analyze_conversation([
            turn("assistant", "Which of those feels most heavy right now?"),
            turn("user", "All of it"),
        ])
        self.assertTrue(plan["contextual_follow_through"])
        guidance = build_conversation_guidance([
            turn("assistant", "Which of those feels most heavy right now?"),
            turn("user", "All of it"),
        ])
        self.assertIn("do not restart the conversation", guidance.lower())

    def test_longer_answer_to_previous_question_keeps_context(self):
        plan = analyze_conversation([
            turn("assistant", "What happened?"),
            turn("user", "I should have known better. I've done this a hundred times."),
        ])
        self.assertTrue(plan["contextual_follow_through"])

    def test_question_is_tracked_when_assistant_text_follows_it(self):
        plan = analyze_conversation([
            turn("assistant", "I can see why that matters. What happened? Take your time."),
            turn("user", "It was a stupid mistake."),
        ])
        self.assertTrue(plan["contextual_follow_through"])
        self.assertEqual(
            plan["turn_ledger"]["previous_assistant_question"],
            "What happened?"
        )

    def test_contextual_follow_through_does_not_assume_question_was_answered(self):
        guidance = build_conversation_guidance([
            turn("assistant", "What happened?"),
            turn("user", "I don't want to get into the details."),
        ])
        self.assertIn("do not assume the latest message answers", guidance.lower())
        self.assertIn("declined", guidance.lower())

    def test_grounding_guidance_rejects_invented_patterns(self):
        guidance = build_conversation_guidance([
            turn("user", "I made a mistake at work.")
        ])
        self.assertIn("invent a repeated pattern", guidance.lower())
        self.assertIn("without a question", guidance.lower())

    def test_repeated_questions_are_flagged(self):
        plan = analyze_conversation([
            turn("assistant", "What happened?"),
            turn("user", "It was a stupid mistake."),
            turn("assistant", "What happened?"),
            turn("user", "I've done this a hundred times."),
        ])
        self.assertTrue(plan["repeated_question_risk"])

    def test_work_mistake_signals_are_tentative(self):
        plan = analyze_conversation([
            turn("user", "It was such a stupid mistake. I should have known better.")
        ])
        self.assertIn("self_criticism", plan["possible_emotion_signals"])
        self.assertIn("tentative", build_conversation_guidance([
            turn("user", "It was such a stupid mistake. I should have known better.")
        ]).lower())

    def test_explicit_technique_request_selects_skill_mode(self):
        plan = analyze_conversation([turn("user", "Can you give me a grounding exercise?")])
        self.assertEqual(plan["primary_job"], "requested_skill")

    def test_unsolicited_emotional_disclosure_defaults_to_listening(self):
        plan = analyze_conversation([turn("user", "I feel lonely and inadequate.")])
        self.assertEqual(plan["primary_job"], "acknowledge_and_listen")
        self.assertEqual(plan["advice_gate"], "closed")
        self.assertTrue(plan["closing_question_allowed"])
        guidance = build_conversation_guidance([turn("user", "I feel lonely and inadequate.")])
        self.assertIn("listen first", guidance.lower())
        self.assertIn("no unsolicited advice", guidance.lower())

    def test_positive_news_keeps_advice_gate_closed(self):
        plan = analyze_conversation([turn("user", "I got the promotion!")])
        self.assertEqual(plan["primary_job"], "celebrate")
        self.assertEqual(plan["advice_gate"], "closed")
        self.assertFalse(plan["closing_question_allowed"])

    def test_explicit_guidance_gate_stays_requested(self):
        plan = analyze_conversation([turn("user", "What should I do about the debt?")])
        self.assertEqual(plan["primary_job"], "requested_guidance")
        self.assertEqual(plan["advice_gate"], "requested_or_safety_relevant")
        self.assertTrue(plan["closing_question_allowed"])

    def test_repeated_assistant_questions_are_flagged_even_when_wording_differs(self):
        plan = analyze_conversation([
            turn("user", "I had a rough day."),
            turn("assistant", "What made it rough?"),
            turn("user", "Work was a mess."),
            turn("assistant", "How did that leave you feeling?"),
            turn("user", "Drained, honestly."),
        ])
        self.assertGreaterEqual(plan["consecutive_questions"], 2)
        guidance = build_conversation_guidance([
            turn("user", "I had a rough day."),
            turn("assistant", "What made it rough?"),
            turn("user", "Work was a mess."),
            turn("assistant", "How did that leave you feeling?"),
            turn("user", "Drained, honestly."),
        ])
        self.assertIn("do not ask another question this turn", guidance.lower())

    def test_five_turn_sad_conversation_never_closes_the_small_step_gate(self):
        conversation = [
            turn("user", "I had a really rough day."),
            turn("assistant", "What made it rough?"),
            turn("user", "Work piled up and I got nothing done."),
            turn("assistant", "How did that leave you feeling?"),
            turn("user", "Drained. I don't even want to think about tomorrow."),
            turn("assistant", "What would make tomorrow lighter?"),
            turn("user", "I don't know. I just want to stop thinking about it."),
            turn("assistant", "What is weighing on you most tonight?"),
            turn("user", "Honestly everything. I feel lonely."),
        ]
        plan = analyze_conversation(conversation)
        self.assertEqual(plan["advice_gate"], "closed")
        self.assertTrue(plan["closing_question_allowed"])
        guidance = build_conversation_guidance(conversation[-2:])
        self.assertIn("no unsolicited advice", guidance.lower())
        self.assertIn("no unsolicited advice", guidance.lower())
        # Earlier turns in the same exchange should not be closed either.
        for i in range(1, len(conversation), 2):
            step_plan = analyze_conversation(conversation[: i + 1])
            self.assertIn(
                step_plan["advice_gate"],
                ("closed", "requested_or_safety_relevant"),
            )
            if step_plan["primary_job"] in ("acknowledge_and_listen", "contextual_follow_through"):
                self.assertEqual(step_plan["advice_gate"], "closed")

    def test_work_mistake_sequence_defaults_to_listening_not_unsolicited_advice(self):
        conversation = [
            turn("user", "I fucked up at work big time"),
            turn("assistant", "What happened?"),
            turn("user", "It was such a stupid mistake though"),
            turn("assistant", "What happened?"),
            turn("user", "I've done it a thousand times"),
            turn("assistant", "What happened?"),
            turn("user", "I think I'm going to be fired"),
        ]
        plan = analyze_conversation(conversation)
        self.assertEqual(plan["primary_job"], "contextual_follow_through")
        self.assertEqual(plan["advice_gate"], "closed")
        guidance = build_conversation_guidance(conversation)
        self.assertIn("do not assume the latest message answers", guidance.lower())
        self.assertIn("no unsolicited advice", guidance.lower())
        self.assertIn("invent a repeated", guidance.lower())

    def test_familiar_task_does_not_mean_repeated_mistake(self):
        guidance = build_conversation_guidance([
            turn("user", "I've done this task a thousand times.")
        ])
        self.assertIn("does not prove the same mistake happened repeatedly", guidance.lower())
        self.assertIn("preserve the ambiguity", guidance.lower())

    def test_empathy_examples_mostly_end_without_a_question(self):
        import re
        from empathy_library import EMPATHY_EXAMPLES
        blocks = [
            b for b in re.split(r"\n(?=\d+\) )", EMPATHY_EXAMPLES)[1:]
            if "Learn:" in b
        ]
        endings = []
        for block in blocks:
            miora = re.findall(r'Miora: "(.*?)"', block.split("Learn:")[0], re.S)
            if miora:
                endings.append(miora[-1].strip().endswith("?"))
        self.assertGreaterEqual(len(endings), 24)
        self.assertLessEqual(sum(endings) / len(endings), 0.25)

    def test_not_an_interviewer_rule_sits_at_the_end(self):
        from empathy_library import EMPATHY_EXAMPLES
        self.assertIn("You are not an interviewer", EMPATHY_EXAMPLES[-1200:])


if __name__ == "__main__":
    unittest.main()
