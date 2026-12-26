import json
import pytest
from fastapi.testclient import TestClient
import pymupdf
from answer_contract import validate_answer
from v4_header_fix import enrich_v4
from ui_app import app


def test_citation_mapping_does_not_guess():
    pages = [["document.pdf", 7], ["document.pdf", 33]]
    result = validate_answer(dict(answer="4", status="SUPPORTED", evidence_images=[2]), pages)
    assert result["citations"] == [["document.pdf", 33]]
    for indices in ([], [0], [3], [True], ["2"]):
        with pytest.raises(ValueError):
            validate_answer(dict(answer="4", status="SUPPORTED", evidence_images=indices), pages)


def test_abstention_cannot_claim_support():
    with pytest.raises(ValueError):
        validate_answer(dict(answer="", status="NOT_FOUND", evidence_images=[1]), [["a.pdf", 1]])


@pytest.mark.parametrize("extra", [{}, {"new_table": True}, {"unit": "USD"}])
def test_header_inheritance_rejects_unsupported_continuation(extra):
    pages = [dict(doc="a.pdf", page=1, text="| No | Value |\n|---|---|\n| 1 | 20 |", unit="INR"),
             dict(doc="a.pdf", page=2, text="| | |\n|---|---|\n| 8 | 40 |", **extra)]
    assert enrich_v4(pages)[1] == []


def test_ui_routes_and_invalid_uploads():
    client = TestClient(app)
    assert "The answer has a context" in client.get("/").text
    assert client.get("/static/studio.js").status_code == 200
    bundle = client.get("/api/bootstrap").json()
    assert len(bundle["questions"]) == 60 and bundle["links_map"]
    assert client.get("/api/page_image", params={"doc":"../secret.pdf","page":1}).status_code == 400
    assert client.post("/api/live/analyze_pdf", files={"file":("bad.pdf",b"%PDF invalid")}).status_code == 400


def test_live_upload_reports_page_limit_and_no_false_matches():
    doc=pymupdf.open()
    for _ in range(81):
        doc.new_page().insert_text((50,50), "A public document")
    with TestClient(app) as client:
        response=client.post("/api/live/analyze_pdf?question=nonexistentkeyword",
                             files={"file":("test.pdf",doc.tobytes(),"application/pdf")})
    doc.close()
    assert response.status_code == 200
    result=response.json()
    assert result["page_count_total"] == 81
    assert result["pages_analyzed"] == 80 and result["truncated"]
    assert result["top_matches"] == []
