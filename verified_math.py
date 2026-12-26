"""Calculate an addition from two model-read operands and cited page images."""
import re
from decimal import Decimal, InvalidOperation


def add_cited_operands(value, retrieved, page_texts):
    operands = value.get('operands')
    if not isinstance(operands, list) or len(operands) != 2:
        raise ValueError('Two operands are required')
    numbers = []
    indices = []
    units = []
    for item in operands:
        if not isinstance(item, dict):
            raise ValueError('Operand must be an object')
        index = item.get('evidence_image')
        if type(index) is not int or not 1 <= index <= len(retrieved):
            raise ValueError('Invalid operand source image')
        raw = item.get('value')
        unit = item.get('unit')
        if not isinstance(raw, str) or not isinstance(unit, str) or not unit.strip():
            raise ValueError('Operand value and unit must be text')
        try:
            number = Decimal(raw.replace(',', '').strip())
        except InvalidOperation as error:
            raise ValueError('Operand is not numeric') from error
        if not number.is_finite():
            raise ValueError('Operand is not finite')
        source = page_texts.get(tuple(retrieved[index - 1]), '')
        normalized = ''.join(source.replace(',', '').split())
        target = raw.replace(',', '').strip()
        if not source or not re.search(rf'(?<![\d.]){re.escape(target)}(?![\d.])', normalized):
            raise ValueError('Operand is absent from its cited page transcription')
        numbers.append(number)
        indices.append(index)
        units.append(unit.strip().casefold())
    if indices[0] == indices[1] or units[0] != units[1]:
        raise ValueError('Operands need distinct pages and matching units')
    total = numbers[0] + numbers[1]
    answer = f"{format(total, 'f')} {operands[0]['unit'].strip()}"
    return {'answer': answer, 'status': 'SUPPORTED',
            'citations': [retrieved[i - 1] for i in indices],
            'calculation': {'operands': operands, 'operation': 'addition'}}
