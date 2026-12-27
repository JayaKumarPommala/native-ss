"""Integration with the NumPy-based solver, separate from the standalone Pages checks."""
import json
from pathlib import Path
import unittest

from solver_v4 import run_request

ROOT = Path(__file__).resolve().parents[1]


class KarnaDispatchTests(unittest.TestCase):
    def test_solver_dispatch(self):
        request = json.loads((ROOT/"examples/ss_manda_karna.json").read_text())
        result = run_request(request)
        archived = json.loads((ROOT/"benchmarks/ss-manda-karna/summary.json").read_text())
        self.assertEqual(result,archived["source"])
        with self.assertRaises(ValueError):
            run_request({**request,"counts":[1,2]})
