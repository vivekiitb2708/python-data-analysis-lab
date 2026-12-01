import tempfile
import unittest
from pathlib import Path
from analysis import summarize, fit_line, read_measurements, analyze


class AnalysisTests(unittest.TestCase):
    def test_known_sample_variance(self):
        self.assertEqual(summarize([2, 4, 6])["sample_variance"], 4)

    def test_single_value_variance_undefined(self):
        self.assertIsNone(summarize([7])["sample_variance"])

    def test_empty_summary(self):
        with self.assertRaises(ValueError):
            summarize([])

    def test_known_line(self):
        result = fit_line([(0, 1), (1, 3), (2, 5)])
        self.assertAlmostEqual(result["slope"], 2)
        self.assertAlmostEqual(result["intercept"], 1)
        self.assertAlmostEqual(result["r_squared"], 1)

    def test_constant_concentration(self):
        with self.assertRaises(ValueError):
            fit_line([(1, 2), (1, 3)])

    def test_constant_response(self):
        self.assertIsNone(fit_line([(1, 2), (2, 2)])["r_squared"])

    def test_nonfinite_regression(self):
        with self.assertRaises(ValueError):
            fit_line([(1, 2), (2, float("inf"))])

    def test_dirty_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            path.write_text("concentration,absorbance\n0,1\n1,3\n2,NaN\n,4\n2,5,extra\n",
                            encoding="utf-8")
            valid, rejected = read_measurements(path)
            self.assertEqual(valid, [(0, 1), (1, 3)])
            self.assertEqual([r["row"] for r in rejected], [4, 5, 6])
            self.assertEqual(analyze(path)["regression"]["slope"], 2)

    def test_wrong_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("a,b\n1,2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_measurements(path)


if __name__ == "__main__":
    unittest.main()
