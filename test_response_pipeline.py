import json
import unittest
from response_pipeline import process, synthetic
class PipelineTests(unittest.TestCase):
    def row(self, **kw):
        return json.dumps(dict(id="1",model="m",category="c",response="ok") | kw)
    def test_synthetic(self):
        r = process(synthetic())
        self.assertEqual((r["total"],r["accepted"],r["rejected"]),(1000,900,100))
    def test_malformed(self):
        self.assertEqual(process(["{"])["errors"],{"malformed_json":1})
    def test_not_object(self):
        self.assertEqual(process(["[]"])["errors"],{"not_object":1})
    def test_missing(self):
        self.assertEqual(process(["{}"])["errors"],{"missing_field":1})
    def test_type(self):
        self.assertEqual(process([self.row(response=1)])["errors"],{"invalid_type":1})
    def test_blank_metadata(self):
        self.assertEqual(process([self.row(model=" ")])["errors"],{"blank_metadata":1})
    def test_blank_response(self):
        self.assertEqual(process([self.row(response=" ")])["errors"],{"blank_response":1})
    def test_oversized(self):
        self.assertEqual(process([self.row(response="x"*10001)])["errors"],{"oversized_response":1})
    def test_duplicate(self):
        self.assertEqual(process([self.row(),self.row()])["errors"],{"duplicate_id":1})
    def test_empty(self):
        self.assertEqual(process([])["total"],0)
