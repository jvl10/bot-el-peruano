import datetime as dt

from bot_el_peruano import candidate_date_strings, infer_filename, parse_date, score_url


def test_candidate_date_strings_contains_expected_formats():
    d = dt.date(2026, 2, 27)
    tokens = candidate_date_strings(d)
    assert "27/02/2026" in tokens
    assert "27-02-2026" in tokens
    assert "2026-02-27" in tokens


def test_score_url_prioritizes_pdf_and_date():
    d = dt.date(2026, 2, 27)
    a = "https://site.com/files/boletin-2026-02-27.pdf"
    b = "https://site.com/files/boletin.pdf"
    assert score_url(a, d) > score_url(b, d)


def test_infer_filename_with_no_tail_builds_default():
    d = dt.date(2026, 2, 27)
    name = infer_filename("https://site.com/download?id=1", d)
    assert name == "boletin-el-peruano-2026-02-27.pdf"


def test_parse_date_iso():
    assert parse_date("2026-02-27") == dt.date(2026, 2, 27)
