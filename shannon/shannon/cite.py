# SPDX-License-Identifier: GPL-3.0-or-later
"""Do the references exist, and are they the papers the bibliography says they are?
(HEP Verifiable Record, control P18; failure T10: invented or wrong citations.)

    python3 -m shannon cite paper/refs.bib --tex paper/manuscript.tex
    python3 -m shannon cite <study>                 # uses paper/*.bib and the manuscript

For every cited entry it looks the work up in INSPIRE-HEP by arXiv number, DOI or INSPIRE
texkey, falling back to the arXiv API, and compares what comes back with the entry:

    ok          found, and title, first author and year agree
    MISMATCH    the identifier exists but belongs to a different paper, or the
                bibliographic details differ (wrong year, wrong first author)
    NOT FOUND   the registry that issues the identifier says it does not exist (arXiv
                for an arXiv number, doi.org for a DOI): the reference may be invented
    unchecked   no arXiv number or DOI (a web page, a standard, software, or a key that
                only looks like an INSPIRE texkey): a person has to look

Lookups, in order: INSPIRE-HEP (arXiv number, DOI, texkey); the arXiv API; for DOIs that
INSPIRE does not index (Nature, PLoS, Zenodo, ...) Crossref, then DataCite, then the
doi.org handle service, which is the authority on whether a DOI exists at all. Absence
from INSPIRE alone is never a verdict: most non-HEP work is not in it.

It needs network access to inspirehep.net, export.arxiv.org, api.crossref.org,
api.datacite.org and doi.org, so it runs on the host
(the author's or the verifier's), never inside a step. Responses are cached under
paper/citations-cache/ so a verifier can see what was returned and when.

It does NOT check that a number quoted from a reference appears in that reference: that
part of P18 still needs a person.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

INSPIRE = "https://inspirehep.net/api/literature"
ARXIV = "https://export.arxiv.org/api/query"
CROSSREF = "https://api.crossref.org/works/"
DATACITE = "https://api.datacite.org/dois/"
HANDLE = "https://doi.org/api/handles/"
FIELDS = "titles,authors.full_name,arxiv_eprints,dois,publication_info,texkeys,collaborations"
_ENTRY = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.S)
_TEXKEY = re.compile(r"^[A-Za-z][\w'\-]*:\d{4}[a-z]{2,3}$")
_ARXIV_ID = re.compile(r"(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})")


# -- BibTeX (enough of it) ---------------------------------------------------------

def _value(text, i):
    """Parse a BibTeX field value starting at text[i]; return (value, next index)."""
    while i < len(text) and text[i].isspace():
        i += 1
    if i >= len(text):
        return "", i
    if text[i] == "{":
        depth, j = 0, i
        while j < len(text):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    return text[i + 1:j], j + 1
            j += 1
        return text[i + 1:], len(text)
    if text[i] == '"':
        j = text.index('"', i + 1) if '"' in text[i + 1:] else len(text)
        return text[i + 1:j], j + 1
    m = re.match(r"[^,}\s]+", text[i:])
    return (m.group(0) if m else ""), i + (m.end() if m else 0)


def parse_bib(text: str) -> dict:
    """{key: {"type": ..., field: value}} for every entry of a .bib file."""
    text = re.sub(r"(?m)^\s*%.*$", "", text)
    out = {}
    for m in _ENTRY.finditer(text):
        kind, key = m.group(1).lower(), m.group(2)
        if kind in ("comment", "string", "preamble"):
            continue
        i, fields = m.end(), {"type": kind}
        while i < len(text):
            fm = re.match(r"\s*([A-Za-z][\w\-]*)\s*=", text[i:])
            if not fm:
                break
            name = fm.group(1).lower()
            value, i = _value(text, i + fm.end())
            fields[name] = re.sub(r"\s+", " ", value).strip()
            cm = re.match(r"\s*,", text[i:])
            i += cm.end() if cm else 0
        out[key] = fields
    return out


def cited_keys(tex: str) -> list:
    tex = re.sub(r"(?<!\\)%.*", "", tex)
    keys = []
    for m in re.finditer(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex):
        for k in m.group(1).split(","):
            if k.strip() and k.strip() not in keys:
                keys.append(k.strip())
    return keys


# -- comparison --------------------------------------------------------------------

def _fold(s: str) -> str:
    """Accented letters to their base letter (\u0160imko -> Simko), so names compare."""
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c))


def _plain(s: str) -> str:
    s = _fold(s)
    s = re.sub(r"\\[a-zA-Z]+\s*|[{}$\\^_~\"'`]", " ", s or "")
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def _surname(name: str) -> str:
    name = re.sub(r"\\[a-zA-Z]+\s*|[{}\\\"'`^~]", "", _fold(name)).strip()
    if "," in name:
        return _plain(name.split(",")[0])
    parts = name.split()
    return _plain(parts[-1]) if parts else ""


def first_author(entry: dict) -> str:
    authors = re.split(r"\s+and\s+", entry.get("author", ""))
    return _surname(authors[0]) if authors and authors[0] else ""


def identifiers(key: str, entry: dict) -> dict:
    ids = {}
    eprint = entry.get("eprint", "")
    m = _ARXIV_ID.search(eprint) or _ARXIV_ID.search(entry.get("note", "")
                                                    if "arxiv" in entry.get("note", "").lower()
                                                    else "")
    if m:
        ids["arxiv"] = m.group(1)
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", entry.get("doi", "").strip())
    if doi:
        ids["doi"] = doi
    if _TEXKEY.match(key):
        ids["texkey"] = key
    return ids


def compare(entry: dict, found: dict) -> list:
    """Reasons the entry and the record disagree (empty = they agree)."""
    problems = []
    want, have = _plain(entry.get("title", "")), _plain(found.get("title", ""))
    if want and have:
        ratio = difflib.SequenceMatcher(None, want, have).ratio()
        if ratio < 0.75:
            problems.append(f"title differs: the record is \"{found.get('title')}\"")
    fa = first_author(entry)
    names = [_surname(a) for a in found.get("authors", [])]
    collab = [_plain(c) for c in found.get("collaborations", [])]
    if fa and names and fa not in names[:3] and not any(fa in c or c in fa for c in collab):
        problems.append(f"first author '{fa}' is not among the record's first authors "
                        f"({', '.join(names[:3])})")
    year = re.search(r"\d{4}", entry.get("year", ""))
    years = [y for y in found.get("years", []) if y]
    if year and years and all(abs(int(year.group(0)) - int(y)) > 1 for y in years):
        problems.append(f"year {year.group(0)} but the record has {', '.join(map(str, years))}")
    return problems


# -- lookups -----------------------------------------------------------------------

def _get(url: str, timeout: float = 30.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "hvr-citation-check"})
    with urllib.request.urlopen(req, timeout=timeout) as fh:
        return fh.read()


def inspire(kind: str, value: str, fetch) -> dict | None:
    """The INSPIRE record for an identifier, or None if INSPIRE has none."""
    q = {"arxiv": f"arxiv:{value}", "doi": f'doi:"{value}"', "texkey": f'texkey:"{value}"'}[kind]
    url = f"{INSPIRE}?{urllib.parse.urlencode({'q': q, 'size': 1, 'fields': FIELDS})}"
    data = json.loads(fetch(url))
    hits = (data.get("hits") or {}).get("hits") or []
    if not hits:
        return None
    md = hits[0].get("metadata") or {}
    years = [p.get("year") for p in md.get("publication_info") or []]
    for e in md.get("arxiv_eprints") or []:
        m = re.match(r"(\d{2})(\d{2})\.", e.get("value", ""))
        if m:
            years.append(2000 + int(m.group(1)))
    return {"source": "inspire", "url": url,
            "title": ((md.get("titles") or [{}])[0]).get("title", ""),
            "authors": [a.get("full_name", "") for a in md.get("authors") or []],
            "collaborations": [c.get("value", "") for c in md.get("collaborations") or []],
            "arxiv": [e.get("value") for e in md.get("arxiv_eprints") or []],
            "dois": [d.get("value") for d in md.get("dois") or []],
            "years": years}


def arxiv(arxiv_id: str, fetch) -> dict | None:
    url = f"{ARXIV}?{urllib.parse.urlencode({'id_list': arxiv_id, 'max_results': 1})}"
    root = ET.fromstring(fetch(url))
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = root.find("a:entry", ns)
    if entry is None or entry.find("a:title", ns) is None or \
            (entry.findtext("a:title", "", ns) or "").strip().lower() == "error":
        return None
    published = entry.findtext("a:published", "", ns)
    return {"source": "arxiv", "url": url,
            "title": re.sub(r"\s+", " ", entry.findtext("a:title", "", ns)).strip(),
            "authors": [a.findtext("a:name", "", ns) for a in entry.findall("a:author", ns)],
            "collaborations": [], "arxiv": [arxiv_id], "dois": [],
            "years": [int(published[:4])] if published[:4].isdigit() else []}


def _missing(err) -> bool:
    """A 404 from a registry means "no such identifier"; anything else is an error."""
    return isinstance(err, urllib.error.HTTPError) and err.code == 404


def _doi_url(base: str, doi: str) -> str:
    return base + urllib.parse.quote(doi, safe="/")


def crossref(doi: str, fetch) -> dict | None:
    url = _doi_url(CROSSREF, doi)
    try:
        md = json.loads(fetch(url)).get("message") or {}
    except urllib.error.HTTPError as err:
        if _missing(err):
            return None
        raise
    years = []
    for k in ("issued", "published-print", "published-online"):
        parts = ((md.get(k) or {}).get("date-parts") or [[None]])[0]
        if parts and parts[0]:
            years.append(int(parts[0]))
    authors = [f"{a.get('family', '')}, {a.get('given', '')}" if a.get("family")
               else a.get("name", "") for a in md.get("author") or []]
    return {"source": "crossref", "url": url, "title": (md.get("title") or [""])[0],
            "authors": authors, "collaborations": [], "arxiv": [],
            "dois": [md.get("DOI", doi)], "years": years}


def datacite(doi: str, fetch) -> dict | None:
    url = _doi_url(DATACITE, doi)
    try:
        at = ((json.loads(fetch(url)).get("data") or {}).get("attributes")) or {}
    except urllib.error.HTTPError as err:
        if _missing(err):
            return None
        raise
    year = at.get("publicationYear")
    return {"source": "datacite", "url": url,
            "title": ((at.get("titles") or [{}])[0]).get("title", ""),
            "authors": [c.get("name", "") for c in at.get("creators") or []],
            "collaborations": [], "arxiv": [], "dois": [at.get("doi", doi)],
            "years": [int(year)] if str(year or "").isdigit() else []}


def doi_exists(doi: str, fetch) -> bool:
    """Ask doi.org itself. True if the DOI is registered with any agency."""
    try:
        data = json.loads(fetch(_doi_url(HANDLE, doi)))
    except urllib.error.HTTPError as err:
        if _missing(err):
            return False
        raise
    return data.get("responseCode") == 1


def check_entry(key: str, entry: dict, fetch=_get) -> dict:
    ids = identifiers(key, entry)
    if not ids:
        return {"key": key, "status": "unchecked", "identifiers": {},
                "detail": "no arXiv number, DOI or INSPIRE texkey: a person must check it"}
    found, errors = None, []
    for kind in ("arxiv", "doi", "texkey"):
        if kind in ids and found is None:
            try:
                found = inspire(kind, ids[kind], fetch)
            except (urllib.error.URLError, OSError, ValueError) as err:
                errors.append(f"INSPIRE ({kind}): {err}")
    denied = []                      # identifiers their own registry says do not exist
    if found is None and "arxiv" in ids:
        try:
            found = arxiv(ids["arxiv"], fetch)
            if found is None:
                denied.append(f"arXiv has no {ids['arxiv']}")
        except (urllib.error.URLError, OSError, ET.ParseError) as err:
            errors.append(f"arXiv: {err}")
    if found is None and "doi" in ids:
        for name, look in (("Crossref", crossref), ("DataCite", datacite)):
            if found is None:
                try:
                    found = look(ids["doi"], fetch)
                except (urllib.error.URLError, OSError, ValueError) as err:
                    errors.append(f"{name}: {err}")
        if found is None:
            try:
                if doi_exists(ids["doi"], fetch):
                    return {"key": key, "status": "ok", "identifiers": ids,
                            "found": {"source": "doi.org", "dois": [ids["doi"]]},
                            "detail": f"doi.org: DOI {ids['doi']} is registered; no "
                                      "metadata to compare (check title and authors by hand)"}
                denied.append(f"doi.org has no DOI {ids['doi']}")
            except (urllib.error.URLError, OSError, ValueError) as err:
                errors.append(f"doi.org: {err}")
    if found is None:
        if errors:
            return {"key": key, "status": "error", "identifiers": ids,
                    "detail": "lookup failed: " + "; ".join(errors)}
        if denied:
            return {"key": key, "status": "NOT FOUND", "identifiers": ids,
                    "detail": "; ".join(denied) + ": the reference may be invented"}
        return {"key": key, "status": "unchecked", "identifiers": ids,
                "detail": f"the key looks like an INSPIRE texkey but INSPIRE has no "
                          f"{key}, and there is no arXiv number or DOI: a person must check it"}
    problems = compare(entry, found)
    # the entry's own identifiers must all point at the same record
    if "arxiv" in ids and found.get("arxiv") and ids["arxiv"] not in found["arxiv"] \
            and found["source"] == "inspire":
        problems.append(f"arXiv number {ids['arxiv']} is not the one on the record "
                        f"({', '.join(found['arxiv'])})")
    if "doi" in ids and found.get("dois") and \
            ids["doi"].lower() not in [d.lower() for d in found["dois"]]:
        problems.append(f"DOI {ids['doi']} is not on the record ({', '.join(found['dois'])})")
    return {"key": key, "status": "MISMATCH" if problems else "ok", "identifiers": ids,
            "found": found, "detail": "; ".join(problems) or
            f"{found['source']}: \"{found['title']}\""}


def check(bib_text: str, tex_text: str | None = None, fetch=_get) -> dict:
    entries = parse_bib(bib_text)
    keys = cited_keys(tex_text) if tex_text is not None else list(entries)
    rows = []
    for key in keys:
        if key not in entries:
            rows.append({"key": key, "status": "MISSING", "identifiers": {},
                         "detail": "cited in the manuscript but not in the bibliography"})
        else:
            rows.append(check_entry(key, entries[key], fetch))
    bad = [r for r in rows if r["status"] in ("NOT FOUND", "MISMATCH", "MISSING")]
    return {"entries": rows, "checked": sum(r["status"] == "ok" for r in rows),
            "unchecked": [r["key"] for r in rows if r["status"] == "unchecked"],
            "errors": [r["key"] for r in rows if r["status"] == "error"],
            "bad": [r["key"] for r in bad], "ok": not bad and not any(
                r["status"] == "error" for r in rows)}


def cached_fetch(cache_dir: str, fetch=_get):
    """Fetch through a directory cache, so what the services returned is kept."""
    import hashlib
    os.makedirs(cache_dir, exist_ok=True)

    def go(url):
        path = os.path.join(cache_dir, hashlib.sha256(url.encode()).hexdigest()[:24])
        if os.path.exists(path):
            with open(path, "rb") as fh:
                return fh.read()
        data = fetch(url)
        with open(path, "wb") as fh:
            fh.write(data)
        return data
    return go


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="shannon cite", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("target", help="a .bib file, or a study directory (uses paper/*.bib)")
    p.add_argument("--tex", help="manuscript: check only the entries it cites")
    p.add_argument("--out", help="write the full result as JSON")
    p.add_argument("--cache", help="directory for cached responses")
    a = p.parse_args(argv)
    if os.path.isdir(a.target):
        paper = os.path.join(a.target, "paper")
        bibs = sorted(f for f in os.listdir(paper) if f.endswith(".bib")) \
            if os.path.isdir(paper) else []
        if not bibs:
            print(f"shannon cite: no .bib file in {paper}", file=sys.stderr)
            return 2
        bib_path = os.path.join(paper, bibs[0])
        tex = a.tex or next((os.path.join(paper, f) for f in sorted(os.listdir(paper))
                             if f.endswith(".tex") and f != "shannon-numbers.tex"), None)
        cache = a.cache or os.path.join(paper, "citations-cache")
    else:
        bib_path, tex, cache = a.target, a.tex, a.cache
    with open(bib_path, encoding="utf-8", errors="replace") as fh:
        bib_text = fh.read()
    tex_text = None
    if tex:
        with open(tex, encoding="utf-8", errors="replace") as fh:
            tex_text = fh.read()
    res = check(bib_text, tex_text, cached_fetch(cache) if cache else _get)
    for r in res["entries"]:
        tag = {"ok": "PASS", "unchecked": "INFO", "error": "WARN"}.get(r["status"], "FAIL")
        print(f"[{tag}] {r['key']}: {r['status']}: {r['detail']}")
    print(f"\n{res['checked']} found and consistent; {len(res['bad'])} not found or "
          f"mismatched; {len(res['unchecked'])} with no identifier (check by hand); "
          f"{len(res['errors'])} lookup errors")
    if a.out:
        with open(a.out, "w") as fh:
            json.dump(res, fh, indent=1, sort_keys=True)
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
