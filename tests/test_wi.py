from warn.scrapers.wi import _clean_json_text


def test_clean_json_text_strips_footnote_html():
    """Company cells in the Google Sheets feed can carry a footnote in HTML (#718)."""
    cell = (
        "United States Cellular Corporation<br/></a><a>"
        '<em style="font-size:80%; text-decoration:none !important; color:#000">'
        "* DWD received this layoff notice after receiving the revision.</em>"
    )
    assert _clean_json_text(cell) == (
        "United States Cellular Corporation"
        " * DWD received this layoff notice after receiving the revision."
    )


def test_clean_json_text_unescapes_entities():
    """Plain cells only need their HTML entities unescaped."""
    assert _clean_json_text("Smith &amp; Sons") == "Smith & Sons"
    assert _clean_json_text("Milwaukee") == "Milwaukee"
