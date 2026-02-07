"""
Tone Scanner Module
Deep linguistic analysis of generated copy for avant-garde and exclusive tone markers.
Scores vocabulary sophistication, rhetorical devices, brand-voice alignment, and exclusivity signals.
"""

import re
import math
from collections import Counter


# ── Avant-Garde Lexicon ──────────────────────────────────────────────────────

AVANT_GARDE_MARKERS = {
    # Disruption & Provocation
    "disruption": [
        "disrupt", "deconstruct", "subvert", "defy", "shatter", "transgress",
        "overthrow", "upend", "radical", "revolt", "rebel", "provoke",
        "confront", "challenge", "reject", "unlearn", "undo", "unmake",
    ],
    # Artistic & Conceptual
    "conceptual": [
        "conceptual", "abstract", "surreal", "experimental", "visionary",
        "manifesto", "ethos", "ideology", "philosophy", "thesis",
        "discourse", "dialectic", "juxtaposition", "paradox", "tension",
        "duality", "liminal", "ephemeral", "temporal", "transcend",
    ],
    # Aesthetic Edge
    "aesthetic_edge": [
        "raw", "unfinished", "brutal", "stark", "severe", "angular",
        "fractured", "distorted", "asymmetric", "monolithic", "void",
        "shadow", "negative space", "silence", "absence", "stripped",
        "exposed", "deconstructed", "reconstructed", "reimagined",
    ],
    # Cultural Reference
    "cultural_depth": [
        "archetype", "mythology", "allegory", "narrative", "semiotics",
        "iconography", "vernacular", "zeitgeist", "paradigm", "canon",
        "avant-garde", "postmodern", "modernist", "futurist", "brutalist",
        "minimalist", "expressionist", "dadaist", "bauhaus", "wabi-sabi",
    ],
}

EXCLUSIVITY_MARKERS = {
    # Scarcity & Access
    "scarcity": [
        "limited", "exclusive", "rare", "scarce", "numbered", "one-of",
        "bespoke", "made-to-order", "by invitation", "by appointment",
        "private", "reserved", "select", "chosen", "curated",
        "handpicked", "allocation", "waitlist", "archive", "vault",
    ],
    # Elevated Language
    "elevated_language": [
        "maison", "atelier", "savoir-faire", "couture", "haute",
        "artisan", "master", "connoisseur", "discerning", "distinguished",
        "refined", "exquisite", "impeccable", "unparalleled", "peerless",
        "transcendent", "extraordinary", "rarefied", "singular", "coveted",
    ],
    # Insider Codes
    "insider_codes": [
        "if you know", "iykyk", "those who understand", "the initiated",
        "inner circle", "cognoscenti", "aficionado", "the few",
        "not for everyone", "for those who", "the discerning",
        "whispered", "understated", "stealth", "quiet",
        "invisible", "unseen", "unlabeled", "unmarked", "logoless",
    ],
    # Power & Authority
    "authority": [
        "definitive", "authoritative", "iconic", "legendary", "seminal",
        "masterwork", "magnum opus", "cornerstone", "benchmark", "standard",
        "institution", "establishment", "heritage", "legacy", "lineage",
        "dynasty", "pedigree", "provenance", "uncompromising", "absolute",
    ],
}

# ── Rhetorical Device Patterns ───────────────────────────────────────────────

RHETORICAL_PATTERNS = {
    "anaphora": r"\b(\w+)\b[^.]{0,30}\.\s*\b\1\b",                      # Repeated opening words
    "antithesis": r"\b(not|never|no)\b[^.]{3,40}\b(but|yet|instead)\b",  # Contrast structures
    "imperative": r"^(stop|break|defy|reject|refuse|demand|claim|own|seize|enter|discover|experience)\b",
    "rhetorical_question": r"[^.!]*\?\s",                                 # Questions as statements
    "fragment": r"(?:^|\.\s+)([A-Z][a-z]+\.)\s",                         # Deliberate fragments
    "rule_of_three": r"(\w+),\s+(\w+),?\s+and\s+(\w+)",                  # Tricolons
    "ellipsis_tension": r"\.\.\.",                                         # Trailing tension
    "em_dash_disruption": r"—",                                            # Parenthetical disruption
    "colon_reveal": r":\s+[A-Z]",                                         # Dramatic reveals
    "single_word_sentence": r"(?:^|\.\s+)([A-Z][a-z]{2,12})\.\s",        # "Enough." "Always."
}


def _count_pattern_matches(text: str, patterns: dict) -> dict:
    """Count regex pattern matches in text."""
    results = {}
    for name, pattern in patterns.items():
        matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
        results[name] = len(matches)
    return results


def _count_lexicon_matches(text: str, lexicon: dict) -> dict:
    """Count lexicon hits grouped by category."""
    text_lower = text.lower()
    results = {}
    for category, words in lexicon.items():
        matched = []
        for word in words:
            if word.lower() in text_lower:
                matched.append(word)
        results[category] = {
            "count": len(matched),
            "matched": matched,
            "total_available": len(words),
            "density": round(len(matched) / max(len(words), 1) * 100, 1),
        }
    return results


