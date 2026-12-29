"""Lightweight, deterministic conversation judgment for Miora.

This layer classifies the response job before generation. It is deliberately
heuristic: it provides structured guidance to the main model, not a diagnosis
or a claim to know the user's internal state.
"""
import json
import re
from difflib import SequenceMatcher


SAFETY = re.compile(
    r"\b(suicid\w*|kill myself|end my life|hurt(?:ing)? myself|hurt(?:ing)? yourself|self[- ]harm|"
    r"hurt someone|kill someone|in immediate danger|can't keep myself safe)\b",
    re.IGNORECASE,
)
SKILL_REQUEST = re.compile(
    r"\b(technique|exercise|strategy|tips?|steps|how do i cope|teach me|"
    r"show me how|practice|tool to help)\b", re.IGNORECASE
)
ADVICE_REQUEST = re.compile(
    r"\b(what should i do|what do i do|how should i|help me decide|"
    r"what are my options|what would you recommend|how can i fix)\b",
    re.IGNORECASE,
)
INTERPRETATION_REQUEST = re.compile(
    r"\b(why does|why do i|what does it mean|help me understand|"
    r"what is happening|what's happening|what is going on)\b",
    re.IGNORECASE,
)
POSITIVE_NEWS = re.compile(
    r"\b(i got the job|i passed|i did it|good news|promot\w*|"
    r"we got engaged|i'm pregnant|im pregnant|i won)\b", re.IGNORECASE
)
ORDINARY_UPDATE = re.compile(
    r"\b(just letting you know|just an update|went shopping|got groceries|"
    r"watched a movie|heading home)\b", re.IGNORECASE
)
INTENSITY_MARKERS = re.compile(
    r"\b(can't cope|cannot cope|breaking down|desperate|terrified|"
    r"completely overwhelmed|can't go on|at the end of my rope)\b",
    re.IGNORECASE,
)
EMOTION_TERMS = {
    "embarrassment": re.compile(r"\b(embarrass\w*|ashamed|humiliat\w*)\b", re.I),
    "frustration": re.compile(r"\b(frustrat\w*|annoyed|pissed off|fed up)\b", re.I),
    "self_criticism": re.compile(r"\b(stupid|idiot|my fault|should have known|"
                                 r"should've known|incompetent|useless)\b", re.I),
    "worry": re.compile(r"\b(worried|scared|afraid|nervous|anxious)\b", re.I),
    "sadness": re.compile(r"\b(sad|lonely|hurt|heartbroken|miserable)\b", re.I),
    "anger": re.compile(r"\b(angry|furious|rage|hate)\b", re.I),
}


def _content(message):
    value = getattr(message, "content", "")
    return value.strip() if isinstance(value, str) else ""


def _role(message):
    return getattr(message, "role", "")


def _question_text(message):
    """Return the last complete question in an assistant turn, even if text follows it."""
    content = _content(message)
    matches = re.findall(r"(?:^|[.!?]\s+)([^.!?]{1,240}\?)", content)
    if not matches:
        return ""
    return re.sub(r"\s+", " ", matches[-1]).strip()


def _conversation_ledger(messages: list) -> dict:
    """Describe observable turn structure without guessing user intent or feelings."""
    recent = list(messages or [])[-12:]
    latest_user_index = next(
        (i for i in range(len(recent) - 1, -1, -1) if _role(recent[i]) == "user"),
        None,
    )
    prior_assistant = None
    if latest_user_index is not None:
        prior_assistant = next(
            (recent[i] for i in range(latest_user_index - 1, -1, -1)
             if _role(recent[i]) == "assistant"),
            None,
        )
    question = _question_text(prior_assistant) if prior_assistant else ""
    return {
        "previous_assistant_question": question,
        "previous_assistant_question_present": bool(question),
        "ledger_scope": "recent_turn_structure_only",
    }


