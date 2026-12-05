import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from analyze import analyze  # noqa: E402
from capture import Recorder, reserve_stem, write_outputs  # noqa: E402
from myoframes import T_DATA, encode  # noqa: E402

LEFT = SimpleNamespace(name="left")
OS_DELAY = 0.008     # OS reports the click 8 ms after the physical click
LEAD = 0.100         # muscle onset 100 ms before the physical click
BASE_NS = 10**12


def make(folder, exp, seconds=30, clicks=(), bursts=(), snaps=(), pulse_bpm=None, seed=0):
    rng = np.random.default_rng(seed)
    n = int(seconds * 1000)
    t = np.arange(n) / 1000
    pz = 1650 + rng.normal(0, 3, n)
    imu = rng.normal(0, 3, (n, 3)) + [0, 0, 1000]
    for b0, dur in bursts:
        m = (t >= b0) & (t < b0 + dur)
        pz[m] += rng.normal(0, 40, m.sum())
        imu[m] += rng.normal(0, 15, (m.sum(), 3))
    for s in snaps:
        m = (t >= s) & (t < s + 0.004)
        pz[m] += 400
    pulse = 1600 + (300 * np.maximum(0, np.sin(2 * np.pi * pulse_bpm / 60 * t)) ** 3 if pulse_bpm else 0) + rng.normal(0, 2, n)
    r = Recorder()
    for k0 in range(0, n, 10):
        chunk = b"".join(
            encode(T_DATA, k, int(pz[k]), 900, 800, int(pulse[k]) if np.ndim(pulse) else 1600, 0, 0, 0,
                   *(int(v) for v in imu[k]))
            for k in range(k0, min(k0 + 10, n)))
        r.on_bytes(chunk, BASE_NS + int((k0 + 9) * 1e6) + 300_000 + int(rng.exponential(200_000)))
    for c in clicks:
        tn = BASE_NS + int((c + OS_DELAY) * 1e9)
        r.on_click(0, 0, LEFT, True, t=tn)
        r.on_click(0, 0, LEFT, False, t=tn + 80_000_000)
    stem = reserve_stem(folder, exp)
    write_outputs(r, folder, stem, {"exp": exp, "subject": "sim", "stem": stem})


def test_pipeline_recovers_known_onset(tmp_path):
    data, rep = tmp_path / "data", tmp_path / "rep"
    rep.mkdir()
    rng = np.random.default_rng(3)
    ck = np.cumsum(rng.uniform(1.2, 2.5, 14)) + 1
    ck = ck[ck < 28]
    make(data, "E0b", clicks=ck, snaps=ck, seed=1)
    make(data, "E1", seed=2)
    make(data, "E2", bursts=[(s, 2.0) for s in range(2, 28, 4)], seed=4)
    make(data, "E3", clicks=ck, bursts=[(c - LEAD, 0.2) for c in ck], seed=5)
    make(data, "E7a", clicks=ck, seed=6)
    make(data, "E10", pulse_bpm=72, seed=7)
    out = analyze(data, rep, "2099-01-01")
    s = json.loads((rep / "img" / "sensor_tests_2099-01-01" / "summary.json").read_text())
    # calibration: snap - OS time = -8 ms
    assert abs(s["calibration"]["offset_ms"] + 8) < 3
    assert s["detect_pct"]["E3|sim|click|piezo_a"] >= 90
    assert s["detect_pct"]["E3|sim|click|imu_vib"] >= 90
    assert s["detect_pct"]["E7A|sim|click|piezo_a"] <= 10
    assert s["snr"]["sim|piezo_a"] > 3
    assert s["verdicts"]["piezo_a|sim"] == "PASS"
    assert s["verdicts"]["imu_vib|sim"] == "PASS"
    text = out.read_text()
    assert "| 72" in text or "| 71" in text or "| 73" in text  # BPM
    pulse_rows = [ln for ln in text.splitlines() if ln.startswith("| E1 ") and "regular" in ln]
    assert pulse_rows, "noise-only file must not report a pulse"
    assert "PASS" in text
    assert (rep / "img" / "sensor_tests_2099-01-01" / "triggered_click.png").exists()
    # second run never overwrites the first report
    out2 = analyze(data, rep, "2099-01-01")
    assert out2 != out and out.exists()
