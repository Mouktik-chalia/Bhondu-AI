"""Automated quality, diversity, and deduplication evaluator for Roman Hinglish corpora.

Phase 33 upgrade over Phase 32:
  - Keeps full backward compatibility with Phase 32 ``score_corpus()`` return shape.
  - Adds separate component scores:
      * structural_diversity_score
      * vocabulary_diversity_score
      * opening_ending_diversity_score
      * code_switching_naturalness_score
      * conversation_coherence_score
      * script_compliance_score
      * readability_score
  - Adds explicit penalties:
      * repetition_penalty
      * near_duplicate_penalty
      * template_reuse_penalty
      * artificial_marker_penalty
  - Separates ``objective_metrics`` from ``subjective_estimates``.
  - Implements stronger duplicate detection:
      * exact duplicates
      * normalized duplicates (punctuation/case/whitespace folded)
      * near duplicates (inverted-index candidate lookup + 3-gram Jaccard >= 0.55)
      * repeated sentence-structure skeletons
      * repeated multi-turn conversation structures
  - Optionally exports Phase 33 filtered artifacts:
      * ``accepted_records.jsonl``
      * ``rejected_records.jsonl`` (with ``rejection_reasons``)
      * ``manual_review_sample.jsonl``
      * ``quality_summary.json``

HONESTY NOTE:
  Automated scores are transparent heuristics only; they do NOT prove
  human-level naturalness.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import Any

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_NON_ASCII_RE = re.compile(r"[^\x00-\x7F]")
_WORD_RE = re.compile(r"[A-Za-z0-9']+")
_SENT_SPLIT_RE = re.compile(r"[.!?]+")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_STOP_CONTENT_RE = re.compile(r"\b(user|assistant)\s*:", re.IGNORECASE)
_HINGLISH_MARKERS: frozenset[str] = frozenset(
    {
        "kya",
        "hai",
        "hain",
        "haan",
        "nahi",
        "mein",
        "me",
        "ko",
        "ke",
        "ka",
        "ki",
        "yaar",
        "bhai",
        "aaj",
        "kal",
        "thoda",
        "bahut",
        "bohot",
        "aur",
        "bata",
        "kar",
        "karo",
        "karna",
        "karke",
        "raha",
        "rahi",
        "rahe",
        "hoti",
        "hota",
        "hote",
        "wala",
        "wali",
        "wale",
        "liye",
        "kaise",
        "kyun",
        "samajh",
        "matlab",
        "dekh",
        "rakh",
        "milte",
        "sahi",
        "abhi",
        "phir",
        "fir",
        "bas",
        "pe",
        "se",
        "ye",
        "yeh",
        "wo",
        "woh",
        "toh",
        "bhi",
        "agar",
        "lekin",
        "kyunki",
        "mera",
        "meri",
        "mere",
        "tera",
        "teri",
        "tere",
        "apna",
        "apni",
        "apne",
        "mujhe",
        "tujhe",
        "hum",
        "humko",
        "sab",
        "kuch",
        "koi",
        "zyada",
        "jyada",
        "kam",
        "accha",
        "achha",
        "theek",
        "thik",
        "chal",
        "chalo",
        "ja",
        "jaa",
        "aa",
        "gaya",
        "gayi",
        "gaye",
        "tha",
        "thi",
        "the",
        "ho",
        "hua",
        "hui",
        "hue",
        "diya",
        "liya",
        "kiya",
    }
)
_MARKER_STUFFING_PHRASES: tuple[str, ...] = (
    "yaar",
    "bhai",
    "dude",
    "bro",
    "bas",
    "toh",
)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _normalize_for_dedup(text: str) -> str:
    lowered = text.lower()
    lowered = _STOP_CONTENT_RE.sub(" ", lowered)
    lowered = re.sub(r"[^a-z0-9\s]", " ", lowered)
    return re.sub(r"\s+", " ", lowered).strip()


def _extract_role_lines(text: str) -> tuple[list[str], list[str]]:
    users: list[str] = []
    assistants: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.lower().startswith("user:"):
            users.append(line[5:].strip())
        elif line.lower().startswith("assistant:"):
            assistants.append(line[10:].strip())
    return users, assistants


def _template_skeleton(text: str) -> str:
    """Create a coarse structural skeleton from short function words and markers."""
    words = [w.lower() for w in _WORD_RE.findall(_STOP_CONTENT_RE.sub(" ", text))]
    if not words:
        return ""
    # Take first 10 tokens; keep short function/marker tokens, replace longer content tokens.
    skel: list[str] = []
    for w in words[:10]:
        if w in _HINGLISH_MARKERS or len(w) <= 3:
            skel.append(w)
        else:
            skel.append("<W>")
    return " ".join(skel)


def _shingles(words: Sequence[str], size: int = 3) -> set[str]:
    if len(words) < size:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i : i + size]) for i in range(len(words) - size + 1)}


def _is_artificial_marker_insertion(words: Sequence[str]) -> bool:
    """Flag text that appears to stuff informal Hinglish markers unnaturally."""
    if len(words) < 6:
        return False
    marker_hits = sum(1 for w in words if w in _HINGLISH_MARKERS)
    ratio = marker_hits / len(words)
    stuffing_hits = sum(1 for w in words if w in _MARKER_STUFFING_PHRASES)
    # Very high stuffing density (e.g., >35% casual fillers or 4+ repeats in short text).
    if stuffing_hits >= 4 and (stuffing_hits / len(words)) >= 0.25:
        return True
    if ratio >= 0.72 and len(words) >= 12:
        return True
    # Repeated identical consecutive markers (e.g. "bhai bhai bhai").
    consec = 1
    for i in range(1, len(words)):
        if words[i] == words[i - 1] and words[i] in _HINGLISH_MARKERS:
            consec += 1
            if consec >= 3:
                return True
        else:
            consec = 1
    return False


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def score_corpus(
    records: Sequence[dict[str, Any]],
    review_sample_size: int = 100,
    seed: int = 42,
    near_dup_threshold: float = 0.55,
    max_skeleton_repeats: int = 15,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Score a Roman Hinglish corpus with separate objective metrics and component scores."""
    total = len(records)
    if total == 0:
        return {"total_records": 0}, []

    exact_hashes: Counter[str] = Counter()
    norm_hashes: Counter[str] = Counter()
    prefix_counts: Counter[str] = Counter()
    opening_counts: Counter[str] = Counter()
    ending_counts: Counter[str] = Counter()
    asst_opening_counts: Counter[str] = Counter()
    asst_ending_counts: Counter[str] = Counter()
    skeleton_counts: Counter[str] = Counter()
    multiturn_struct_counts: Counter[str] = Counter()
    vocab_all: Counter[str] = Counter()
    ngram3_counts: Counter[str] = Counter()
    ngram4_counts: Counter[str] = Counter()
    category_counts: Counter[str] = Counter()
    resp_len_buckets: Counter[str] = Counter()
    sent_lengths: list[int] = []
    cs_ratios: list[float] = []
    coherence_scores: list[float] = []
    record_details: list[dict[str, Any]] = []

    empty_count = 0
    malformed_count = 0
    devanagari_count = 0
    non_ascii_count = 0
    pii_count = 0
    artificial_marker_count = 0
    incoherent_turn_count = 0
    exact_dup_rows = 0
    norm_dup_rows = 0
    near_dup_count = 0

    # Inverted index over rare-ish 3-grams for fast near-duplicate detection.
    shingle_index: dict[str, list[int]] = defaultdict(list)
    seen_shingles: dict[int, set[str]] = {}
    seen_exact: set[str] = set()
    seen_norm: set[str] = set()

    for idx, rec in enumerate(records):
        text = rec.get("text")
        if not isinstance(text, str):
            malformed_count += 1
            record_details.append(
                {
                    "index": idx,
                    "id": rec.get("id", f"row_{idx}"),
                    "accepted": False,
                    "rejection_reasons": ["malformed_text"],
                }
            )
            continue
        stripped = text.strip()
        if not stripped:
            empty_count += 1
            record_details.append(
                {
                    "index": idx,
                    "id": rec.get("id", f"row_{idx}"),
                    "accepted": False,
                    "rejection_reasons": ["empty_text"],
                }
            )
            continue

        reasons: list[str] = []

        exact_norm = re.sub(r"\s+", " ", stripped.lower())
        exact_digest = hashlib.sha256(exact_norm.encode("utf-8")).hexdigest()
        exact_hashes[exact_digest] += 1
        is_exact_dup = exact_digest in seen_exact
        if is_exact_dup:
            exact_dup_rows += 1
            reasons.append("exact_duplicate")
        seen_exact.add(exact_digest)

        folded = _normalize_for_dedup(stripped)
        norm_digest = hashlib.sha256(folded.encode("utf-8")).hexdigest()
        norm_hashes[norm_digest] += 1
        is_norm_dup = (not is_exact_dup) and (norm_digest in seen_norm)
        if is_norm_dup:
            norm_dup_rows += 1
            reasons.append("normalized_duplicate")
        seen_norm.add(norm_digest)

        words = [w.lower() for w in _WORD_RE.findall(_STOP_CONTENT_RE.sub(" ", stripped))]
        vocab_all.update(words)

        if len(words) >= 6:
            opening_counts[" ".join(words[:6])] += 1
            ending_counts[" ".join(words[-6:])] += 1
        if len(words) >= 12:
            prefix_counts[" ".join(words[:12])] += 1
        for j in range(max(0, len(words) - 2)):
            ngram3_counts[" ".join(words[j : j + 3])] += 1
        for j in range(max(0, len(words) - 3)):
            ngram4_counts[" ".join(words[j : j + 4])] += 1

        category_counts[str(rec.get("category", "unknown"))] += 1
        if len(words) < 20:
            resp_len_buckets["short"] += 1
        elif len(words) <= 45:
            resp_len_buckets["medium"] += 1
        else:
            resp_len_buckets["long"] += 1

        users, assistants = _extract_role_lines(stripped)
        if assistants:
            aw = [w.lower() for w in _WORD_RE.findall(assistants[0])]
            if len(aw) >= 5:
                asst_opening_counts[" ".join(aw[:5])] += 1
                asst_ending_counts[" ".join(aw[-5:])] += 1
            skel = _template_skeleton(assistants[0])
            if skel:
                skeleton_counts[skel] += 1
        else:
            skel = _template_skeleton(stripped)
            if skel:
                skeleton_counts[skel] += 1

        if len(users) >= 2 and len(assistants) >= 2:
            mt_sig = f"{_template_skeleton(users[0])} || {_template_skeleton(assistants[0])}"
            multiturn_struct_counts[mt_sig] += 1

        # Near-duplicate detection using inverted index on 3-gram shingles.
        is_near_dup = False
        max_sim = 0.0
        if not is_exact_dup and not is_norm_dup and len(words) >= 10:
            sh = _shingles(words, size=3)
            cand_hits: Counter[int] = Counter()
            for gram in sh:
                for prev_idx in shingle_index.get(gram, ()):
                    cand_hits[prev_idx] += 1
            for prev_idx, overlap in cand_hits.most_common(12):
                if overlap < 2:
                    continue
                prev_sh = seen_shingles[prev_idx]
                union = len(sh) + len(prev_sh) - overlap
                sim = (overlap / union) if union > 0 else 0.0
                if sim > max_sim:
                    max_sim = sim
                if sim >= near_dup_threshold:
                    is_near_dup = True
                    break
            if is_near_dup:
                near_dup_count += 1
                reasons.append("near_duplicate")
            else:
                seen_shingles[idx] = sh
                for gram in sh:
                    if len(shingle_index[gram]) < 50:
                        shingle_index[gram].append(idx)

        sents = [s.strip() for s in _SENT_SPLIT_RE.split(stripped) if s.strip()]
        for s in sents:
            sent_lengths.append(len(_WORD_RE.findall(s)))

        has_dev = bool(_DEVANAGARI_RE.search(stripped))
        if has_dev:
            devanagari_count += 1
            reasons.append("devanagari_script")
        if _NON_ASCII_RE.search(stripped):
            non_ascii_count += 1
        has_pii = bool(_EMAIL_RE.search(stripped) or _PHONE_RE.search(stripped))
        if has_pii:
            pii_count += 1
            reasons.append("pii_pattern")
        if len(words) < 6:
            reasons.append("too_short")

        is_artificial = _is_artificial_marker_insertion(words)
        if is_artificial:
            artificial_marker_count += 1
            reasons.append("artificial_marker_insertion")

        hg_hits = sum(1 for w in words if w in _HINGLISH_MARKERS)
        cs_ratio = (hg_hits / len(words)) if words else 0.0
        cs_ratios.append(cs_ratio)

        # Basic turn coherence heuristic:
        #   - Multi-turn or Q/A should have non-empty assistant response
        #   - Response shouldn't be an unrelated stub or echo the user verbatim
        coh = 100.0
        if users and assistants:
            u_norm = _normalize_for_dedup(users[0])
            a_norm = _normalize_for_dedup(assistants[0])
            if not a_norm or len(a_norm.split()) < 3:
                coh -= 50.0
                reasons.append("incoherent_short_reply")
                incoherent_turn_count += 1
            elif u_norm == a_norm:
                coh -= 70.0
                reasons.append("assistant_echoes_user")
                incoherent_turn_count += 1
        elif users and not assistants:
            coh -= 60.0
            reasons.append("missing_assistant_reply")
            incoherent_turn_count += 1
        coherence_scores.append(_clamp(coh))

        record_details.append(
            {
                "index": idx,
                "id": rec.get("id", f"row_{idx}"),
                "category": rec.get("category"),
                "origin": rec.get("origin"),
                "word_count": len(words),
                "code_switch_marker_ratio": round(cs_ratio, 4),
                "max_near_dup_similarity": round(max_sim, 4),
                "skeleton": skel,
                "accepted": len(reasons) == 0,
                "rejection_reasons": reasons,
            }
        )

    valid_total = max(1, total - empty_count - malformed_count)
    total_words = sum(vocab_all.values())
    unique_words = len(vocab_all)
    ttr = (unique_words / total_words) if total_words else 0.0

    # Objective duplicate & repetition counts
    repeated_12_prefixes = sum(c - 1 for c in prefix_counts.values() if c > 1)
    repeated_openings = sum(c - 1 for c in opening_counts.values() if c > 1)
    repeated_endings = sum(c - 1 for c in ending_counts.values() if c > 1)
    repeated_asst_openings = sum(c - 1 for c in asst_opening_counts.values() if c > 1)
    repeated_asst_endings = sum(c - 1 for c in asst_ending_counts.values() if c > 1)
    excessive_skeleton_rows = sum(
        c - max_skeleton_repeats for c in skeleton_counts.values() if c > max_skeleton_repeats
    )
    repeated_skeleton_rows = sum(c - 1 for c in skeleton_counts.values() if c > 1)
    repeated_mt_structs = sum(c - 1 for c in multiturn_struct_counts.values() if c > 1)
    total_3grams = sum(ngram3_counts.values())
    unique_3grams = len(ngram3_counts)
    trigram_diversity = (unique_3grams / total_3grams) if total_3grams else 0.0
    max_opening_repeat = max(opening_counts.values(), default=0)
    max_ending_repeat = max(ending_counts.values(), default=0)
    max_asst_ending_repeat = max(asst_ending_counts.values(), default=0)

    # ---- Component scores (0..100) ----
    # 1. Vocabulary diversity: scaled TTR relative to corpus size (expect higher unique/word ratio
    #    on smaller corpora; still strongly penalize TTR < 0.05 on corpora of 1k-6k records).
    vocab_diversity_score = _clamp(round(min(1.0, ttr / 0.20) * 100.0, 2))

    # 2. Structural diversity: unique skeletons & unique 3-grams
    unique_skel_ratio = len(skeleton_counts) / valid_total
    structural_diversity_score = _clamp(
        round(
            (
                0.55 * min(1.0, unique_skel_ratio / 0.85)
                + 0.45 * min(1.0, trigram_diversity / 0.75)
            )
            * 100.0,
            2,
        )
    )

    # 3. Opening & ending diversity: penalize repeated record and assistant openings/endings
    open_end_dup_rate = (
        repeated_openings + repeated_endings + repeated_asst_openings + repeated_asst_endings
    ) / (4.0 * valid_total)
    opening_ending_diversity_score = _clamp(
        round((1.0 - min(1.0, open_end_dup_rate * 2.5)) * 100.0, 2)
    )

    # 4. Script compliance (objective)
    script_compliance_score = _clamp(round(((total - devanagari_count) / total) * 100.0, 2))

    # 5. Readability (basic sentence-length spread heuristic)
    avg_sent_len = round(sum(sent_lengths) / len(sent_lengths), 2) if sent_lengths else 0.0
    sent_min = min(sent_lengths) if sent_lengths else 0
    sent_max = max(sent_lengths) if sent_lengths else 0
    if sent_lengths:
        ideal_len = 1.0 - min(1.0, abs(avg_sent_len - 12.0) / 20.0)
        spread = min(1.0, (sent_max - sent_min) / 18.0)
        readability_score = _clamp(round((0.6 * ideal_len + 0.4 * spread) * 100.0, 2))
    else:
        readability_score = 0.0

    # 6. Code-switching naturalness indicator (subjective heuristic)
    #    Healthy corpora have mixed English-only, moderate Hinglish, and Hinglish-heavy rows.
    #    Penalize artificial marker stuffing.
    avg_cs = round(sum(cs_ratios) / len(cs_ratios), 4) if cs_ratios else 0.0
    moderate_rows = sum(1 for r in cs_ratios if 0.03 <= r <= 0.45)
    moderate_share = moderate_rows / valid_total
    artificial_rate = artificial_marker_count / valid_total
    cs_naturalness_score = _clamp(
        round(
            (
                0.7 * min(1.0, moderate_share / 0.75)
                + 0.3 * (1.0 - min(1.0, abs(avg_cs - 0.16) / 0.25))
            )
            * 100.0
            - artificial_rate * 60.0,
            2,
        )
    )

    # 7. Conversation coherence heuristic (subjective)
    conversation_coherence_score = (
        round(sum(coherence_scores) / len(coherence_scores), 2) if coherence_scores else 0.0
    )

    # ---- Explicit Penalties ----
    template_reuse_penalty = round(
        min(
            35.0,
            (repeated_skeleton_rows / valid_total) * 40.0
            + (repeated_12_prefixes / valid_total) * 20.0,
        ),
        2,
    )
    repetition_penalty = round(
        min(
            35.0,
            (repeated_asst_endings / valid_total) * 25.0
            + (repeated_asst_openings / valid_total) * 15.0
            + (repeated_mt_structs / valid_total) * 15.0,
        ),
        2,
    )
    dup_rate = (exact_dup_rows + norm_dup_rows + near_dup_count) / valid_total
    near_duplicate_penalty = round(min(40.0, dup_rate * 100.0), 2)
    artificial_marker_penalty = round(min(25.0, artificial_rate * 50.0), 2)

    base_score = (
        0.20 * vocab_diversity_score
        + 0.20 * structural_diversity_score
        + 0.15 * opening_ending_diversity_score
        + 0.15 * script_compliance_score
        + 0.10 * readability_score
        + 0.10 * cs_naturalness_score
        + 0.10 * conversation_coherence_score
    )
    total_penalty = (
        0.4 * template_reuse_penalty
        + 0.35 * repetition_penalty
        + 0.5 * near_duplicate_penalty
        + 0.5 * artificial_marker_penalty
    )
    overall_quality_score = round(_clamp(base_score - total_penalty), 2)

    # Category diversity (normalized Shannon entropy 0..100)
    n_cats = len(category_counts)
    if n_cats > 1 and total > 0:
        entropy = -sum((c / total) * math.log2(c / total) for c in category_counts.values())
        category_diversity_score = round((entropy / math.log2(n_cats)) * 100.0, 2)
    else:
        category_diversity_score = 0.0 if n_cats <= 1 else 100.0

    # Objective compliance score (script, PII, empty/malformed, exact dups)
    non_compliant = devanagari_count + pii_count + empty_count + malformed_count + exact_dup_rows
    objective_compliance_score = _clamp(round(((total - non_compliant) / total) * 100.0, 2))
    conversation_quality_heuristic = _clamp(
        round(0.5 * conversation_coherence_score + 0.5 * cs_naturalness_score, 2)
    )

    rng = random.Random(seed)
    review_sample = rng.sample(list(records), min(review_sample_size, len(records)))

    summary: dict[str, Any] = {
        "schema_version": 3,
        "honesty_note": "Automated heuristics only; do NOT prove human-level naturalness.",
        # Backward-compatible Phase 32 top-level keys
        "total_records": total,
        "empty_records": empty_count,
        "malformed_records": malformed_count,
        "exact_duplicate_rows": exact_dup_rows,
        "normalized_duplicate_rows": norm_dup_rows,
        "near_duplicate_rows_jaccard_075": near_dup_count,
        "near_duplicate_threshold": near_dup_threshold,
        "repeated_12word_prefix_rows": repeated_12_prefixes,
        "total_words": total_words,
        "unique_vocabulary_words": unique_words,
        "type_token_ratio": round(ttr, 5),
        "avg_sentence_words": avg_sent_len,
        "sentence_words_range": [sent_min, sent_max],
        "avg_hinglish_marker_ratio": avg_cs,
        "devanagari_contaminated_rows": devanagari_count,
        "non_ascii_rows": non_ascii_count,
        "roman_script_compliant_pct": script_compliance_score,
        "pii_pattern_rows": pii_count,
        "avg_heuristic_quality_score": overall_quality_score,
        "top_repeated_openings": [
            {"prefix": p, "count": c} for p, c in opening_counts.most_common(10) if c > 1
        ],
        "top_repeated_endings": [
            {"suffix": s, "count": c} for s, c in ending_counts.most_common(10) if c > 1
        ],
        "top_repeated_assistant_endings": [
            {"suffix": s, "count": c} for s, c in asst_ending_counts.most_common(10) if c > 1
        ],
        "top_repeated_skeletons": [
            {"skeleton": s, "count": c} for s, c in skeleton_counts.most_common(10) if c > 1
        ],
        "review_sample_size": len(review_sample),
        # Phase 33 structured sections separating objective vs subjective
        "objective_metrics": {
            "total_records": total,
            "empty_records": empty_count,
            "malformed_records": malformed_count,
            "exact_duplicate_rows": exact_dup_rows,
            "normalized_duplicate_rows": norm_dup_rows,
            "near_duplicate_rows": near_dup_count,
            "repeated_12word_prefix_rows": repeated_12_prefixes,
            "repeated_opening_rows": repeated_openings,
            "repeated_ending_rows": repeated_endings,
            "repeated_assistant_opening_rows": repeated_asst_openings,
            "repeated_assistant_ending_rows": repeated_asst_endings,
            "repeated_skeleton_rows": repeated_skeleton_rows,
            "excessive_skeleton_rows": excessive_skeleton_rows,
            "repeated_multiturn_structure_rows": repeated_mt_structs,
            "max_opening_repeat": max_opening_repeat,
            "max_ending_repeat": max_ending_repeat,
            "max_assistant_ending_repeat": max_asst_ending_repeat,
            "unique_vocabulary_words": unique_words,
            "total_words": total_words,
            "type_token_ratio": round(ttr, 5),
            "unique_trigram_ratio": round(trigram_diversity, 5),
            "unique_skeleton_ratio": round(unique_skel_ratio, 5),
            "devanagari_contaminated_rows": devanagari_count,
            "pii_pattern_rows": pii_count,
            "artificial_marker_rows": artificial_marker_count,
            "incoherent_turn_rows": incoherent_turn_count,
            "accepted_rows": sum(1 for d in record_details if d["accepted"]),
            "rejected_rows": sum(1 for d in record_details if not d["accepted"]),
        },
        "component_scores": {
            "structural_diversity_score": structural_diversity_score,
            "vocabulary_diversity_score": vocab_diversity_score,
            "opening_ending_diversity_score": opening_ending_diversity_score,
            "script_compliance_score": script_compliance_score,
            "readability_score": readability_score,
            "code_switching_naturalness_score": cs_naturalness_score,
            "conversation_coherence_score": conversation_coherence_score,
        },
        "penalties": {
            "template_reuse_penalty": template_reuse_penalty,
            "repetition_penalty": repetition_penalty,
            "near_duplicate_penalty": near_duplicate_penalty,
            "artificial_marker_penalty": artificial_marker_penalty,
        },
        "subjective_estimates": {
            "code_switching_naturalness_score": cs_naturalness_score,
            "conversation_coherence_score": conversation_coherence_score,
            "conversation_quality_heuristic": conversation_quality_heuristic,
            "overall_quality_score": overall_quality_score,
            "disclaimer": (
                "Heuristic estimates only. Manual human review is required before claiming "
                "naturalness or approving data for training."
            ),
        },
        "scores_v4": {
            "objective_compliance_score": objective_compliance_score,
            "structural_diversity_score": structural_diversity_score,
            "vocabulary_diversity_score": vocab_diversity_score,
            "conversation_quality_heuristic": conversation_quality_heuristic,
            "overall_heuristic_score": overall_quality_score,
        },
        "category_diversity": {
            "category_count": n_cats,
            "normalized_entropy_score": category_diversity_score,
            "counts": dict(category_counts),
        },
        "response_length_diversity": dict(resp_len_buckets),
        "top_repeated_3grams": [
            {"ngram": g, "count": c} for g, c in ngram3_counts.most_common(10) if c > 2
        ],
        "top_repeated_4grams": [
            {"ngram": g, "count": c} for g, c in ngram4_counts.most_common(10) if c > 2
        ],
        "semantic_embedding_available": False,
        "semantic_dedup_performed": False,
        "overall_quality_score": overall_quality_score,
        "_record_details": record_details,
    }
    return summary, review_sample