def analyze_conversation(messages: list) -> dict:
    """Return a compact response-plan snapshot based on recent dialogue."""
    recent = list(messages or [])[-8:]
    user_messages = [m for m in recent if _role(m) == "user"]
    assistant_messages = [m for m in recent if _role(m) == "assistant"]
    latest = _content(user_messages[-1]) if user_messages else ""
    previous_assistant = _content(assistant_messages[-1]) if assistant_messages else ""
    previous_lower = previous_assistant.lower()
    lower = latest.lower()

    safety_now = bool(SAFETY.search(latest))
    safety_follow_through = (
        not safety_now and len(latest.split()) <= 12
        and bool(SAFETY.search(previous_assistant))
    )
    ledger = _conversation_ledger(messages)
    contextual_follow_through = (
        ledger["previous_assistant_question_present"]
        and not safety_now
        and not safety_follow_through
    )

    questions = [_question_text(m) for m in assistant_messages[-5:]]
    questions = [q for q in questions if q]
    repeated_question_risk = False
    if len(questions) >= 2:
        latest_q = questions[-1].lower()
        repeated_question_risk = any(
            SequenceMatcher(None, latest_q, prior.lower()).ratio() >= 0.72
            for prior in questions[:-1]
        )

    # A run of assistant turns that each end in "?" is the failure mode even when
    # the wording differs each time. Count the unbroken run at the end of the
    # recent assistant messages.
    consecutive_questions = 0
    for m in reversed(assistant_messages):
        if _content(m).rstrip().endswith("?"):
            consecutive_questions += 1
        else:
            break

    if safety_now:
        primary_job = "safety_support"
    elif safety_follow_through:
        primary_job = "safety_follow_through"
    elif SKILL_REQUEST.search(latest):
        primary_job = "requested_skill"
    elif ADVICE_REQUEST.search(latest):
        primary_job = "requested_guidance"
    elif INTERPRETATION_REQUEST.search(latest):
        primary_job = "understanding"
    elif POSITIVE_NEWS.search(latest):
        primary_job = "celebrate"
    elif ORDINARY_UPDATE.search(latest):
        primary_job = "ordinary_conversation"
    elif contextual_follow_through:
        primary_job = "contextual_follow_through"
    else:
        primary_job = "acknowledge_and_listen"

    emotions = [
        label for label, pattern in EMOTION_TERMS.items()
        if pattern.search(latest)
    ]
    if not emotions and contextual_follow_through:
        emotions = [
            label for label, pattern in EMOTION_TERMS.items()
            if pattern.search(" ".join(_content(m) for m in recent[-6:]))
        ]

    if safety_now or safety_follow_through:
        intensity = "safety_override"
    elif INTENSITY_MARKERS.search(latest):
        intensity = "high"
    elif any(word in lower for word in ("really", "so ", "can't", "cannot")):
        intensity = "moderate_or_unclear"
    else:
        intensity = "ordinary_or_unclear"

    if primary_job in ("safety_support", "safety_follow_through"):
        reply_goal = "assess immediate safety and connect to appropriate human support"
    elif primary_job in ("requested_skill", "requested_guidance"):
        reply_goal = "answer the explicit request with one proportionate, evidence-informed option"
    elif primary_job == "understanding":
        reply_goal = "explain plausible patterns tentatively and separate facts from hypotheses"
    elif primary_job == "celebrate":
        reply_goal = "recognize the specific positive event without turning it into an assessment"
    elif primary_job == "ordinary_conversation":
        reply_goal = "respond naturally without imposing a counselling frame"
    elif contextual_follow_through:
        reply_goal = "consider the prior question and earlier details; respond to what the user actually said without assuming it answers the question"
    else:
        reply_goal = "respond to the specific disclosure, acknowledge what is known, and ask at most one useful question if it helps; do not advise unless requested"

    if primary_job in (
        "requested_skill", "requested_guidance", "safety_support", "safety_follow_through"
    ):
        advice_gate = "requested_or_safety_relevant"
    elif primary_job in (
        "acknowledge_and_listen", "contextual_follow_through", "understanding"
    ):
        advice_gate = "closed"
    else:
        advice_gate = "closed"

    # Whether the reply may end on a question. Plain disclosures and answered
    # questions should normally close on a statement, not another question.
    closing_question_allowed = primary_job in (
        "requested_skill", "requested_guidance", "safety_support", "understanding",
        "contextual_follow_through", "acknowledge_and_listen"
    )

    return {
        "primary_job": primary_job,
        "turn_ledger": ledger,
        "safety_override": safety_now or safety_follow_through,
        "explicit_request": primary_job in ("requested_skill", "requested_guidance", "understanding"),
        "contextual_follow_through": contextual_follow_through or safety_follow_through,
        "recent_question_count": len(questions),
        "repeated_question_risk": repeated_question_risk,
        "possible_emotion_signals": emotions,
        "intensity": intensity,
        "advice_gate": advice_gate,
        "closing_question_allowed": closing_question_allowed,
        "consecutive_questions": consecutive_questions,
        "reply_goal": reply_goal,
    }


