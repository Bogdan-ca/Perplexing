"""Move rule: the arm has to move the way the cursor moves (twin of firmware move_judge.h)."""
from pathlib import Path

import numpy as np
import pytest

from perplex_app import move_rule as M

REC = Path(__file__).resolve().parents[1] / "recordings"


def _synthetic(follow: bool, seed=3):
    """50 Hz gyro for 20 s; the cursor moves in bursts. Human: the wrist turns during each burst."""
    rng = np.random.default_rng(seed)
    t = np.arange(20 * M.FS) * M.BIN_US + 1_000_000
    gyro = rng.normal(0, 20, (len(t), 3))  # 0.1 deg/s, rest noise
    bursts = [(s, s + 0.7) for s in np.arange(4.0, 19.0, 1.6)]
    mt, md = [], []
    for a, b in bursts:
        tt = np.arange(a, b, 0.01)
        mt += list((tt * 1e6 + 1_000_000).astype(np.int64)); md += [8.0] * len(tt)  # 800 px/s
        if follow:
            on = (t >= a * 1e6 + 1_000_000) & (t < b * 1e6 + 1_000_000)
            gyro[on] += rng.normal(600, 150, (on.sum(), 3))
    return t, gyro, np.array(mt, np.int64), np.array(md), int(t[-1])


def test_judge_binds_when_wrist_follows_the_cursor():
    t, g, mt, md, te = _synthetic(follow=True)
    v = M.judge(t, g, mt, md, te)
    assert v["bound"] and v["reasons"] == 0 and v["r"] > M.R_MIN


def test_judge_rejects_cursor_moving_while_the_arm_rests():
    t, g, mt, md, te = _synthetic(follow=False)
    v = M.judge(t, g, mt, md, te)
    assert not v["bound"] and v["reasons"] & M.LOW_CORR


def test_judge_without_imu_says_so():
    v = M.judge(np.array([], np.int64), np.zeros((0, 3)), np.array([1], np.int64), np.array([5.0]), 10**7)
    assert v == {"r": 0.0, "moving": 0.0, "bound": False, "reasons": M.NO_IMU}


@pytest.mark.skipif(not (REC / "MOVE2").exists(), reason="real recording not present (recordings/ is gitignored)")
def test_move2_real_binds_and_shifted_cursor_does_not():
    """MOVE2: real wearer moving the mouse. Real windows bind ~65 %, the cursor from 10-30 s away < 10 %."""
    r = M.evaluate(REC / "MOVE2")
    assert r["pages"] >= 50
    assert 0.55 <= r["bound_real"] <= 0.75
    assert r["bound_fake"] < 0.10
    assert r["r_real_median"] > r["r_fake_p95"]
