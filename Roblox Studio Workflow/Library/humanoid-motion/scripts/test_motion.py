"""Run from any directory with Python 3.9 or later."""
import json
import unittest
from pathlib import Path
from check_motion import audit


class Checks(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).resolve().parents[1]/"examples"/"platform.json"
        self.take = json.loads(src.read_text(encoding="utf-8"))

    def test_platform_and_slip(self):
        self.assertEqual(audit(self.take)["status"],"within limits")
        self.take["tracks"]["sole"][2][0] += .03
        self.assertEqual(audit(self.take)["results"][0]["flagged"],[12])

    def test_boundaries(self):
        self.take["tracks"]["ankle"][1][2] = -.2
        self.take["tracks"]["sole"][3][2] = -.02
        r = audit(self.take)["results"]
        self.assertEqual(r[1]["flagged"],[11])
        self.assertEqual(r[2]["flagged"],[13])

    def test_airborne(self):
        self.take["tracks"]["mass"] = [[f/24,0,1+4.905*f*(3-f)/24**2] for f in range(4)]
        self.take["checks"] = [dict(type="flight",points=["mass"],gravity=[0,0,-9.81],tol=.0001)]
        self.assertEqual(audit(self.take)["status"],"within limits")
        self.take["tracks"]["mass"][1][0] += .01
        self.assertEqual(audit(self.take)["results"][0]["flagged"],[11])

    def test_bend_reversal(self):
        self.take["tracks"] = dict(a=[[0,0,0]]*2,b=[[1,0,0]]*2,c=[[1,1,0],[1,-1,0]],z=[[0,0,1]]*2)
        self.take["checks"] = [
            dict(type="bend",points=["a","b","c"],range=[89,91],tol=0),
            dict(type="signed_bend",points=["a","b","c","a","z"],range=[89,91],tol=0)]
        r = audit(self.take)["results"]
        self.assertEqual(r[0]["flagged"],[])
        self.assertEqual(r[1]["flagged"],[11])

    def test_intervals(self):
        self.take["checks"] = [
            dict(type="gap",points=["sole","deck"],tol=.01,frames=[10,11]),
            dict(type="speed",points=["sole"],range=[2,2.5],tol=0),
            dict(type="length",points=["sole","ankle"],rest=.07,tol=.001)]
        self.take["tracks"]["sole"][3][0] += .06
        self.assertEqual([r["flagged"] for r in audit(self.take)["results"]],[[],[13],[13]])

    def test_bad_data(self):
        self.take["checks"][0]["frames"] = [10,15]
        with self.assertRaises(ValueError):
            audit(self.take)
        self.take["checks"][0]["frames"] = [10,13]
        self.take["tracks"]["hip"][0][0] = float("nan")
        with self.assertRaises(ValueError):
            audit(self.take)


if __name__ == "__main__":
    unittest.main()
