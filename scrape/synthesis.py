#!/usr/bin/env python3
"""Synthesize verbatim findings from normalized corpus.

Outputs:
  - docs/synthesis.md:           top 10 pain quotes + top 5 transformations
  - docs/voice-fingerprint.md:   Prada-only patterns (signoffs, openings, framework recitals)

Run:
  python3 scrape/synthesis.py
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path("/opt/k1-bookcamp/low-ticket")
PROC = ROOT / "data" / "processed"
DOCS = ROOT / "docs"

PRADA_HANDLES = {"pradajones", "prada_jones", "prada-jones-4646"}


def load(source: str) -> list[dict]:
    path = PROC / source / "normalized.ndjson"
    return [json.loads(l) for l in path.open() if l.strip()]


def is_pain_quote(text: str) -> bool:
    if len(text) < 40 or len(text) > 2000:
        return False
    markers = [
        "stuck", "trapped", "tired of", "don't know how", "can't",
        "struggle", "behind on", "hate my job", "9 to 5", "working for",
        "no idea", "credit is bad", "denied", "approved for nothing",
        "afraid", "scared", "broke", "paycheck to paycheck",
        "can't get", "can't qualify", "can't afford", "no money",
        "frustrated", "lost", "confused", "overwhelmed",
        "i need", "i want to", "trying to", "wish i", "should have",
    ]
    t = text.lower()
    return any(m in t for m in markers)


def is_transformation(text: str, author_handle: str | None) -> bool:
    if author_handle not in PRADA_HANDLES:
        return False
    if len(text) < 30 or len(text) > 1500:
        return False
    markers = ["learn how to", "you'll", "you will", "i'll show you",
               "i can show you", "promise", "guarantee", "by the end",
               "you can", "you'll be able", "show you how"]
    return any(m in text.lower() for m in markers)


def voice_patterns(prada_texts: list[str]) -> dict:
    signoffs = Counter()
    openings = Counter()
    framework_phrases = Counter()
    for t in prada_texts:
        sentences = [s.strip() for s in re.split(r"[.!?\n]", t.strip()) if s.strip()]
        if sentences:
            last = sentences[-1]
            if 3 <= len(last) <= 50:
                signoffs[last] += 1
            first = sentences[0]
            if 3 <= len(first) <= 60:
                openings[first] += 1
        for phrase in [
            "let's get active", "lock in", "say the word", "peace fam",
            "leverage your credit", "business funding", "real estate",
            "let's build", "let's go", "ride along", "dee'em", "comment",
            "without showing proof", "out-of-pocket", "out of pocket",
            "credit profile", "leverage", "make your money make money",
        ]:
            if phrase in t.lower():
                framework_phrases[phrase] += 1
    return {
        "signoffs": signoffs.most_common(25),
        "openings": openings.most_common(25),
        "framework_phrases": framework_phrases.most_common(25),
    }


def total_engagement(r: dict) -> int:
    eng = r.get("engagement") or {}
    return (eng.get("likes") or 0) + (eng.get("comments") or 0)


def main():
    skool = load("skool")
    ig = load("instagram")
    all_records = skool + ig

    # Pain quotes — non-Prada, by engagement
    pains = [
        r for r in all_records
        if is_pain_quote(r.get("text") or "")
        and (r.get("author") or {}).get("handle") not in PRADA_HANDLES
    ]
    pains.sort(key=total_engagement, reverse=True)

    # Transformations — Prada-authored promises
    transforms = [
        r for r in all_records
        if is_transformation(r.get("text") or "", (r.get("author") or {}).get("handle"))
    ]
    transforms.sort(key=total_engagement, reverse=True)

    # Voice fingerprint — Prada-only text
    prada_recs = [
        r for r in all_records
        if (r.get("author") or {}).get("handle") in PRADA_HANDLES
    ]
    prada_recs.sort(key=total_engagement, reverse=True)
    voice = voice_patterns([r.get("text") or "" for r in prada_recs])

    # Write synthesis.md
    out = [
        "# Synthesis — Audience Pain + Prada Promises\n",
        f"_Generated from {len(all_records):,} normalized records ({len(pains):,} matched as pain quotes, {len(transforms):,} as transformations)._\n",
    ]
    out.append("\n## Top 15 verbatim pain quotes (non-Prada authors, engagement-ranked)\n")
    seen_text = set()
    n = 0
    for r in pains:
        if n >= 15:
            break
        text = (r.get("text") or "").replace("\n", " ").strip()
        key = text[:80].lower()
        if key in seen_text:
            continue
        seen_text.add(key)
        eng = r.get("engagement") or {}
        author = (r.get("author") or {}).get("handle", "?")
        url = r.get("url") or r.get("id")
        source = r.get("source")
        out.append(
            f"\n### [{eng.get('likes',0)}♥ {eng.get('comments',0)}💬] _{author}_ ({source})\n"
            f"> {text[:600]}\n`{url}`\n"
        )
        n += 1

    out.append("\n## Top 10 transformations / promises (Prada-authored)\n")
    seen_text = set()
    n = 0
    for r in transforms:
        if n >= 10:
            break
        text = (r.get("text") or "").replace("\n", " ").strip()
        key = text[:80].lower()
        if key in seen_text:
            continue
        seen_text.add(key)
        eng = r.get("engagement") or {}
        source = r.get("source")
        out.append(f"\n### [{eng.get('likes',0)}♥] ({source})\n> {text[:600]}\n")
        n += 1

    (DOCS / "synthesis.md").write_text("\n".join(out))
    print(f"Wrote {DOCS / 'synthesis.md'}")

    # Write voice-fingerprint.md
    vout = ["# Voice Fingerprint — Prada Jones\n"]
    vout.append(f"\n_From {len(prada_recs):,} Prada-authored records._\n")
    vout.append("\n## Top signoffs (last sentence of posts)\n")
    for phrase, count in voice["signoffs"]:
        vout.append(f"- _{phrase}_ — {count}×")
    vout.append("\n\n## Top openings (first sentence of posts)\n")
    for phrase, count in voice["openings"]:
        vout.append(f"- _{phrase}_ — {count}×")
    vout.append("\n\n## Signature framework phrases (frequency in Prada's text)\n")
    for phrase, count in voice["framework_phrases"]:
        vout.append(f"- _{phrase}_ — {count}×")
    vout.append("\n\n## 15 representative full-text excerpts (top engagement)\n")
    for r in prada_recs[:15]:
        text = (r.get("text") or "").strip()
        if text and len(text) > 20:
            source = r.get("source")
            eng = r.get("engagement") or {}
            vout.append(f"\n### [{eng.get('likes',0)}♥ {eng.get('comments',0)}💬] ({source})\n> {text}\n")

    (DOCS / "voice-fingerprint.md").write_text("\n".join(vout))
    print(f"Wrote {DOCS / 'voice-fingerprint.md'}")


if __name__ == "__main__":
    main()
