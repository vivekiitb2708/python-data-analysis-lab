import json
import unittest

from stream_profile import profile


def row(i, text="answer"):
    return json.dumps(dict(id=i,model="m",category="c",response=text))


class StreamTests(unittest.TestCase):
    def test_single_pass(self):
        result = profile(iter([row("1","abc"),row("1"),row("2","abcde"),"bad"]))
        self.assertEqual(result["accepted"],2)
        self.assertEqual(result["errors"],{"duplicate_id":1,"malformed_json":1})
        self.assertEqual(result["response_characters"],{"minimum":3,"maximum":5,"mean":4})

    def test_no_raw_data(self):
        result = profile([row("secret-id","secret-value")])
        self.assertNotIn("secret",json.dumps(result))

    def test_invalid_before_valid(self):
        self.assertEqual(profile([row("x",""),row("x")])["accepted"],1)

    def test_duplicate_keys(self):
        self.assertEqual(profile(['{"id":"a","id":"b"}'])["errors"],{"malformed_json":1})

    def test_bounds_and_empty(self):
        self.assertEqual(profile([row("a","long")],max_response=2)["errors"],{"oversized_response":1})
        self.assertEqual(profile(["x"*100],max_response=2,max_line=50)["errors"],{"oversized_line":1})
        self.assertIsNone(profile([])["response_characters"]["mean"])