def build_conversation_guidance(messages: list) -> str:
    plan = analyze_conversation(messages)
    job = plan["primary_job"]

    directives = {
        "safety_support": (
            "SAFETY-FOCUSED SUPPORT. Respond calmly and directly. Assess immediate "
            "danger with one clear question when needed, and prioritize immediate "
            "human support and local emergency/crisis resources."
        ),
        "safety_follow_through": (
            "SAFETY FOLLOW-THROUGH. Interpret the short answer in the context of "
            "the safety question just asked. Follow the safety protocol directly."
        ),
        "requested_skill": (
            "REQUESTED SKILL OR TECHNIQUE. Use relevant evidence-informed knowledge, "
            "explain one suitable option plainly, and do not overload the person."
        ),
        "requested_guidance": (
            "REQUESTED GUIDANCE. Answer the actual decision or problem. Distinguish "
            "facts from possibilities and offer one proportionate next step."
        ),
        "understanding": (
            "UNDERSTANDING AND INTERPRETATION. Explain plausible patterns carefully. "
            "Be tentative, separate observable facts from hypotheses, and do not diagnose."
        ),
        "celebrate": (
            "POSITIVE NEWS. Celebrate the specific achievement. Do not turn it into "
            "assessment, advice, or a question by default."
        ),
        "ordinary_conversation": (
            "ORDINARY CONVERSATION. Respond naturally. Do not infer distress or force "
            "a counselling frame."
        ),
        "contextual_follow_through": (
            "CONTEXTUAL FOLLOW-THROUGH. Consider the previous assistant question and "
            "the details already shared, but do not assume the latest message answers "
            "that question. Decide from the user's actual words whether they answered, "
            "declined, changed topic, or added a different detail. Respond to that "
            "message directly; do not restart the conversation or repeat a question."
        ),
        "acknowledge_and_listen": (
            "LISTEN FIRST. Respond to the actual event or concern disclosed. "
            "Acknowledge one specific detail without merely repeating an emotion "
            "label. Do not prescribe an exercise, checklist, plan, or next step. "
            "Ask at most one focused, natural question if it helps you understand "
            "what happened or what matters most; otherwise a grounded statement "
            "is enough. Do not assume facts, causes, or repeated patterns. "
            "Keep it concise and conversational."
        ),    }

    return (
        "STRUCTURED CONVERSATION JUDGMENT (heuristic guidance, not diagnosis):\n"
        + json.dumps(plan, ensure_ascii=False, sort_keys=True)
        + "\nPRIMARY RESPONSE JOB: " + directives[job]
        + "\nCONVERSATIONAL CONTINUITY: Read the last several turns as one exchange. "
          "If the person has answered a question, build on the answer; if they have "
          "not, respect what they actually said rather than forcing an answer. Use "
          "concrete details from "
          "their messages; do not merely repeat an emotion label.\n"
        + "NATURALNESS: Avoid stock counselling phrases and clinical-sounding "
          "interpretations when ordinary language will do. Do not inflate a small "
          "mistake into a major emotional burden. Acknowledge the event, not just "
          "the presumed feeling. Ask at most one useful question, and only if its "
          "answer changes what you should say next. A statement can be a complete reply.\n"
        + "REPETITION GATE: " + (
            "Recent assistant turns end in questions ("
            + str(plan["consecutive_questions"]) + " in a row"
            + (", including a near-repeat" if plan["repeated_question_risk"] else "")
            + "). Do not ask another question this turn. Respond with a specific, "
            "grounded statement and let the person speak."
            if plan["consecutive_questions"] >= 2 else
            ("Recent assistant questions appear repetitive. Do not ask another "
             "version of a question already asked; change direction or make a "
             "specific observation instead."
             if plan["repeated_question_risk"] else
             "Check recent assistant turns before asking anything; avoid repeating "
             "a question or reflection.")
        )
        + "\nADVICE GATE: " + plan["advice_gate"] + ". "
        + (
            "No unsolicited advice, exercises, checklists, plans, or action steps. "
            "Stay with what the person actually said."
            if plan["advice_gate"] == "never_use_this" else
            ("Answer the request the person made; one proportionate next step. "
             "Do not add unsolicited fixes."
             if plan["advice_gate"] == "requested_or_safety_relevant" else
             "No advice or action step for this reply. Do not give unsolicited fixes.")
        )
        + "\n"
        + "QUESTION BUDGET: " + (
            "Ending with a question is allowed here (at most one, only if the "
            "answer changes what you say next). A statement can still be the whole reply."
            if plan["closing_question_allowed"] else
            "End with a statement, not a question. At most one question anywhere in "
            "the reply, and only if you genuinely cannot respond without it."
        ) + "\n"
        + "GROUNDING CHECK: Use only facts the user has actually stated. Do not "
          "upgrade a possibility into a fact, infer a motive, or invent a repeated "
          "pattern. If ambiguous, preserve the ambiguity instead of choosing an interpretation. "
          "Do not turn every reply into an emotion label plus advice. A direct, "
          "specific response without a question is often better.\n"
        + "TURN LEDGER: " + json.dumps(plan["turn_ledger"], ensure_ascii=False, sort_keys=True)
        + "\nTreat the listed question as conversational context, not proof that "
          "the latest message answered it. Decide from the user's actual words."
        + "\nEMOTION SIGNALS: Treat any listed signals as tentative clues, not facts. "
          "Do not state them as a diagnosis or over-explain them."
    )        + (
            "Answer the request directly and proportionately; do not add unrelated fixes."
            if plan["advice_gate"] == "requested_or_safety_relevant" else
            "No unsolicited advice, exercises, checklists, plans, or action steps. "
            "Stay with what the person actually said."
        )

