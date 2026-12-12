import re
import urllib.parse

TRACKING = ("utm_",)
TRACKING_EXACT = {"fbclid", "gclid", "ref", "mc_cid", "mc_eid"}


def _norm_quote(q: str) -> str:
    return re.sub(r"\s+", " ", q).strip().casefold()


def canonical_url(url: str) -> str:
    """One spelling per page, so one page gets one source id."""
    cleaned_input = (url or "").strip()
    parsed = urllib.parse.urlsplit(cleaned_input)

    scheme = (parsed.scheme or "https").lower()
    if scheme == "http":
        scheme = "https"

    host = (parsed.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]

    netloc = host
    if parsed.port is not None:
        netloc = f"{host}:{parsed.port}"
    elif parsed.username:
        auth = parsed.username
        if parsed.password:
            auth = f"{auth}:{parsed.password}"
        netloc = f"{auth}@{host}"

    path = parsed.path or "/"
    if path != "/":
        path = path.rstrip("/")
        if not path:
            path = "/"

    kept_pairs = []
    for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True):
        k_lower = k.lower()
        if any(k_lower.startswith(prefix.lower()) for prefix in TRACKING):
            continue
        if k_lower in {t.lower() for t in TRACKING_EXACT}:
            continue
        kept_pairs.append((k, v))

    kept_pairs.sort(key=lambda pair: (pair[0], pair[1]))
    query = urllib.parse.urlencode(kept_pairs, doseq=True)

    return urllib.parse.urlunsplit((scheme, netloc, path, query, ""))


class Memory:
    """Shared repository of sources (S1..) and grounded notes (N1..)."""

    def __init__(self):
        self.sources: dict[str, dict] = {}
        self.notes: list[dict] = []
        self._seen_quotes_by_source: dict[str, set[str]] = {}

    def add(self, note: dict) -> str | None:
        if not isinstance(note, dict):
            return None

        claim = note.get("claim")
        quote = note.get("quote")
        url = note.get("url")

        if not all(isinstance(x, str) and x.strip() for x in (claim, quote, url)):
            return None

        raw_url = url.strip()
        canon = canonical_url(raw_url)

        if canon not in self.sources:
            source_id = f"S{len(self.sources) + 1}"
            title_val = note.get("title")
            title = title_val.strip() if isinstance(title_val, str) and title_val.strip() else raw_url
            self.sources[canon] = {
                "id": source_id,
                "url": raw_url,
                "title": title,
            }
            self._seen_quotes_by_source[source_id] = set()

        source_id = self.sources[canon]["id"]
        norm_q = _norm_quote(quote)
        seen_quotes = self._seen_quotes_by_source.setdefault(source_id, set())
        if norm_q in seen_quotes:
            return None

        seen_quotes.add(norm_q)
        note_id = f"N{len(self.notes) + 1}"

        stored_note = dict(note)
        stored_note["id"] = note_id
        stored_note["source"] = source_id
        self.notes.append(stored_note)

        return note_id

    def notes_for(self, task_id: str) -> list[dict]:
        return [n for n in self.notes if n.get("task_id") == task_id]

    def source_list(self) -> list[dict]:
        return sorted(
            self.sources.values(),
            key=lambda s: int(s["id"][1:]) if isinstance(s.get("id"), str) and s["id"][1:].isdigit() else 0,
        )