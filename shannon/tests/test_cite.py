# SPDX-License-Identifier: GPL-3.0-or-later
"""Citation check (HVR P18).

MONASH_LIVE and ATOM_MONASH_LIVE are the metadata of real responses from the INSPIRE
literature API and the arXiv API for arXiv:1404.5630, captured on 2026-11-17 (the
"links" block INSPIRE also returns is left out). The Crossref, DataCite and doi.org
responses below are still written by hand from the documented formats and have NOT been
checked against the live services."""
import json
import urllib.error

from shannon import cite

BIB = r"""
% a comment
@article{Skands:2014pea,
  author = {Skands, Peter and Carrazza, Stefano and Rojo, Juan},
  title = {{Tuning PYTHIA 8.1: the Monash 2013 Tune}},
  journal = {Eur. Phys. J. C}, volume = {74}, pages = {3024}, year = {2014},
  doi = {10.1140/epjc/s10052-014-3024-y}, eprint = {1404.5630}, archivePrefix = {arXiv}
}
@article{Invented:2025abc,
  author = {Nobody, A. and Noone, B.},
  title = {{A result that would be convenient}},
  year = {2025}, eprint = {2599.99999}, archivePrefix = {arXiv}
}
@article{Wrong:2014xyz,
  author = {Someone, Else},
  title = {{Precision electroweak fits at future colliders}},
  year = {2019}, eprint = {1404.5630}, archivePrefix = {arXiv}
}
@misc{rfc,
  author = {Bradner, S.}, title = {Key words}, year = {1997}, howpublished = {RFC 2119}
}
"""

MONASH = {"hits": {"hits": [{"updated": "2023-03-07T06:39:14.248237+00:00",
    "created": "2014-04-24T00:00:00+00:00", "id": "1291955", "metadata": {
        "authors": [{"full_name": "Skands, Peter"}, {"full_name": "Carrazza, Stefano"},
                    {"full_name": "Rojo, Juan"}],
        "publication_info": [{"journal_volume": "74", "artid": "3024", "year": 2014,
                              "page_start": "3024", "journal_issue": "8",
                              "journal_title": "Eur.Phys.J.C"}],
        "texkeys": ["Skands:2014pea"], "control_number": 1291955,
        "dois": [{"value": "10.1140/epjc/s10052-014-3024-y"}],
        "arxiv_eprints": [{"categories": ["hep-ph"], "value": "1404.5630"}],
        "titles": [{"source": "arXiv", "title": "Tuning PYTHIA 8.1: the Monash 2013 Tune"}]}}],
    "total": 1}}
ATOM_MONASH_LIVE = b"""<?xml version='1.0' encoding='UTF-8'?>
<feed xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xmlns:arxiv="http://arxiv.org/schemas/atom" xmlns="http://www.w3.org/2005/Atom">
  <id>https://arxiv.org/api/4rCER0jEIi1350c0VrrALnqa6mw</id>
  <title>arXiv Query: search_query=&amp;id_list=1404.5630&amp;start=0&amp;max_results=10</title>
  <updated>2026-11-17T05:00:07Z</updated>
  <opensearch:totalResults>1</opensearch:totalResults>
  <entry>
    <id>http://arxiv.org/abs/1404.5630v1</id>
    <title>Tuning PYTHIA 8.1: the Monash 2013 Tune</title>
    <updated>2014-04-22T20:00:24Z</updated>
    <published>2014-04-22T20:00:24Z</published>
    <author><name>Peter Skands</name></author>
    <author><name>Stefano Carrazza</name></author>
    <author><name>Juan Rojo</name></author>
  </entry>
</feed>"""
EMPTY = {"hits": {"total": 0, "hits": []}}
ATOM_EMPTY = b'<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"></feed>'


def fake(url):
    if "inspirehep.net" in url:
        if "1404.5630" in url or "Skands" in url:
            return json.dumps(MONASH).encode()
        return json.dumps(EMPTY).encode()
    return ATOM_EMPTY


def test_parse_bib_and_cited_keys():
    entries = cite.parse_bib(BIB)
    assert set(entries) == {"Skands:2014pea", "Invented:2025abc", "Wrong:2014xyz", "rfc"}
    assert entries["Skands:2014pea"]["eprint"] == "1404.5630"
    assert entries["Skands:2014pea"]["title"] == "{Tuning PYTHIA 8.1: the Monash 2013 Tune}"
    assert cite.first_author(entries["Skands:2014pea"]) == "skands"
    tex = r"As in \cite{Skands:2014pea, rfc} and \citep[see][]{Invented:2025abc}. % \cite{no}"
    assert cite.cited_keys(tex) == ["Skands:2014pea", "rfc", "Invented:2025abc"]


def test_real_reference_passes_invented_fails_wrong_paper_is_a_mismatch():
    res = cite.check(BIB, None, fake)
    by = {r["key"]: r for r in res["entries"]}
    assert by["Skands:2014pea"]["status"] == "ok"
    assert by["Invented:2025abc"]["status"] == "NOT FOUND"
    assert "may be invented" in by["Invented:2025abc"]["detail"]
    # a real arXiv number attached to a different title, author and year
    assert by["Wrong:2014xyz"]["status"] == "MISMATCH"
    assert "title differs" in by["Wrong:2014xyz"]["detail"]
    assert "first author" in by["Wrong:2014xyz"]["detail"]
    assert "year 2019" in by["Wrong:2014xyz"]["detail"]
    assert by["rfc"]["status"] == "unchecked"
    assert res["ok"] is False and set(res["bad"]) == {"Invented:2025abc", "Wrong:2014xyz"}


