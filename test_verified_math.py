import pytest
from verified_math import add_cited_operands


PAGES = [['aditya_l1.pdf', 2], ['chandrayaan3.pdf', 8]]
TEXT = {('aditya_l1.pdf', 2): 'Spacecraft Mass 1,480.7 kg',
        ('chandrayaan3.pdf', 8): 'Payload mass 3,895 kg'}
VALUES = {'operands': [{'value': '1480.7', 'unit': 'kg', 'evidence_image': 1},
                       {'value': '3895', 'unit': 'kg', 'evidence_image': 2}]}


def test_cited_addition():
    result = add_cited_operands(VALUES, PAGES, TEXT)
    assert result['answer'] == '5375.7 kg'
    assert result['citations'] == PAGES


@pytest.mark.parametrize('bad', [
    {'operands': []},
    {'operands': [{'value': '1480.7', 'unit': 'kg', 'evidence_image': 1},
                  {'value': '3896', 'unit': 'kg', 'evidence_image': 2}]},
    {'operands': [{'value': '1480.7', 'unit': 'kg', 'evidence_image': 1},
                  {'value': '3895', 'unit': 'g', 'evidence_image': 2}]},
    {'operands': [{'value': '1480', 'unit': 'kg', 'evidence_image': 1},
                  {'value': '3895', 'unit': 'kg', 'evidence_image': 2}]},
    {'operands': [{'value': '389', 'unit': 'kg', 'evidence_image': 2},
                  {'value': '1480.7', 'unit': 'kg', 'evidence_image': 1}]},
])
def test_rejects_unverified_addition(bad):
    with pytest.raises(ValueError):
        add_cited_operands(bad, PAGES, TEXT)


def test_workflow_uses_cited_operands(tmp_path, monkeypatch):
    import json
    import patram_reader
    import workflow

    row = {'system': 'hybrid_structural', 'id': 'sum-1', 'question': 'Add the two masses. What is the combined mass?',
           'gold': PAGES, 'gold_answer': '5375.7 kg', 'retrieved': PAGES}
    (tmp_path / 'retrieval.json').write_text(json.dumps([row]), encoding='utf-8')
    (tmp_path / 'pages.json').write_text(json.dumps([
        {'doc': doc, 'page': page, 'text': TEXT[(doc, page)]} for doc, page in PAGES]), encoding='utf-8')

    class Reader:
        def read(self, images, prompt):
            if 'Do not perform arithmetic' in prompt:
                return json.dumps(VALUES)
            return json.dumps({'answer': '4835.7 kg', 'status': 'SUPPORTED', 'evidence_images': [1, 2]})

    monkeypatch.setattr(patram_reader, 'PatramReader', Reader)
    monkeypatch.setattr(workflow, 'image', lambda path, page: None)
    workflow.answer(tmp_path, tmp_path)
    answer = json.loads((tmp_path / 'answers.json').read_text(encoding='utf-8'))[0]
    assert answer['answer'] == '5375.7 kg'
    assert answer['citations'] == PAGES
    assert answer['calculation']['operation'] == 'addition'

