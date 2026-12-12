import re

CITE = re.compile(r"\[S(\d+)\]")
WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
STOP = set("""a an the and or but if of to in on at by for with from as is are was were be been being it its
this that these those which who whom whose what when where why how than then so such not no nor only also
very can could may might must shall should will would do does did has have had having into over under
about after before between during through their there they them his her he she we our you your i
more most other some any each all both few many much one two three per via up down out off""".split())


def split_sentences(text: str) -> list[str]:
    """Sentences of the report body."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        line = re.sub(r"^[-*]\s+", "", line)
        for part in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", line):
            if part.strip():
                out.append(part.strip())
    return out


def content_words(text: str) -> set[str]:
    """Lower-case words that carry meaning: no stop words, no citation markers."""
    return {w for w in WORD.findall(CITE.sub(" ", text).lower()) if w not in STOP and len(w) > 1}


def overlap(sentence: str, quote: str) -> float:
    """Share of the sentence's content words that also appear in the quote, 0.0 to 1.0."""
    words = content_words(sentence)
    return len(words & content_words(quote)) / len(words) if words else 0.0


def check_report(report: str, sources: dict, min_overlap: float = 0.3) -> dict:
    """Check every sentence of `report` against the team's sources."""
    source_map = sources if isinstance(sources, dict) else {}
    checked_sentences = []
    counts = {
        "ok": 0,
        "uncited": 0,
        "unknown_id": 0,
        "unsupported": 0,
    }

    for sent in split_sentences(report or ""):
        seen_ids: list[str] = []
        seen_set: set[str] = set()
        for match in CITE.finditer(sent):
            cid = f"S{match.group(1)}"
            if cid not in seen_set:
                seen_set.add(cid)
                seen_ids.append(cid)

        if not seen_ids:
            status = "uncited"
            support = 0.0
        elif any(cid not in source_map for cid in seen_ids):
            status = "unknown_id"
            support = 0.0
        else:
            best_score = 0.0
            for cid in seen_ids:
                src_entry = source_map.get(cid) or {}
                for q in src_entry.get("quotes") or []:
                    if isinstance(q, str):
                        score = overlap(sent, q)
                        if score > best_score:
                            best_score = score
            support = round(best_score, 2)
            status = "unsupported" if best_score < min_overlap else "ok"

        counts[status] += 1
        checked_sentences.append({
            "text": sent,
            "ids": seen_ids,
            "status": status,
            "support": support,
        })

    ok = len(checked_sentences) > 0 and counts["ok"] == len(checked_sentences)
    return {
        "ok": ok,
        "sentences": checked_sentences,
        "counts": counts,
    }