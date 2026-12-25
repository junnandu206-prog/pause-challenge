"""python -B -m unittest -v test_pause_clock.py，合成的 ffprobe 数据无需外部程序。"""
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import pause_clock as clock


HERE = Path(__file__).resolve().parent


class PauseClockTests(unittest.TestCase):
    def setUp(self):
        self.plan = clock.load_json(HERE / "example.json")

    def test_closed_hit_interval_and_cues(self):
        rows = list(clock.frame_rows(self.plan))
        self.assertEqual(len(rows), 15)
        self.assertEqual([r["frame"] for r in rows if r["win"]], [3, 4, 8, 12])
        self.assertEqual([r["frame"] for r in rows if r["egg"]], [1, 2, 6, 7, 10, 11])
        self.assertEqual([r["signed_ms"] for r in rows[:6]], [None, -125, -63, 0, 0, 63])
        self.assertEqual(rows[2]["ms"], 63)
        self.assertEqual(rows[-1]["phase"], "outro")

    def test_minimal_round_no_titles_or_eggs(self):
        self.plan.update(fps="30000/1001", frames=3, intro=0, outro=3, eggs=[],
                         shots=[dict(i=0, j=0, start=0, hit=1, last=1, end=3)])
        self.assertEqual([r["score"] for r in clock.frame_rows(self.plan)], [-1, 0, 1])
        self.assertEqual(clock.milliseconds(-15, Fraction(30000, 1001)), -501)

    def test_bad_plan(self):
        for key, value in (("fps", False), ("fps", "30"), ("fps", 0), ("frames", 14.5),
                           ("intro", 2), ("outro", 15), ("eggs", [3]), ("eggs", [2, 2]),
                           ("eggs", [True]), ("eggs", [0]), ("shots", [])):
            with self.subTest(field=key, value=value), self.assertRaises(ValueError):
                clock.validate_plan(dict(self.plan, **{key: value}))

    def test_missing_early_late_gap_overlap_and_order(self):
        for patch in (dict(start=5), dict(start=7), dict(hit=6), dict(hit=9), dict(last=7),
                      dict(last=9), dict(j=0), dict(j=2), dict(i=2, j=0), dict(j=True)):
            plan = dict(self.plan, shots=list(self.plan["shots"]))
            plan["shots"][1] = dict(plan["shots"][1], **patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                clock.validate_plan(plan)

    def test_observed_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            actual = Path(tmp) / "actual.csv"
            clock.write_csv(self.plan, actual)
            clock.check_observed(self.plan, actual)
            actual.write_text(actual.read_text(encoding="utf-8-sig").replace("-63,63", "-62,62"),
                              encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "观察帧 2"):
                clock.check_observed(self.plan, actual)
            actual = Path(tmp) / "actual.json"
            rows = list(clock.frame_rows(self.plan))
            rows[0] = dict(frame=0, intro=True)
            rows[-1] = dict(frame=14, outro=True, i=1, j=0, score=None)
            actual.write_text(json.dumps(rows), encoding="utf-8")
            clock.check_observed(self.plan, actual)
            for bad in (rows[:-1], rows + rows[-1:], rows[:2] + rows[3:],
                        [rows[0], rows[0]] + rows[2:]):
                actual.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaises(ValueError):
                    clock.check_observed(self.plan, actual)
            for field, value in (("score", 1), ("ms", -63), ("win", 0), ("egg", None)):
                bad = rows[:2] + [dict(rows[2], **{field: value})] + rows[3:]
                actual.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, field):
                    clock.check_observed(self.plan, actual)

    def test_probe_allows_timebase_quantization_and_nonzero_origin(self):
        self.plan["fps"] = 30
        probe = {"streams": [{"avg_frame_rate": "30/1", "time_base": "1/1000", "nb_read_frames": "15"}],
                 "frames": [{"pts": 48 + (n * 100 + 1) // 3} for n in range(15)]}
        self.assertEqual(clock.check_probe(self.plan, probe)["ticks_per_frame"], "100/3")
        probe["frames"][7]["pts"] += 1
        with self.assertRaisesRegex(ValueError, "PTS"):
            clock.check_probe(self.plan, probe)

    def test_probe_rejects_missing_repeat_reverse_drift_count_or_rate(self):
        stream = dict(avg_frame_rate="16/1", time_base="1/16000", nb_read_frames="15")
        frames = [{"pts": n * 1000} for n in range(15)]
        for bad in ({}, dict(pts=6000), dict(pts=5900), dict(pts=7001), dict(pts=9000)):
            probe = dict(streams=[stream], frames=frames[:7] + [bad] + frames[8:])
            with self.subTest(frame=bad), self.assertRaisesRegex(ValueError, "PTS"):
                clock.check_probe(self.plan, probe)
        for info in (dict(nb_read_frames="14"), dict(avg_frame_rate="17/1"), dict(time_base="0/0")):
            with self.subTest(stream=info), self.assertRaises(ValueError):
                clock.check_probe(self.plan, dict(streams=[dict(stream, **info)], frames=frames))
        with self.assertRaisesRegex(ValueError, "解码帧数"):
            clock.check_probe(self.plan, dict(streams=[stream], frames=frames[:-1]))


if __name__ == "__main__":
    unittest.main()
