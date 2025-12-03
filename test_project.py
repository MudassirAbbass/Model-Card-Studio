import unittest, tempfile, json
from pathlib import Path
import main as m


class Tests(unittest.TestCase):
    def test_counts(self):
        r = m.metrics([dict(actual=1,score=.5),dict(actual=0,score=.6)],.5)
        self.assertEqual(r['precision'], .5)
        self.assertAlmostEqual(r['f1'], 2/3)

    def test_undefined(self):
        self.assertIsNone(m.metrics([dict(actual=0,score=.2)], .5)['recall'])

    def test_validation(self):
        with self.assertRaises(ValueError):
            m.validate({})
        with self.assertRaises(ValueError):
            m.metrics([dict(actual=1, score='nan')], .5)


    def test_card_escaping(self):
        card=json.loads(Path('card.json').read_text())
        card['name']='<Example>'
        html=m.webpage(dict(card=card,metrics={'Overall':{'n':2}},threshold=.5,sha256='test'))
        self.assertIn('&lt;Example&gt;',html)
