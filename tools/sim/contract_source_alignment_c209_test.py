"""A reader may quote its evidence without counting character positions (c209)."""
from contract_reading_c209_test import occurrence, read, safe


def run():
    text = 'Inspect the shutter. Then inspect the tally.'
    first = occurrence(text, [('method','Inspect'), ('site','the shutter','site1')], method='Inspect')
    second = occurrence(text, [('order','Then'), ('method','inspect'), ('item','the tally','item1')], method='Inspect')
    for row in (first, second):
        for part in row['parts']:
            del part['start'], part['end']
    reading = read(text, [first, second])
    assert safe(reading), reading
    for action in reading.plans[0]:
        for part in action['ranges']:
            assert text[part['start']:part['end']] == part['text']
    assert not safe(read(text.replace('Then', 'Never'), [first, second]))
    second['parts'][1].update(start=0, end=7)
    assert not safe(read(text, [first, second])), 'An explicit false coordinate cannot gain authority by relocation'
    assert not safe(read('Inspect the shutter. Inspect the shutter.', [first, first])), 'Ambiguous copied clause should be held'


if __name__ == '__main__':
    run()
    print('PASS unique source alignment, missing material, repeated terms and false coordinates')
