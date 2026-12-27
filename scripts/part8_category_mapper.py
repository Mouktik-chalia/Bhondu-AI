"""Part 8 Evidence-Based Category Mapper (19-field schema compatible with Part 7).

Never blindly distributes records to fill quotas; records honest rule evidence.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

DISTRESS_RX = re.compile(
    r"\b(anxiety|anxious|depressed|lonely|akela|grief|passed away|funeral|breakup|heartbreak|"
    r"failed an? exam|exam mein fail|rona aa raha|stressed out|bahut stress|overwhelmed|"
    r"self[- ]harm|panic attack|low confidence|demotivated|suicidal|depressing)\b",
    re.I,
)
FACT_DIFF_RX = re.compile(r"\b(difference|fark|warning signs|symptoms|kya hota|define|explain)\b", re.I)
LEISURE_RX = re.compile(
    r"\b(bore ho|bored|movie recommend|show recommend|series recommend|kya dekhun|game recommend|"
    r"song recommend|weekend pe kya|fun idea|random topic|chill karne ke|hobby ideas)\b",
    re.I,
)
FLIRT_RX = re.compile(r"\b(compliment|flirt|crush ne|date idea|propose|romantic|pata lun)\b", re.I)
STUDY_WORK_RX = re.compile(
    r"\b(exam|semester|college|assignment|syllabus|viva|lecture|internship|resume|interview|"
    r"manager|deadline|office|job|salary|promotion|workplace|study|padhai|homework|presentation|notes|career)\b",
    re.I,
)
DAILY_RX = re.compile(
    r"\b(gym|workout|protein|diet|chai|coffee|khana|maggi|pizza|pasta|biryani|recipe|cook|breakfast|"
    r"dinner|lunch|travel|trip|train|bus|flight|metro|auto|traffic|ticket|hotel|packing|shopping|"
    r"budget|emi|refund|delivery|order|discount|price|bill|rent|chappal|shirt|pillow|shoes|laundry|"
    r"stain|kitchen|fridge|washing|cleaning|pankha|rain|baarish|weather|sleep|neend)\b",
    re.I,
)
INFORMATIVE_RX = re.compile(
    r"\b(python|code|error|bug|git|sql|laptop|phone|battery|wifi|router|windows|linux|app|browser|"
    r"ram|ssd|backup|formula|explain|difference|kaise|kya hota|how to|how does|why does|what is|"
    r"fix|repair|password|email|account|pdf|excel|drive|algorithm|history|science|physics|biology|"
    r"chemistry|geography|math|economics|write a|summarize|compare|list \d+)\b",
    re.I,
)


def classify_conversation(messages: List[Dict[str, str]], orig_category: str = "") -> Tuple[str, str, str, str]:
    """Return (category_15, response_length_bucket, emotion_context, evidence_rule)."""
    u_first = next((m["content"] for m in messages if m["role"] == "user"), "").strip().lower()
    asst_wc = sum(len(re.findall(r"[a-z0-9']+", m["content"].lower())) for m in messages if m["role"] == "assistant")
    n_turns = len(messages)

    # Response length bucket (descriptive only — zero short-burst cap!)
    if asst_wc <= 12:
        lb = "one_liner"
    elif asst_wc <= 30:
        lb = "short_banter"
    elif asst_wc <= 75:
        lb = "multi_sentence"
    else:
        lb = "detailed_explanation"

    # Serious / emotional restraint check
    if not FACT_DIFF_RX.search(u_first) and DISTRESS_RX.search(u_first):
        return "N_emotional_restraint", ("serious_advice" if asst_wc >= 28 else lb), "stressed_support_first", "strict_user_distress_cue"

    if LEISURE_RX.search(u_first):
        return "K_boredom_random_chat", lb, "bored", "strict_user_leisure_or_boredom_cue"

    if FLIRT_RX.search(u_first) and orig_category in ("friend_to_friend", "casual_daily", "multi_turn", ""):
        return "J_compliments_playful_flirting", lb, "playful", "strict_user_flirt_or_crush_cue"

    if orig_category == "multi_turn" or n_turns >= 4:
        return "F_contextual_callbacks", lb, "neutral_casual", ("phase42_multi_turn_parsed" if orig_category == "multi_turn" else "multi_turn_4plus_turns")

    if orig_category == "college_student" or STUDY_WORK_RX.search(u_first):
        return "L_studies_and_work", lb, "neutral_casual", "strict_studies_or_work_topic"

    if orig_category == "shopping_money" or DAILY_RX.search(u_first):
        return "M_food_travel_gym_daily", lb, "neutral_casual", "strict_food_travel_gym_shopping_daily_topic"

    if orig_category in ("tech_programming", "qa_detailed", "explanations_teaching") or INFORMATIVE_RX.search(u_first):
        return "O_normal_informative_no_humor", lb, "neutral_casual", "strict_informative_or_instruction_cue"

    return "A_everyday_bakchodi", lb, "neutral_casual", "everyday_social_default"