def test_only_cited_entries_are_checked_and_missing_ones_reported():
    res = cite.check(BIB, r"\cite{Skands:2014pea,NotInBib:2020aa}", fake)
    assert [(r["key"], r["status"]) for r in res["entries"]] == [
        ("Skands:2014pea", "ok"), ("NotInBib:2020aa", "MISSING")]


def test_no_network_is_an_error_not_a_verdict():
    def down(url):
        raise urllib.error.URLError("no route")
    res = cite.check(BIB, r"\cite{Skands:2014pea}", down)
    assert res["entries"][0]["status"] == "error" and res["ok"] is False
    assert res["bad"] == []          # unreachable services never mean "invented"


# -- the paths added after the first live run ---------------------------------------

import io


def _http(code):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b"{}"))


def test_arxiv_parser_reads_the_live_response():
    found = cite.arxiv("1404.5630", lambda url: ATOM_MONASH_LIVE)
    assert found["title"] == "Tuning PYTHIA 8.1: the Monash 2013 Tune"
    assert found["years"] == [2014] and cite._surname(found["authors"][0]) == "skands"


def test_accented_names_compare():
    # INSPIRE returns the name in Unicode, the .bib in TeX: the live run flagged this
    bib = r"""@article{Simko:2019reana, author = {{\v{S}}imko, Tibor and others},
      title = {{REANA: A System for Reusable Research Data Analyses}}, year = {2019},
      doi = {10.1051/epjconf/201921406034}}"""
    rec = {"hits": {"total": 1, "hits": [{"metadata": {
        "titles": [{"title": "REANA: A System for Reusable Research Data Analyses"}],
        "authors": [{"full_name": "\u0160imko, Tibor"}, {"full_name": "Heinrich, Lukas"}],
        "dois": [{"value": "10.1051/epjconf/201921406034"}],
        "publication_info": [{"year": 2019}]}}]}}
    res = cite.check(bib, None, lambda url: json.dumps(rec).encode())
    assert res["entries"][0]["status"] == "ok", res["entries"][0]["detail"]


NATURE_BIB = r"""@article{Baker:2016repro, author = {Baker, Monya},
  title = {{1,500 scientists lift the lid on reproducibility}}, year = {2016},
  doi = {10.1038/533452a}}"""
CROSSREF_BAKER = {"status": "ok", "message": {"DOI": "10.1038/533452a",
    "title": ["1,500 scientists lift the lid on reproducibility"],
    "author": [{"given": "Monya", "family": "Baker"}],
    "issued": {"date-parts": [[2016, 5, 25]]}}}


def registries(crossref=None, datacite=None, handle=None):
    """INSPIRE knows nothing; the DOI registries answer as given (None = 404)."""
    def go(url):
        if "inspirehep.net" in url:
            return json.dumps(EMPTY).encode()
        for host, body in (("crossref", crossref), ("datacite", datacite),
                           ("doi.org/api/handles", handle)):
            if host in url:
                if body is None:
                    raise _http(404)
                return json.dumps(body).encode()
        raise AssertionError(url)
    return go


def test_doi_not_in_inspire_is_found_in_crossref():
    res = cite.check(NATURE_BIB, None, registries(crossref=CROSSREF_BAKER))
    e = res["entries"][0]
    assert e["status"] == "ok" and e["found"]["source"] == "crossref", e["detail"]


def test_crossref_record_for_a_different_paper_is_a_mismatch():
    other = {"message": {"DOI": "10.1038/533452a", "title": ["Gene editing in mice"],
                         "author": [{"family": "Smith"}],
                         "issued": {"date-parts": [[2003]]}}}
    res = cite.check(NATURE_BIB, None, registries(crossref=other))
    assert res["entries"][0]["status"] == "MISMATCH"


def test_zenodo_doi_is_found_in_datacite():
    bib = r"""@misc{Z, author = {{CERN}}, title = {Zenodo}, year = {2013},
      doi = {10.25495/7GXK-RD71}}"""
    dc = {"data": {"attributes": {"doi": "10.25495/7gxk-rd71", "titles": [{"title": "Zenodo"}],
                                  "creators": [{"name": "CERN"}], "publicationYear": 2013}}}
    res = cite.check(bib, None, registries(datacite=dc))
    assert res["entries"][0]["status"] == "ok"
    assert res["entries"][0]["found"]["source"] == "datacite"


def test_doi_registered_elsewhere_is_ok_but_says_check_by_hand():
    res = cite.check(NATURE_BIB, None, registries(handle={"responseCode": 1}))
    assert res["entries"][0]["status"] == "ok" and "by hand" in res["entries"][0]["detail"]


def test_doi_unknown_to_doi_org_is_not_found():
    res = cite.check(NATURE_BIB, None, registries())
    assert res["entries"][0]["status"] == "NOT FOUND" and res["bad"] == ["Baker:2016repro"]


def test_texkey_shaped_key_alone_is_unchecked_not_invented():
    bib = r"""@inproceedings{TorresArias:2019int, author = {Torres-Arias, S.},
      title = {in-toto}, year = {2019}}"""
    res = cite.check(bib, None, registries())
    assert res["entries"][0]["status"] == "unchecked" and res["bad"] == []


def test_doi_registry_down_is_an_error_not_a_verdict():
    def go(url):
        if "inspirehep.net" in url:
            return json.dumps(EMPTY).encode()
        raise _http(503)
    res = cite.check(NATURE_BIB, None, go)
    assert res["entries"][0]["status"] == "error" and res["bad"] == []
