from v4_header_fix import enrich_v4


def test_empty_header_continuation_inherits_safely():
    pages = [
        {
            "doc": "doc.pdf",
            "page": 14,
            "text": "| Sl. No. | Subject | Para |\n|---|---|---|\n| 12 | Old | 4.5 |",
            "headers": ["Sl. No.", "Subject", "Para"],
            "columns": 3,
        },
        {
            "doc": "doc.pdf",
            "page": 15,
            "text": "| | | |\n|---|---|---|\n| 13 | Sick MSE | 4.6 |",
            "headers": [],
            "columns": 0,
        },
    ]
    enriched, events = enrich_v4(pages)
    assert len(events) == 1
    assert events[0]["origin_page"] == 14
    assert events[0]["page"] == 15
    assert events[0]["row_sequence_continuous"] is True
    assert enriched[1]["inherited_from_v4"] == ["doc.pdf", 14]
    assert "Sick MSE" in enriched[1]["enriched_v4"]
    assert "Sl. No." in enriched[1]["enriched_v4"]


def test_mismatched_columns_do_not_inherit():
    pages = [
        {
            "doc": "doc.pdf",
            "page": 1,
            "text": "| A | B |\n|---|---|\n| 1 | 2 |",
            "headers": ["A", "B"],
            "columns": 2,
        },
        {
            "doc": "doc.pdf",
            "page": 2,
            "text": "| | | | |\n|---|---|---|---|\n| 3 | 4 | 5 | 6 |",
            "headers": [],
            "columns": 0,
        },
    ]
    _, events = enrich_v4(pages)
    assert events == []