def filter_and_export_phase33(
    records: Sequence[dict[str, Any]],
    output_dir: Path,
    review_sample_size: int = 100,
    seed: int = 42,
    near_dup_threshold: float = 0.55,
) -> dict[str, Any]:
    """Run Phase 33 scoring and export accepted, rejected, manual review, and summary JSON."""
    summary, _ = score_corpus(
        records,
        review_sample_size=review_sample_size,
        seed=seed,
        near_dup_threshold=near_dup_threshold,
    )
    details: list[dict[str, Any]] = summary.pop("_record_details", [])
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()

    for detail in details:
        rec = dict(records[detail["index"]])
        if detail["accepted"]:
            accepted.append(rec)
        else:
            rec["rejection_reasons"] = detail["rejection_reasons"]
            rec["max_near_dup_similarity"] = detail.get("max_near_dup_similarity", 0.0)
            for reason in detail["rejection_reasons"]:
                reason_counts[reason] += 1
            rejected.append(rec)

    rng = random.Random(seed)
    manual_review = rng.sample(accepted, min(review_sample_size, len(accepted)))

    summary["rejection_reason_counts"] = dict(reason_counts)
    summary["accepted_count"] = len(accepted)
    summary["rejected_count"] = len(rejected)
    summary["manual_review_sample_size"] = len(manual_review)

    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "accepted_records.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        for row in accepted:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (output_dir / "rejected_records.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        for row in rejected:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (output_dir / "manual_review_sample.jsonl").open(
        "w", encoding="utf-8", newline="\n"
    ) as fh:
        for row in manual_review:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    (output_dir / "quality_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary


def check_cross_split_leakage(
    train_records: Sequence[dict[str, Any]],
    val_records: Sequence[dict[str, Any]],
    test_records: Sequence[dict[str, Any]],
    near_dup_threshold: float = 0.55,
) -> dict[str, Any]:
    """Verify exact and 3-gram near-duplicate leakage across train/val/test splits."""

    def _index_split(rows: Sequence[dict[str, Any]]) -> tuple[set[str], dict[str, list[set[str]]]]:
        exact: set[str] = set()
        inv: dict[str, list[set[str]]] = defaultdict(list)
        for rec in rows:
            txt = str(rec.get("text", "")).strip()
            if not txt:
                continue
            exact.add(hashlib.sha256(_normalize_for_dedup(txt).encode("utf-8")).hexdigest())
            words = [w.lower() for w in _WORD_RE.findall(_STOP_CONTENT_RE.sub(" ", txt))]
            if len(words) >= 10:
                sh = _shingles(words, size=3)
                for g in sh:
                    if len(inv[g]) < 40:
                        inv[g].append(sh)
        return exact, inv

    def _compare(
        ref_exact: set[str],
        ref_inv: dict[str, list[set[str]]],
        probe_rows: Sequence[dict[str, Any]],
    ) -> tuple[int, int]:
        exact_hits = 0
        near_hits = 0
        for rec in probe_rows:
            txt = str(rec.get("text", "")).strip()
            if not txt:
                continue
            digest = hashlib.sha256(_normalize_for_dedup(txt).encode("utf-8")).hexdigest()
            if digest in ref_exact:
                exact_hits += 1
                continue
            words = [w.lower() for w in _WORD_RE.findall(_STOP_CONTENT_RE.sub(" ", txt))]
            if len(words) < 10:
                continue
            sh = _shingles(words, size=3)
            seen_candidates: set[int] = set()
            matched = False
            for g in sh:
                for cand in ref_inv.get(g, ()):
                    cid = id(cand)
                    if cid in seen_candidates:
                        continue
                    seen_candidates.add(cid)
                    inter = len(sh & cand)
                    union = len(sh) + len(cand) - inter
                    if union > 0 and (inter / union) >= near_dup_threshold:
                        matched = True
                        break
                if matched:
                    break
            if matched:
                near_hits += 1
        return exact_hits, near_hits

    tr_exact, tr_inv = _index_split(train_records)
    va_exact, va_inv = _index_split(val_records)

    tv_e, tv_n = _compare(tr_exact, tr_inv, val_records)
    tt_e, tt_n = _compare(tr_exact, tr_inv, test_records)
    vt_e, vt_n = _compare(va_exact, va_inv, test_records)

    return {
        "near_dup_threshold": near_dup_threshold,
        "semantic_embedding_checked": False,
        "exact_overlap": {"train_val": tv_e, "train_test": tt_e, "val_test": vt_e},
        "near_duplicate_leakage": {"train_val": tv_n, "train_test": tt_n, "val_test": vt_n},
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score Roman Hinglish corpus quality (Phase 33).")
    parser.add_argument(
        "--inputs",
        nargs="+",
        type=Path,
        default=[
            Path("data/synthetic/hinglish/pilot_500.jsonl"),
            Path("data/synthetic/hinglish/pilot_5000.jsonl"),
        ],
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/audits/hinglish/phase33"),
    )
    parser.add_argument("--review-sample", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--near-dup-threshold", type=float, default=0.55)
    parser.add_argument(
        "--phase33-export",
        action="store_true",
        help="Export accepted, rejected, and manual_review_sample JSONL files.",
    )
    args = parser.parse_args(argv)

    records: list[dict[str, Any]] = []
    for p in args.inputs:
        records.extend(_read_jsonl(p))

    if args.phase33_export:
        summary = filter_and_export_phase33(
            records,
            output_dir=args.output_dir,
            review_sample_size=args.review_sample,
            seed=args.seed,
            near_dup_threshold=args.near_dup_threshold,
        )
        print(
            f"Phase 33 Quality | total={summary['total_records']} | "
            f"accepted={summary['accepted_count']} | rejected={summary['rejected_count']} | "
            f"ttr={summary['type_token_ratio']} | overall={summary['overall_quality_score']} | "
            f"reasons={summary['rejection_reason_counts']}"
        )
        return 0

    summary, review = score_corpus(
        records,
        review_sample_size=args.review_sample,
        seed=args.seed,
        near_dup_threshold=args.near_dup_threshold,
    )
    summary.pop("_record_details", None)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = args.output_dir / "quality_summary.json"
    review_path = args.output_dir / "review_sample_100.jsonl"

    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    with review_path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in review:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(
        f"Quality | total={summary['total_records']} | "
        f"exact_dups={summary['exact_duplicate_rows']} | "
        f"near_dups={summary['near_duplicate_rows_jaccard_075']} | "
        f"ttr={summary['type_token_ratio']} | "
        f"devanagari={summary['devanagari_contaminated_rows']} | "
        f"pii={summary['pii_pattern_rows']} | overall={summary['overall_quality_score']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