def _vocabulary_sophistication(text: str) -> dict:
    """Measure vocabulary sophistication metrics."""
    words = re.findall(r"\b[a-zA-Z]+\b", text)
    if not words:
        return {"avg_word_length": 0, "unique_ratio": 0, "long_word_ratio": 0, "syllable_density": 0}

    unique = set(w.lower() for w in words)
    long_words = [w for w in words if len(w) > 8]

    # Estimate syllable count
    def syllable_count(word):
        word = word.lower()
        count = len(re.findall(r"[aeiouy]+", word))
        if word.endswith("e") and not word.endswith("le"):
            count -= 1
        return max(count, 1)

    total_syllables = sum(syllable_count(w) for w in words)

    return {
        "total_words": len(words),
        "unique_words": len(unique),
        "avg_word_length": round(sum(len(w) for w in words) / len(words), 2),
        "unique_ratio": round(len(unique) / len(words) * 100, 1),
        "long_word_ratio": round(len(long_words) / len(words) * 100, 1),
        "syllable_density": round(total_syllables / len(words), 2),
    }


def _sentence_analysis(text: str) -> dict:
    """Analyze sentence structure for avant-garde patterns."""
    sentences = re.split(r"[.!?]+", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return {"avg_length": 0, "variance": 0, "short_ratio": 0, "rhythm_score": 0}

    lengths = [len(s.split()) for s in sentences]
    avg = sum(lengths) / len(lengths)
    variance = sum((l - avg) ** 2 for l in lengths) / len(lengths)
    short = sum(1 for l in lengths if l <= 4)

    # Rhythm score: high variance = avant-garde sentence structure
    rhythm_score = min(round(math.sqrt(variance) / max(avg, 1) * 100, 1), 100)

    return {
        "total_sentences": len(sentences),
        "avg_length": round(avg, 1),
        "variance": round(variance, 1),
        "short_sentence_ratio": round(short / len(sentences) * 100, 1),
        "rhythm_score": rhythm_score,
    }


# ── Main Scanner ─────────────────────────────────────────────────────────────

def scan_tone(text: str) -> dict:
    """
    Full tone scan of text for avant-garde and exclusivity markers.

    Returns a comprehensive analysis dict with scores, breakdowns, and recommendations.
    """
    # Run all analyses
    ag_lexicon = _count_lexicon_matches(text, AVANT_GARDE_MARKERS)
    ex_lexicon = _count_lexicon_matches(text, EXCLUSIVITY_MARKERS)
    rhetorical = _count_pattern_matches(text, RHETORICAL_PATTERNS)
    vocab = _vocabulary_sophistication(text)
    sentences = _sentence_analysis(text)

    # ── Compute Avant-Garde Score (0-100) ────────────────────────────────

    ag_keyword_score = sum(c["density"] for c in ag_lexicon.values()) / len(ag_lexicon)
    ag_rhetorical_score = min(sum(rhetorical.values()) * 5, 40)
    ag_vocab_score = min(vocab.get("long_word_ratio", 0) * 2, 20)
    ag_rhythm_score = min(sentences.get("rhythm_score", 0) * 0.3, 15)
    ag_fragment_score = min(sentences.get("short_sentence_ratio", 0) * 0.5, 15)

    avant_garde_score = round(min(
        ag_keyword_score + ag_rhetorical_score + ag_vocab_score + ag_rhythm_score + ag_fragment_score,
        100
    ), 1)

    # ── Compute Exclusivity Score (0-100) ────────────────────────────────

    ex_keyword_score = sum(c["density"] for c in ex_lexicon.values()) / len(ex_lexicon)
    ex_insider_bonus = min(ex_lexicon.get("insider_codes", {}).get("count", 0) * 8, 25)
    ex_elevated_bonus = min(ex_lexicon.get("elevated_language", {}).get("count", 0) * 4, 20)
    ex_scarcity_bonus = min(ex_lexicon.get("scarcity", {}).get("count", 0) * 5, 20)

    exclusivity_score = round(min(
        ex_keyword_score + ex_insider_bonus + ex_elevated_bonus + ex_scarcity_bonus,
        100
    ), 1)

    # ── Combined Score ───────────────────────────────────────────────────

    combined_score = round((avant_garde_score * 0.55 + exclusivity_score * 0.45), 1)

    # ── Grade ────────────────────────────────────────────────────────────

    if combined_score >= 80:
        grade = "S"
        grade_label = "Exceptional — Gallery-level brand voice"
    elif combined_score >= 65:
        grade = "A"
        grade_label = "Strong — Clear avant-garde exclusivity signals"
    elif combined_score >= 50:
        grade = "B"
        grade_label = "Solid — Good foundation, room for edge"
    elif combined_score >= 35:
        grade = "C"
        grade_label = "Developing — Needs sharper tone positioning"
    else:
        grade = "D"
        grade_label = "Weak — Reads commercial, not conceptual"

    # ── Recommendations ──────────────────────────────────────────────────

    recommendations = []

    if ag_lexicon["disruption"]["count"] < 2:
        recommendations.append(
            "Add more disruptive language — words like 'subvert', 'defy', 'transgress' signal avant-garde intent."
        )
    if ag_lexicon["conceptual"]["count"] < 2:
        recommendations.append(
            "Inject conceptual vocabulary — 'juxtaposition', 'liminal', 'transcend' elevate the intellectual register."
        )
    if ex_lexicon["insider_codes"]["count"] < 1:
        recommendations.append(
            "Use insider language — 'if you know, you know' or 'for those who understand' creates exclusivity gates."
        )
    if ex_lexicon["scarcity"]["count"] < 2:
        recommendations.append(
            "Amplify scarcity signals — 'limited', 'by invitation', 'numbered' drive perceived exclusivity."
        )
    if sentences["short_sentence_ratio"] < 20:
        recommendations.append(
            "Use more short, punchy fragments. Avant-garde copy thrives on rhythm disruption. One word. Then many."
        )
    if sum(rhetorical.values()) < 3:
        recommendations.append(
            "Deploy rhetorical devices — antithesis ('not this, but that'), imperatives ('Defy.'), and tension-building ellipsis."
        )
    if vocab.get("avg_word_length", 0) < 5:
        recommendations.append(
            "Elevate vocabulary register — swap common words for precise, sophisticated alternatives."
        )

    # ── All matched keywords (flat list for display) ─────────────────────

    all_ag_keywords = []
    for cat_data in ag_lexicon.values():
        all_ag_keywords.extend(cat_data["matched"])

    all_ex_keywords = []
    for cat_data in ex_lexicon.values():
        all_ex_keywords.extend(cat_data["matched"])

    return {
        "avant_garde_score": avant_garde_score,
        "exclusivity_score": exclusivity_score,
        "combined_score": combined_score,
        "grade": grade,
        "grade_label": grade_label,
        "avant_garde_breakdown": {
            "lexicon": ag_lexicon,
            "keyword_score": round(ag_keyword_score, 1),
            "rhetorical_score": round(ag_rhetorical_score, 1),
            "vocab_score": round(ag_vocab_score, 1),
            "rhythm_score": round(ag_rhythm_score, 1),
            "fragment_score": round(ag_fragment_score, 1),
        },
        "exclusivity_breakdown": {
            "lexicon": ex_lexicon,
            "keyword_score": round(ex_keyword_score, 1),
            "insider_bonus": round(ex_insider_bonus, 1),
            "elevated_bonus": round(ex_elevated_bonus, 1),
            "scarcity_bonus": round(ex_scarcity_bonus, 1),
        },
        "rhetorical_devices": rhetorical,
        "vocabulary": vocab,
        "sentence_structure": sentences,
        "recommendations": recommendations,
        "matched_ag_keywords": all_ag_keywords,
        "matched_ex_keywords": all_ex_keywords,
    }


def scan_scripts(scripts: list[dict]) -> dict:
    """Scan a list of TikTok script dicts and return per-script + aggregate analysis."""
    all_text_parts = []
    per_script = []

    for script in scripts:
        parts = [
            script.get("hook", ""),
            script.get("body", ""),
            script.get("cta", ""),
        ]
        script_text = " ".join(parts)
        all_text_parts.append(script_text)

        result = scan_tone(script_text)
        result["script_number"] = script.get("script_number", 0)
        result["hook_preview"] = script.get("hook", "")[:80]
        per_script.append(result)

    # Aggregate scan
    aggregate_text = " ".join(all_text_parts)
    aggregate = scan_tone(aggregate_text)
    aggregate["total_scripts_scanned"] = len(scripts)

    return {
        "per_script": per_script,
        "aggregate": aggregate,
    }


if __name__ == "__main__":
    sample = (
        "This wasn't designed. It was confronted. A radical deconstruction of what fashion "
        "pretends to be. Limited to 50 pieces — by invitation only. For the initiated, "
        "not the influenced. The void speaks. If you know, you know. "
        "Subvert. Transcend. Arrive."
    )
    result = scan_tone(sample)
    print(f"Avant-Garde Score: {result['avant_garde_score']}/100")
    print(f"Exclusivity Score: {result['exclusivity_score']}/100")
    print(f"Combined: {result['combined_score']}/100 — Grade: {result['grade']}")
    print(f"  {result['grade_label']}")
    print(f"\nAG Keywords: {', '.join(result['matched_ag_keywords'])}")
    print(f"EX Keywords: {', '.join(result['matched_ex_keywords'])}")
    print(f"\nRecommendations:")
    for r in result["recommendations"]:
        print(f"  - {r}")
