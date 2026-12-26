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
])
def test_rejects_unverified_addition(bad):
    with pytest.raises(ValueError):
        add_cited_operands(bad, PAGES, TEXT)
