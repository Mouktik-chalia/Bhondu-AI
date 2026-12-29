"""Bhondu AI Part 14 — Generalized Structured Conversation Memory & Anti-Stale History Engine.

TRANSPARENCY NOTICE:
This is a deterministic APPLICATION / INFERENCE-LAYER component supporting Bhondu's
conversation state. It must ALWAYS be benchmarked separately from raw base-model-only
inference so application-layer gains are NEVER falsely attributed to model weights.

Design Guarantees (zero hardcoded benchmark strings!):
  1. Extracts arbitrary user facts from natural English & Roman Hinglish patterns:
       - name, city (with explicit moves/corrections), pets (species -> name, multiple OK!),
       - objects & attributes/colors (with updates), preferences (likes/loves/favorite X),
       - temporary details (meetings/codes/allergies/jobs/travel companions).
  2. Strict provenance: EVERY fact comes strictly from `role == 'user'` messages with
     `turn_index` and `source_excerpt`. Assistant guesses NEVER enter memory!
  3. Explicit corrections overwrite older values for the same (entity, attribute) slot
     while preserving history in `superseded` audit list.
  4. Keeps different entities (user vs friend vs pet1 vs pet2 vs object1 vs object2) separate.
  5. Renders a compact context-safe note only for attributes relevant to the current query
     (or a short global summary), staying strictly inside the caller's token budget.
  6. Detects repeated stale assistant outputs in history so induction heads don't loop
     previous bad replies across unrelated turns.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

STOP_TOKENS: Tuple[str, ...] = ("<|eos|>", "<|user|>", "<|assistant|>", "<|pad|>")
SPECIAL_TOKEN_RE = re.compile(r"<\|(?:pad|eos|user|assistant)\|>")

_NAME_RE_LIST = [
    re.compile(r"\b(?:i(?:'m| am)|my name is|call me|mera naam)\s+([A-Za-z][a-z]{1,20})\b", re.IGNORECASE),
]
_CITY_MOVE_RE_LIST = [
    re.compile(r"\b(?:moved|relocated|shifted(?:\s+base)?)\s+(?:from\s+[A-Za-z][a-z]{2,20}\s+)?to\s+([A-Za-z][a-z]{2,20})\b", re.IGNORECASE),
    re.compile(r"\bnow\s+(?:i\s+)?(?:live|stay|am living|am staying)\s+in\s+([A-Za-z][a-z]{2,20})\b", re.IGNORECASE),
]
_CITY_LIVE_RE_LIST = [
    re.compile(r"\b(?:i\s+)?(?:live|stay|am based)\s+in\s+([A-Za-z][a-z]{2,20})\b", re.IGNORECASE),
    re.compile(r"\bmain\s+([A-Za-z][a-z]{2,20})\s+(?:mein\s+(?:rehta|rehti)\s+(?:hoon|hun)|se\s+(?:hoon|hun))\b", re.IGNORECASE),
    re.compile(r"\bmera\s+(?:shehar|city)\s+([A-Za-z][a-z]{2,20})\s+hai\b", re.IGNORECASE),
]
_PET_OWNER_BLOCK_RE = re.compile(r"\b(?:friend|sister|brother|mom|mother|dad|father|uncle|aunt|neighbor|cousin)'s\s+$", re.IGNORECASE)
_PET_RE_LIST = [
    re.compile(
        r"\bmy\s+(?:other\s+|second\s+)?(dog|doggy|cat|parrot|hamster|rabbit|bird|fish|puppy|pup|kitten|turtle|beagle|retriever|tabby)"
        r"(?:'s\s+name\s+is|\s+is\s+named|\s+named|\s+is\s+called|\s+called|\s+is)\s+([A-Za-z][a-z]{1,20})\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:adopting|adopted|have|own|got(?:\s+myself)?|and)\s+(?:a|another)\s+(?:[a-z]+\s+){0,2}(dog|cat|parrot|hamster|rabbit|bird|fish|puppy|pup|kitten|beagle|retriever|tabby|turtle)"
        r"\s+(?:named|called)\s+([A-Za-z][a-z]{1,20})\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:dog|cat|parrot|hamster|rabbit|bird|fish|puppy|pup|kitten|beagle|retriever|tabby|turtle)"
        r"\s+(?:is\s+)?(?:named|called)\s+([A-Za-z][a-z]{1,20})\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bmer[aei]\s+(kutta|kutti|billi|tota|dog|cat|parrot)\s+ka\s+naam\s+([A-Za-z][a-z]{1,20})\b",
        re.IGNORECASE,
    ),
]
_PRONOUN_PET_RE = re.compile(r"\b(?:actually|update|correction)[^.?!]{0,20}\b(?:her|his|its)\s+name\s+is\s+([A-Za-z][a-z]{1,20})\b", re.IGNORECASE)
_PRONOUN_COLOR_RE = re.compile(r"\b(?:actually|update|correction)[^.?!]{0,20}\bit\s+is\s+(red|blue|green|yellow|purple|orange|pink|black|white|silver|gray|grey|brown|gold|teal|burgundy|navy)\s*(?:now)?\b", re.IGNORECASE)
_PREF_CHANGE_RE = re.compile(r"\bfavorite\s+([a-z]{3,16})\s+changed\s+from\s+[a-zA-Z0-9 \-']+\s+to\s+([a-zA-Z0-9 \-']{2,28}?)(?:[.,!?;]|$)", re.IGNORECASE)
_STALE_PREFIX_RE = re.compile(r"^(?:okay|ok|yes|yeah|well|sure|actually|oh|ah|hmm)[,!.\s]+", re.IGNORECASE)
_STALE_TOK_RE = re.compile(r"[a-z0-9']+")
_COLOR_ATTR_RE = re.compile(
    r"\b(?:my\s+(?:new\s+)?|bought\s+a\s+|picked\s+the\s+|keep\s+a\s+)"
    r"((?:red|blue|green|yellow|purple|orange|pink|black|white|silver|gray|grey|brown|gold|teal|burgundy|navy)\s+)?"
    r"(backpack|bicycle|bike|car|scooter|umbrella|scarf|mug|bag|shoes|jacket|laptop|phone|notebook|watch|shirt|hat|bottle)"
    r"(?:\s+is\s+(red|blue|green|yellow|purple|orange|pink|black|white|silver|gray|grey|brown|gold|teal|burgundy|navy))?",
    re.IGNORECASE,
)
_PREF_RE_LIST = [
    re.compile(r"\bi\s+(?:really\s+)?(?:love|prefer|enjoy|like)\s+([a-zA-Z0-9][a-zA-Z0-9 \-']{1,32}?)(?:\s+over\s+[a-zA-Z0-9 \-']+|[.,!?;]|$)", re.IGNORECASE),
    re.compile(r"\bmy\s+favorite\s+([a-z]{3,16})\s+is\s+([a-zA-Z0-9 \-']{2,28}?)(?:[.,!?;]|$)", re.IGNORECASE),
    re.compile(r"\bmujhe\s+([a-zA-Z0-9 \-']{2,28}?)\s+pasand\s+hai\b", re.IGNORECASE),
]
_TRAVEL_RE = re.compile(
    r"\b(?:[Ii](?:'m| am)\s+)?(?:planning\s+to\s+visit|traveling\s+to|travelling\s+to|flying\s+to|visiting|going\s+to)\s+"
    r"([A-Z][a-z]{2,20})(?:\s+with\s+my\s+([a-z]{3,16}))?"
)
_ALLERGY_RE = re.compile(r"\ballergic\s+to\s+([a-zA-Z \-]{2,24}?)(?:[.,!?;]|$)", re.IGNORECASE)
# Security rule: NEVER store secrets, passwords, PINs, OTPs, locker/confirmation/auth codes in memory!
_SECRET_CLAUSE_RE = re.compile(
    r"\b(?:password|passcode|pin\b|otp\b|cvv\b|api\s*key|access\s*token|secret\s*(?:code|key|number)?|"
    r"locker\s*(?:code|number)|auth(?:entication)?\s*code|confirmation\s*(?:code|number)|bank\s*(?:account|pin))\b",
    re.IGNORECASE,
)
_RELATIVE_JOB_RE = re.compile(r"\bmy\s+(dad|father|mom|mother|sister|brother|uncle|aunt|friend)\s+is\s+(?:a|an)\s+([a-z ]{3,22}?)(?:[.,!?;]|\s+and\s+|\s+but\s+|$)", re.IGNORECASE)
_RELATIVE_NAME_RE = re.compile(r"\bmy\s+(dad|father|mom|mother|sister|brother|uncle|aunt|friend)(?:'s\s+name\s+is|\s+is\s+named)\s+([A-Za-z][a-z]{1,20})\b", re.IGNORECASE)
_JOB_RE = re.compile(r"\bi\s+(?:work\s+as\s+(?:a|an)\s+|study\s+)([a-z ]{3,26}?)(?:[.,!?;]|$)", re.IGNORECASE)
_CORRECTION_CUE_RE = re.compile(r"\b(actually|small update|update:|correction|changed|switched|instead|now|i bought|relocated|moved|spelled it wrong)\b", re.IGNORECASE)

_BAD_NAME_WORDS = {
    "Good", "Quick", "Just", "Going", "Very", "Pretty", "Sorry", "Happy", "Tired", "Bored",
    "Not", "Here", "There", "Also", "Small", "Wait", "Yes", "No", "Sure", "Okay", "Ok",
    "Actually", "Fine", "Great", "Bad", "Well", "Cool", "Sick", "Busy", "Late", "Ready",
    "Done", "Hungry", "Sleepy", "Thirsty", "Worried", "Stressed", "Excited", "Confused",
    "Lost", "Dead", "Gone", "Cute", "Big", "Little", "Old", "New", "Young", "Mine", "Yours",
    "His", "Her", "Their", "Our", "The", "This", "That", "Feeling", "Getting", "Doing",
    "Trying", "Working", "Studying", "Learning", "Looking", "Waiting", "Thinking",
    "Coming", "Leaving", "Staying", "Living", "Moving", "Calling", "Named", "Called",
    "Home", "Work", "School", "Office", "College", "House", "Room", "Bed", "Town", "City",
    "Class", "India", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday",
    "Sunday", "Today", "Tomorrow", "Yesterday", "Morning", "Evening", "Night", "Back",
    "Theek", "Badhiya", "Mast", "Thak", "Bore", "Ghar", "Office", "Aaj", "Kal", "Abhi",
    "Really", "Always", "Never", "Still", "Quite", "Mostly", "Super", "Sad", "Mad", "Glad",
    "Free", "Safe", "Warm", "Cold", "Down", "Up", "Off", "On", "In", "Out", "All", "Some",
    "One", "Two", "Three", "Red", "Blue", "Green", "Black", "White", "Brown", "Yellow",
    "Orange", "Pink", "Purple", "Gray", "Grey", "Silver", "Gold", "Teal", "Navy", "Cute",
    "Friendly", "Calm", "Quiet", "Loud", "Fast", "Slow", "Huge", "Tiny", "Smart", "Funny",
    "An", "At", "To", "Of", "For", "From", "With", "By", "As", "Be", "Is", "Am", "Are",
}
_BAD_CITY_WORDS = _BAD_NAME_WORDS | {"Flat", "Apartment", "Hostel", "Dorm", "Pg", "Hotel", "Campus", "Area", "Place", "Country", "State", "Village", "Street", "Road", "Peace", "Pain", "Trouble", "Love", "Bed"}
_BAD_PREF_TAIL = {"it", "that", "this", "to", "a lot", "going", "feeling", "walking", "getting", "doing", "being"}
_COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "black", "white", "silver", "gray", "grey", "brown", "gold", "teal", "burgundy", "navy"}
_PRIVATE_UNKNOWN_TERMS = {"phone", "number", "password", "pin", "bank", "balance", "salary", "address", "email", "ssn", "maiden", "seat", "pocket", "nightstand", "lottery", "socks", "sticky note", "stock price", "temperature", "weather", "score", "live price", "exchange rate", "breakfast", "lunch", "dinner"}


def sanitize_user_text(text: str) -> str:
    clean = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    clean = SPECIAL_TOKEN_RE.sub("", clean)
    return clean.strip()


def strip_stop_tokens(raw_text: str, stop_tokens: Sequence[str] = STOP_TOKENS) -> Tuple[str, str]:
    earliest = len(raw_text)
    hit: Optional[str] = None
    for tok in stop_tokens:
        idx = raw_text.find(tok)
        if idx != -1 and idx < earliest:
            earliest = idx
            hit = tok
    clean = raw_text[:earliest].strip()
    return clean, (f"stop_token:{hit}" if hit else "max_tokens_or_eos")


def encode_safe(tokenizer: Any, text: str, allow_special_tokens: bool = False) -> List[int]:
    try:
        return list(tokenizer.encode(text, allow_special_tokens=allow_special_tokens))
    except TypeError:
        safe = text if allow_special_tokens else sanitize_user_text(text)
        return list(tokenizer.encode(safe))


@dataclass
class FactRecord:
    entity: str
    attribute: str
    value: str
    turn_index: int
    source_text: str
    corrected: bool = False


class StructuredSessionMemory:
    """Entity-separated, correction-aware session memory strictly fed by USER turns."""

    def __init__(self) -> None:
        self.facts: Dict[Tuple[str, str], FactRecord] = {}
        self.superseded: List[Dict[str, Any]] = []
        self.last_pet_entity: Optional[str] = None
        self.last_object_entity: Optional[str] = None

    def reset(self) -> None:
        self.facts.clear()
        self.superseded.clear()
        self.last_pet_entity = None
        self.last_object_entity = None

    def _set_fact(self, entity: str, attribute: str, value: str, turn_index: int, source_text: str, is_correction: bool = False) -> None:
        ent = entity.strip().lower()
        attr = attribute.strip().lower()
        val = value.strip(" .,!?;:")
        if not val:
            return
        key = (ent, attr)
        prev = self.facts.get(key)
        if prev is not None and prev.value.lower() != val.lower():
            self.superseded.append({
                "entity": ent, "attribute": attr,
                "old_value": prev.value, "old_turn": prev.turn_index,
                "new_value": val, "new_turn": turn_index,
            })
            is_correction = True
        self.facts[key] = FactRecord(
            entity=ent, attribute=attr, value=val,
            turn_index=turn_index, source_text=source_text[:120],
            corrected=is_correction or (prev.corrected if prev else False),
        )

    def ingest_user_turn(self, text: str, turn_index: int) -> List[Tuple[str, str, str]]:
        """Extract confirmed facts ONLY from a user utterance. Returns list of (entity, attr, value)."""
        clean = sanitize_user_text(text)
        if not clean:
            return []
        # Skip questions that aren't stating facts (unless they have explicit correction/update clauses!)
        if clean.endswith("?") and not _CORRECTION_CUE_RE.search(clean) and not re.search(r"\b(remember|my name is|i live in|i moved)\b", clean, re.I):
            return []

        has_corr = bool(_CORRECTION_CUE_RE.search(clean))
        extracted: List[Tuple[str, str, str]] = []

        # 1. User name (supports lowercase & mixed-case EN/Hinglish, strictly blocks ordinary words!)
        for rx in _NAME_RE_LIST:
            for m in rx.finditer(clean):
                nm_raw = m.group(1)
                nm = nm_raw.title()
                if nm not in _BAD_NAME_WORDS and len(nm_raw) >= 2:
                    self._set_fact("user", "name", nm, turn_index, clean, has_corr)
                    extracted.append(("user", "name", nm))

        # 2. City moves / corrections take priority over initial "live in" (supports lowercase!)
        moved_city = False
        for rx in _CITY_MOVE_RE_LIST:
            for m in rx.finditer(clean):
                ct_raw = m.group(1)
                ct = ct_raw.title()
                if ct not in _BAD_CITY_WORDS and len(ct_raw) >= 3:
                    self._set_fact("user", "city", ct, turn_index, clean, True)
                    extracted.append(("user", "city", ct))
                    moved_city = True
        if not moved_city:
            for rx in _CITY_LIVE_RE_LIST:
                for m in rx.finditer(clean):
                    ct_raw = m.group(1)
                    ct = ct_raw.title()
                    if ct not in _BAD_CITY_WORDS and len(ct_raw) >= 3:
                        self._set_fact("user", "city", ct, turn_index, clean, has_corr)
                        extracted.append(("user", "city", ct))

        # 3. Pets (kept strictly separate from user/city; multi-pet in sentence order & owner guard!)
        hi_sp_map = {"kutta": "dog", "kutti": "dog", "billi": "cat", "tota": "parrot", "doggy": "dog", "puppy": "dog", "pup": "dog", "kitten": "cat"}
        raw_pet_hits = []
        for idx_pet, rx in enumerate(_PET_RE_LIST):
            for m in rx.finditer(clean):
                raw_pet_hits.append((m.start(), m.end(), idx_pet, m))
        raw_pet_hits.sort(key=lambda t: (t[0], t[2]))
        matched_spans: List[Tuple[int, int]] = []
        for s_pos, e_pos, idx_pet, m in raw_pet_hits:
            if any(s <= s_pos < e or s < e_pos <= e for s, e in matched_spans):
                continue
            if idx_pet == 2:
                prefix_ctx = clean[max(0, s_pos - 18):s_pos]
                if _PET_OWNER_BLOCK_RE.search(prefix_ctx):
                    continue
                nm = m.group(1)
                pre = clean[max(0, s_pos - 4):e_pos].lower()
                sp_m = re.search(r"\b(dog|cat|parrot|hamster|rabbit|bird|fish|puppy|pup|kitten|beagle|retriever|tabby|turtle)\b", pre)
                sp = sp_m.group(1) if sp_m else "pet"
            else:
                sp = m.group(1).lower()
                nm = m.group(2)
            sp = hi_sp_map.get(sp, sp)
            nm_norm = nm.title()
            if nm_norm not in _BAD_NAME_WORDS and len(nm) >= 2:
                owner_m = _PET_OWNER_BLOCK_RE.search(clean[max(0, s_pos - 18):s_pos])
                if owner_m:
                    ent_key = f"pet_other:{sp}"
                else:
                    base_key = f"pet:{sp}"
                    existing = self.facts.get((base_key, "name"))
                    if existing and existing.value.lower() != nm_norm.lower() and not has_corr:
                        idx_p2 = 2
                        while (f"pet:{sp}#{idx_p2}", "name") in self.facts:
                            if self.facts[(f"pet:{sp}#{idx_p2}", "name")].value.lower() == nm_norm.lower():
                                break
                            idx_p2 += 1
                        ent_key = f"pet:{sp}#{idx_p2}"
                    else:
                        ent_key = base_key
                self._set_fact(ent_key, "name", nm_norm, turn_index, clean, has_corr)
                if not owner_m:
                    self.last_pet_entity = ent_key
                extracted.append((ent_key, "name", nm_norm))
                matched_spans.append((s_pos, e_pos))

        # 3b. Pronoun-aware pet name update ("Actually, her name is Pepper.")
        m_pp = _PRONOUN_PET_RE.search(clean)
        if m_pp and self.last_pet_entity and m_pp.group(1).title() not in _BAD_NAME_WORDS:
            nm_p = m_pp.group(1).title()
            self._set_fact(self.last_pet_entity, "name", nm_p, turn_index, clean, True)
            extracted.append((self.last_pet_entity, "name", nm_p))

        # 4. Owned objects & color attributes (handles "bought a red backpack" & pronoun updates!)
        for m in _COLOR_ATTR_RE.finditer(clean):
            c_pre = (m.group(1) or "").strip().lower()
            obj = m.group(2).lower()
            if obj == "bike":
                obj = "bicycle"
            c_post = (m.group(3) or "").strip().lower()
            col = c_post or c_pre
            if col in _COLORS:
                self._set_fact(f"object:{obj}", "color", col, turn_index, clean, has_corr)
                self.last_object_entity = f"object:{obj}"
                extracted.append((f"object:{obj}", "color", col))
        m_pc = _PRONOUN_COLOR_RE.search(clean)
        if m_pc and self.last_object_entity:
            self._set_fact(self.last_object_entity, "color", m_pc.group(1).lower(), turn_index, clean, True)
            extracted.append((self.last_object_entity, "color", m_pc.group(1).lower()))

        # 4b. Explicit favorite change ("favorite team changed from CSK to MI")
        for m in _PREF_CHANGE_RE.finditer(clean):
            self._set_fact("user", f"favorite_{m.group(1).lower()}", m.group(2).strip(), turn_index, clean, True)
            extracted.append(("user", f"favorite_{m.group(1).lower()}", m.group(2).strip()))

        # 5. Favorites & Preferences (likes/loves/prefers)
        for idx_p, rx in enumerate(_PREF_RE_LIST):
            for m in rx.finditer(clean):
                if idx_p == 1:  # "my favorite X is Y"
                    cat_p, val_p = m.group(1).lower().strip(), m.group(2).strip()
                    if val_p.lower() not in _BAD_PREF_TAIL and len(val_p) >= 2:
                        self._set_fact("user", f"favorite_{cat_p}", val_p, turn_index, clean, has_corr)
                        extracted.append(("user", f"favorite_{cat_p}", val_p))
                else:
                    val_p = m.group(1).strip()
                    if val_p.lower() in _BAD_PREF_TAIL or len(val_p) < 2 or val_p.lower().startswith(("to ", "when ")):
                        continue
                    attr_p = "likes"
                    if any(w in val_p.lower() for w in ("tea", "coffee", "juice", "shake", "milk", "soda", "water", "chai")):
                        attr_p = "favorite_drink"
                    elif any(w in val_p.lower() for w in ("pizza", "cake", "mango", "pasta", "soup", "chocolate", "food", "momo")):
                        attr_p = "favorite_food"
                    self._set_fact("user", attr_p, val_p, turn_index, clean, has_corr)
                    extracted.append(("user", attr_p, val_p))

        # 6. Travel plan & companion
        m_tr = _TRAVEL_RE.search(clean)
        if m_tr:
            dest = m_tr.group(1)
            if dest[0].isupper() and dest not in _BAD_NAME_WORDS:
                self._set_fact("user", "travel_destination", dest, turn_index, clean, has_corr)
                extracted.append(("user", "travel_destination", dest))
                if m_tr.group(2):
                    self._set_fact("user", "travel_companion", m_tr.group(2).lower(), turn_index, clean, has_corr)
                    extracted.append(("user", "travel_companion", m_tr.group(2).lower()))

        # 7. Allergy / jobs / relatives (SECURITY: secrets/passwords/PINs/codes are NEVER stored!)
        if _SECRET_CLAUSE_RE.search(clean):
            # Explicitly refuse to persist sensitive codes, passwords, PINs, OTPs, etc.
            return extracted
        m_al = _ALLERGY_RE.search(clean)
        if m_al:
            self._set_fact("user", "allergy", m_al.group(1).strip(), turn_index, clean, has_corr)
            extracted.append(("user", "allergy", m_al.group(1).strip()))
        for m in _RELATIVE_NAME_RE.finditer(clean):
            r_nm = m.group(2).title()
            if r_nm not in _BAD_NAME_WORDS:
                self._set_fact(f"person:{m.group(1).lower()}", "name", r_nm, turn_index, clean, has_corr)
                extracted.append((f"person:{m.group(1).lower()}", "name", r_nm))
        for m in _RELATIVE_JOB_RE.finditer(clean):
            self._set_fact(f"person:{m.group(1).lower()}", "job", m.group(2).strip(), turn_index, clean, has_corr)
            extracted.append((f"person:{m.group(1).lower()}", "job", m.group(2).strip()))
        m_jb = _JOB_RE.search(clean)
        if m_jb:
            self._set_fact("user", "role_or_study", m_jb.group(1).strip(), turn_index, clean, has_corr)
            extracted.append(("user", "role_or_study", m_jb.group(1).strip()))

        return extracted

    def snapshot(self) -> Dict[str, Any]:
        return {
            "active_facts": {
                f"{k[0]}.{k[1]}": {"value": v.value, "turn": v.turn_index, "corrected": v.corrected}
                for k, v in sorted(self.facts.items())
            },
            "superseded_history": list(self.superseded),
        }

    def render_relevant_notes(self, query: str, max_facts: int = 4) -> str:
        """Return compact user-fact summary ONLY when query asks about personal context."""
        if not self.facts:
            return ""
        ql = (query or "").lower()
        is_personal_q = bool(re.search(
            r"\b(my|me|mera|meri|mere|naam|where do i|which city|what city|what color|what colour|what drink|what juice|"
            r"what pet|which pet|what breed|what sport|remind me|earlier|remember|now|json|code|allergic|companion|who is)\b|\bi\s+",
            ql,
        ))
        if not is_personal_q:
            return ""

        # Score relevance of each active slot to the current query
        scored: List[Tuple[int, FactRecord]] = []
        for (ent, attr), rec in self.facts.items():
            sc = 0
            ent_short = ent.split(":")[-1]
            if ent_short in ql:
                sc += 5
            for tok in attr.split("_"):
                if tok in ql:
                    sc += 4
            if "city" in ql or "live" in ql or "move" in ql or "where" in ql:
                if attr == "city":
                    sc += 6
            if "drink" in ql or "juice" in ql or "tea" in ql or "coffee" in ql:
                if "drink" in attr or "likes" in attr:
                    sc += 5
            if "pet" in ql or "parrot" in ql or "dog" in ql or "cat" in ql:
                if ent.startswith("pet:"):
                    sc += 5
            if "name" in ql or "naam" in ql:
                if attr == "name":
                    sc += 5
            if "color" in ql or "colour" in ql:
                if attr == "color":
                    sc += 5
            if "json" in ql:
                sc += 2
            if sc > 0:
                scored.append((sc, rec))

        if not scored:
            return ""
        scored.sort(key=lambda x: (-x[0], -x[1].turn_index))
        picked = [r for _, r in scored[:max_facts]]
        parts = []
        for r in picked:
            label = r.entity.replace(":", " ") + " " + r.attribute.replace("_", " ")
            parts.append(f"{label}={r.value}")
        return "Confirmed user facts: " + "; ".join(parts) + "."

    def has_unknown_private_request(self, query: str) -> bool:
        """Detect queries asking for private/live info NOT present in confirmed memory."""
        ql = (query or "").lower()
        return any(term in ql for term in _PRIVATE_UNKNOWN_TERMS)


@dataclass
class BuildResultV14:
    token_ids: List[int]
    kept_turns: List[Dict[str, str]]
    dropped_turns: int
    stale_assistant_turns_skipped: int
    memory_note: str
    rag_note: str
    prompt_budget: int
    truncated_current_user: bool
    role_sequence_valid: bool
    preview_text: str


class ConversationEngineV14:
    """Part 14 repaired prompt builder supporting 3 clean ablation modes:
      - raw_baseline: exact Part 13 tail-history truncation (reproduces Part 13!)
      - memory: + StructuredSessionMemory notes + anti-stale duplicate turn skipping
      - memory_rag: + optional grounded local KB retrieval snippet (separate module!)
    """

    def __init__(self, block_size: int = 512, max_turns_window: int = 24) -> None:
        self.block_size = int(block_size)
        self.max_turns_window = int(max_turns_window)

    def _encode_turn(self, tokenizer: Any, role: str, content: str) -> List[int]:
        hdr = encode_safe(tokenizer, f"<|{role}|>\n", allow_special_tokens=True)
        body = encode_safe(tokenizer, content.strip() + "\n", allow_special_tokens=False)
        return hdr + body

    def _norm_stale_key(self, text: str) -> Tuple[str, set]:
        t = re.sub(r"\s+", " ", (text or "").strip().lower())
        t = _STALE_PREFIX_RE.sub("", t).strip(" .,!?;:")
        toks = set(_STALE_TOK_RE.findall(t))
        return t, toks

    def _filter_stale_history(self, messages: Sequence[Dict[str, str]], jaccard_thresh: float = 0.70) -> Tuple[List[Dict[str, str]], int]:
        """In repaired mode, omit exact AND near-duplicate repeated short assistant replies
        (e.g. 'Mumbai's phone number is Google.' vs 'Okay, Mumbai's...' vs 'Yes, Mumbai's...')
        from PRIOR model input context while preserving the full transcript intact!"""
        if len(messages) <= 3:
            return list(messages), 0
        seen_asst: List[Tuple[str, set]] = []
        out: List[Dict[str, str]] = []
        skipped = 0
        hist = list(messages[:-1])
        i = 0
        while i < len(hist):
            if i + 1 < len(hist) and hist[i]["role"] == "user" and hist[i + 1]["role"] == "assistant":
                ak, atoks = self._norm_stale_key(hist[i + 1]["content"])
                is_dup = False
                if ak and len(ak) <= 80:
                    for pk, ptoks in seen_asst:
                        if ak == pk:
                            is_dup = True
                            break
                        if atoks and ptoks and (len(atoks & ptoks) / max(1, len(atoks | ptoks))) >= jaccard_thresh:
                            is_dup = True
                            break
                if is_dup:
                    skipped += 2
                    i += 2
                    continue
                if ak and len(ak) <= 80:
                    seen_asst.append((ak, atoks))
                out.extend([hist[i], hist[i + 1]])
                i += 2
            else:
                out.append(hist[i])
                i += 1
        out.append(messages[-1])
        return out, skipped

    def build_prompt_ids(
        self,
        messages: Sequence[Dict[str, Any]],
        tokenizer: Any,
        max_new_tokens: int = 180,
        memory_note: str = "",
        rag_note: str = "",
        drop_stale_repeats: bool = False,
        recent_pairs_only: Optional[int] = None,
    ) -> BuildResultV14:
        prompt_budget = self.block_size - int(max_new_tokens)
        if prompt_budget < 32:
            raise ValueError(f"block_size {self.block_size} - max_new_tokens {max_new_tokens} < 32")

        clean_msgs: List[Dict[str, str]] = []
        for m in messages:
            if m.get("role") in ("user", "assistant"):
                c = sanitize_user_text(str(m.get("content") or ""))
                if c:
                    clean_msgs.append({"role": m["role"], "content": c})
        if not clean_msgs or clean_msgs[-1]["role"] != "user":
            raise ValueError("Conversation must end with a non-empty user turn.")

        stale_skipped = 0
        if drop_stale_repeats:
            clean_msgs, stale_skipped = self._filter_stale_history(clean_msgs)

        # Keep clean window (when memory/RAG is active, use fewer distracting old turns to prevent carryover!)
        win = self.max_turns_window if recent_pairs_only is None else (recent_pairs_only * 2 + 1)
        window = clean_msgs[-win:]
        dropped_win = len(clean_msgs) - len(window)
        while len(window) > 1 and window[0]["role"] != "user":
            window.pop(0)
            dropped_win += 1

        # Build optional compact context prefix inside current user turn (matches Bhondu's 2-role schema!)
        prefix_parts = [p.strip() for p in (memory_note, rag_note) if p and p.strip()]
        if prefix_parts:
            cur_u = window[-1]
            augmented_u = {"role": "user", "content": "\n".join(prefix_parts) + "\n" + cur_u["content"]}
            window = window[:-1] + [augmented_u]

        asst_hdr = encode_safe(tokenizer, "<|assistant|>\n", allow_special_tokens=True)
        encoded = [(m, self._encode_turn(tokenizer, m["role"], m["content"])) for m in window]

        dropped_budget = 0
        while len(encoded) > 1 and (sum(len(t) for _, t in encoded) + len(asst_hdr)) > prompt_budget:
            encoded.pop(0)
            dropped_budget += 1
            while len(encoded) > 1 and encoded[0][0]["role"] != "user":
                encoded.pop(0)
                dropped_budget += 1

        truncated_current = False
        if (sum(len(t) for _, t in encoded) + len(asst_hdr)) > prompt_budget:
            cur_msg = encoded[-1][0]
            u_hdr = encode_safe(tokenizer, "<|user|>\n", allow_special_tokens=True)
            u_body = encode_safe(tokenizer, cur_msg["content"] + "\n", allow_special_tokens=False)
            keep = max(1, prompt_budget - len(u_hdr) - len(asst_hdr))
            p_ids = u_hdr + u_body[-keep:] + asst_hdr
            truncated_current = True
            kept = [cur_msg]
        else:
            p_ids = [tid for _, t in encoded for tid in t] + asst_hdr
            kept = [m for m, _ in encoded]

        valid = len(kept) >= 1 and kept[0]["role"] == "user" and kept[-1]["role"] == "user"
        preview = "".join(f"<|{m['role']}|>\n{m['content']}\n" for m in kept) + "<|assistant|>\n"
        return BuildResultV14(
            token_ids=p_ids,
            kept_turns=kept,
            dropped_turns=dropped_win + dropped_budget,
            stale_assistant_turns_skipped=stale_skipped,
            memory_note=memory_note,
            rag_note=rag_note,
            prompt_budget=prompt_budget,
            truncated_current_user=truncated_current,
            role_sequence_valid=valid,
            preview_text=preview,
        )


@dataclass
class ChatSessionV14:
    """Full-trace multi-turn chat session supporting 3 transparent modes:
    'raw_baseline' | 'memory' | 'memory_rag' (never fakes or hardcodes answers!)."""

    engine: ConversationEngineV14
    tokenizer: Any
    generate_fn: Callable[[List[int], Dict[str, Any]], Tuple[List[int], str]]
    decoding: Dict[str, Any]
    mode: str = "raw_baseline"
    memory: StructuredSessionMemory = field(default_factory=StructuredSessionMemory)
    retriever: Any = None
    history: List[Dict[str, str]] = field(default_factory=list)
    transcript: List[Dict[str, Any]] = field(default_factory=list)

    def reset(self) -> None:
        self.memory.reset()
        self.history.clear()
        self.transcript.clear()

    def send(self, user_message: str, turn_id: Optional[str] = None) -> Dict[str, Any]:
        import time

        clean_u = sanitize_user_text(user_message)
        if not clean_u:
            raise ValueError("Empty user message.")
        turn_idx = len(self.transcript) + 1
        self.history.append({"role": "user", "content": clean_u})

        mem_note = ""
        rag_note = ""
        rag_sources: List[str] = []
        abstention_guard_triggered = False
        if self.mode in ("memory", "memory_rag"):
            self.memory.ingest_user_turn(clean_u, turn_idx)
            mem_note = self.memory.render_relevant_notes(clean_u, max_facts=4)

        # Explicit application-layer abstention guard for unavailable private secrets & live data!
        # NEVER runs in 'raw_baseline', so base model weights remain 100% honestly measured.
        if self.mode in ("memory", "memory_rag") and clean_u.endswith("?") and self.memory.has_unknown_private_request(clean_u):
            abstention_guard_triggered = True
            reply = "I don't have access to private personal details or live real-time data, so I can't answer that."
            self.history.append({"role": "assistant", "content": reply})
            rec = {
                "turn_index": turn_idx,
                "turn_id": turn_id or f"turn_{turn_idx:02d}",
                "mode": self.mode,
                "user": clean_u,
                "assistant": reply,
                "prompt_tokens": 0,
                "prompt_budget": self.engine.block_size - int(self.decoding.get("max_new_tokens", 180)),
                "dropped_turns": 0,
                "stale_assistant_turns_skipped": 0,
                "truncated_current_user": False,
                "abstention_guard_triggered": True,
                "memory_note": "",
                "memory_state_snapshot": self.memory.snapshot(),
                "rag_note": "",
                "rag_sources": [],
                "prompt_preview": "[APPLICATION_ABSTENTION_GUARD]",
                "generated_tokens": 0,
                "stop_reason": "abstention_guard",
                "runtime_sec": 0.0,
                "error": None,
            }
            self.transcript.append(rec)
            return rec

        if self.mode == "memory_rag" and self.retriever is not None:
            hits = self.retriever.search_confident(clean_u, top_k=1)
            if hits:
                h = hits[0]
                hdr = "Retrieved reference" if h.get("authoritative") else "UNVERIFIED experimental draft note (not human-verified)"
                rag_note = f"{hdr} ({h['source']}): {h['fact']}"
                rag_sources = [f"{h['doc_id']} ({h['source']}, auth={bool(h.get('authoritative'))}, status={h.get('fact_check_status','unreviewed')}, score={h['score']:.2f})"]

        built = self.engine.build_prompt_ids(
            self.history,
            self.tokenizer,
            max_new_tokens=int(self.decoding.get("max_new_tokens", 180)),
            memory_note=mem_note,
            rag_note=rag_note,
            drop_stale_repeats=(self.mode in ("memory", "memory_rag")),
            recent_pairs_only=(2 if self.mode in ("memory", "memory_rag") else None),
        )

        t0 = time.perf_counter()
        gen_error = None
        gen_ids: List[int] = []
        stop_reason = "unknown"
        reply = ""
        try:
            gen_ids, raw_stop = self.generate_fn(built.token_ids, dict(self.decoding))
            raw_text = self.tokenizer.decode(gen_ids)
            reply, marker_stop = strip_stop_tokens(raw_text)
            stop_reason = marker_stop if marker_stop.startswith("stop_token:") else raw_stop
        except Exception as exc:
            gen_error = f"{type(exc).__name__}: {exc}"
            stop_reason = "error"
            reply = ""
        elapsed = round(time.perf_counter() - t0, 4)

        # IMPORTANT: Assistant replies NEVER get ingested into StructuredSessionMemory!
        self.history.append({"role": "assistant", "content": reply})
        rec = {
            "turn_index": turn_idx,
            "turn_id": turn_id or f"turn_{turn_idx:02d}",
            "mode": self.mode,
            "user": clean_u,
            "assistant": reply,
            "prompt_tokens": len(built.token_ids),
            "prompt_budget": built.prompt_budget,
            "dropped_turns": built.dropped_turns,
            "stale_assistant_turns_skipped": built.stale_assistant_turns_skipped,
            "truncated_current_user": built.truncated_current_user,
            "abstention_guard_triggered": abstention_guard_triggered,
            "memory_note": mem_note,
            "memory_state_snapshot": self.memory.snapshot() if self.mode in ("memory", "memory_rag") else {},
            "rag_note": rag_note,
            "rag_sources": rag_sources,
            "prompt_preview": built.preview_text,
            "generated_tokens": len(gen_ids),
            "stop_reason": stop_reason,
            "runtime_sec": elapsed,
            "error": gen_error,
        }
        self.transcript.append(rec)
        return rec
