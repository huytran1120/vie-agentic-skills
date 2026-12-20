import json
from pathlib import Path
import unittest

from vas_core.workflow_format import validate


class WorkflowFormatTests(unittest.TestCase):
    def test_shared_fixtures(self):
        root = Path(__file__).resolve().parents[1]
        fixtures = root / 'tests/fixtures/workflow-v1'
        ids = {s['id'] for s in json.loads((root / 'skills_index.json').read_text())}
        flow = json.loads((fixtures / 'landing.json').read_text())
        self.assertEqual(validate(flow, ids), flow)
        for patch in [json.loads((fixtures / 'invalid.json').read_text()), {'version': True},
                      {'steps': []}, {'target': 'shell'}, {'command': 'anything'},
                      {'steps': flow['steps'] * 2}, {'steps': [{'skill': 'fake-1234', 'task': 'x'}]}]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                validate({**flow, **patch}, ids)
