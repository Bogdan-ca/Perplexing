"""Generate SYNTHETIC participants offline, in the recorder's file format.

    python ml/sim_data.py            # writes ml/data_sim/S01..S04/<segment>/

Unlike the live simulator, signals here are shaped the way we expect the body to behave:
the fsr (muscle bulge under the strap) rises 80-150 ms BEFORE the press, the three piezos ring at
impact with different strengths, participants differ, keys of the other hand give no signal, and
typing corrupts the PPG. piezo4 and flex are not on the final hardware: they are 0.
These numbers are assumptions for testing the pipeline. They are not measurements.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

FS = 1000
OUT_DIR = Path(__file__).parent / "data_sim"
SEGMENTS = {"rest": 60, "typing": 120, "mouse_click": 90, "touchpad": 90,
            "attack_bot_rest": 60, "attack_bot_mimic": 60, "attack_no_wearer": 30}
TEXT = ("un om bun munceste mult in fiecare zi. joi mergem cu un prieten la munte, unde ninge mult iarna. "
        "nimeni nu stie cum huruie un tren vechi prin tunel. mama mea numara nuci, alune si muguri in gradina. ")
LEFT_HAND = set("qwertasdfgzxcvb12345")
RIGHT_INDEX = set("yuhjnm67")
PIEZO_GAIN = (1.0, 0.7, 0.45)  # piezo1-3 sit on different spots of the forearm


def new_participant(rng):
    return {
        "fsr_amp": rng.uniform(250, 700), "fsr_noise": rng.uniform(3, 10),
        "lead_ms": rng.uniform(95, 135), "lead_sd_ms": rng.uniform(8, 18),
        "piezo_amp": rng.uniform(300, 800), "piezo_noise": rng.uniform(5, 14),
        "bpm": rng.uniform(58, 88), "ppg_amp": rng.uniform(150, 400), "ppg_noise": rng.uniform(4, 10),
        "key_interval_s": rng.uniform(0.14, 0.24),
    }


class Segment:
    """Signal arrays for one segment plus the list of input events."""

    def __init__(self, seconds, p, rng, pulse=True):
        self.n, self.p, self.rng = int(seconds * FS), p, rng
        n = self.n
        t = np.arange(n) / FS
        self.piezo = np.zeros(n)  # impact ring; gain and noise per piezo are added in save()
        self.fsr = 1800 + 20 * np.sin(2 * np.pi * t / 37 + rng.uniform(0, 6)) + rng.normal(0, p["fsr_noise"], n)
        self.ppg = 2400 + 15 * np.sin(2 * np.pi * t / 23 + rng.uniform(0, 6)) + rng.normal(0, p["ppg_noise"], n)
        self.acc = np.array([0.012, -0.981, 0.104]) + rng.normal(0, 0.003, (n, 3))
        self.events = []  # (sample index, kind, key, button, x, y, injected)
        if pulse:
            beat = rng.uniform(0, 1)
            while beat < seconds:
                self._add(self.ppg, int(beat * FS) - 300, p["ppg_amp"] * np.exp(-((np.arange(600) - 300) / 70) ** 2))
                beat += 60 / p["bpm"] * rng.normal(1, 0.03)

    def _add(self, target, start, wave):
        lo, hi = max(start, 0), min(start + len(wave), self.n)
        if lo < hi:
            target[lo:hi] += wave[lo - start:hi - start]

    def fsr_bump(self, i, scale=1.0, lead_ms=None):
        p, rng = self.p, self.rng
        if lead_ms is None:
            lead_ms = np.clip(rng.normal(p["lead_ms"], p["lead_sd_ms"]), 80, 150)
        amp = p["fsr_amp"] * scale * rng.uniform(0.7, 1.3)
        rise = int(lead_ms) + rng.integers(0, 20)  # onset `lead` before the press, peak just after it
        wave = np.concatenate([amp * 0.5 * (1 - np.cos(np.pi * np.arange(rise) / rise)),
                               amp * np.exp(-np.arange(400) / rng.uniform(50, 90))])
        self._add(self.fsr, i - int(lead_ms), wave)

    def impact(self, i, scale=1.0):
        """Piezo ring and a small wrist jolt at the moment of contact."""
        rng, k = self.rng, np.arange(80)
        ring = np.exp(-k / rng.uniform(8, 15)) * np.sin(2 * np.pi * rng.uniform(100, 200) * k / FS)
        self._add(self.piezo, i + rng.integers(0, 3), self.p["piezo_amp"] * scale * rng.uniform(0.7, 1.3) * ring)
        self._add(self.acc[:, 2], i, 0.04 * scale * np.exp(-k / 20) * np.sin(2 * np.pi * 30 * k / FS))

    def ppg_artifact(self, i):
        rng = self.rng
        width = rng.uniform(60, 150)
        wave = rng.choice([-1, 1]) * rng.uniform(0.5, 2) * self.p["ppg_amp"] * np.exp(-((np.arange(600) - 300) / width) ** 2)
        self._add(self.ppg, i + rng.integers(-50, 100) - 300, wave)

    def press(self, i, kind, key="", button="", injected=0, hold_ms=None):
        hold = int(hold_ms or self.rng.uniform(60, 120))
        self.events.append((i, f"{kind}_down", key, button, "", "", injected))
        self.events.append((i + hold, f"{kind}_up", key, button, "", "", injected))

    def moves(self, i_end, injected):
        x, y = self.rng.integers(100, 800, 2)
        for i in range(i_end - 400, i_end, 12):
            x, y = x + self.rng.integers(-8, 9), y + self.rng.integers(-8, 9)
            self.events.append((i, "move", "", "", x, y, injected))


def human_typing(seg):
    rng, p, t = seg.rng, seg.p, 1.0
    words_left = rng.integers(5, 10)
    for ch in TEXT * 20:
        i = int(t * FS)
        if i > seg.n - 500:
            break
        seg.press(i, "key", key="space" if ch == " " else ch)
        if ch in RIGHT_INDEX:
            seg.fsr_bump(i)
            seg.impact(i)
            seg.ppg_artifact(i)
        elif ch not in LEFT_HAND:  # another finger of the band hand: weaker signal
            scale = rng.uniform(0.2, 0.6)
            seg.fsr_bump(i, scale)
            seg.impact(i, scale)
            seg.ppg_artifact(i)
        t += max(0.06, rng.lognormal(np.log(p["key_interval_s"]), 0.35))
        if ch == " ":
            words_left -= 1
            t += rng.uniform(0.2, 0.6)
            if words_left == 0:  # look back at the text to copy
                words_left = rng.integers(5, 10)
                t += rng.uniform(1.5, 3.5)


def human_clicks(seg, scale):
    rng, t = seg.rng, 1.5
    while t < seg.n / FS - 1:
        i = int(t * FS)
        seg.moves(i, 0)
        seg.acc[max(i - 400, 0):i] += rng.normal(0, 0.01, (min(i, 400), 3))  # arm moves with the mouse
        seg.press(i, "click", button="left")
        seg.fsr_bump(i, scale)
        seg.impact(i, scale)
        seg.ppg_artifact(i)
        t += rng.uniform(1, 3)


def bot(seg):
    rng, t = seg.rng, 1.0
    while True:
        for ch in " ".join(rng.choice(TEXT.replace(".", "").replace(",", "").split(), rng.integers(3, 8))) + " ":
            if t > seg.n / FS - 1:
                return
            seg.press(int(t * FS), "key", key="space" if ch == " " else ch, injected=1, hold_ms=rng.uniform(50, 110))
            t += rng.uniform(0.08, 0.6 if ch == " " else 0.3)
        for _ in range(rng.integers(2, 5)):
            t += rng.uniform(0.8, 2.5)
            if t > seg.n / FS - 1:
                return
            seg.moves(int(t * FS), 1)
            seg.press(int(t * FS), "click", button="left", injected=1)


def build_segment(name, p, rng):
    seg = Segment(SEGMENTS[name], p, rng, pulse=name != "attack_no_wearer")
    if name == "typing":
        human_typing(seg)
    elif name == "mouse_click":
        human_clicks(seg, 1.0)
    elif name == "touchpad":
        human_clicks(seg, 0.6)
    elif name.startswith("attack"):
        bot(seg)
    if name == "attack_bot_mimic":  # fingers wiggle in the air: the fsr moves at random, nothing is hit
        for i in np.flatnonzero(rng.random(seg.n) < 1.5 / FS):
            seg.fsr_bump(i, lead_ms=rng.uniform(60, 160))
            seg.impact(i, 0.03)
            seg.ppg_artifact(i)
    return seg


def save(seg, name, participant, start_ns, out_dir):
    out = out_dir / participant / name
    out.mkdir(parents=True, exist_ok=True)
    t_ns = start_ns + np.arange(seg.n) * 1_000_000
    adc = lambda x: np.clip(x, 0, 4095).astype(int)
    acc_mg = (seg.acc * 1000).round().astype(int)[::10].repeat(10, axis=0)[:seg.n]  # the IMU updates once per frame
    gyro = seg.rng.normal(0, 5, (seg.n // 10 + 1, 3)).astype(int).repeat(10, axis=0)[:seg.n]
    signals = pd.DataFrame({  # same columns as the recorder; channels we do not simulate are 0, like unwired ones
        "t_ns": t_ns, "arrival_ns": t_ns + 5_000_000, "seq": np.arange(seg.n) // 10, "t_us": np.arange(seg.n) * 1000,
        **{f"piezo{k + 1}": adc(2048 + gain * seg.piezo + seg.rng.normal(0, seg.p["piezo_noise"], seg.n))
           for k, gain in enumerate(PIEZO_GAIN)}, "piezo4": 0, "fsr": adc(seg.fsr),
        "pulse": adc(seg.ppg), "flex": 0,
        "ax_mg": acc_mg[:, 0], "ay_mg": acc_mg[:, 1], "az_mg": acc_mg[:, 2],
        "gx_ddps": gyro[:, 0], "gy_ddps": gyro[:, 1], "gz_ddps": gyro[:, 2],
    })
    events = pd.DataFrame(sorted(seg.events, key=lambda e: e[0]),
                          columns=["t_ns", "kind", "key", "button", "x", "y", "injected"])
    events["t_ns"] = start_ns + events["t_ns"] * 1_000_000
    signals.to_csv(out / "signals.csv", index=False)
    events.to_csv(out / "events.csv", index=False)
    meta = {"participant": participant, "segment": name, "source": "synthetic", "n_samples": seg.n,
            "n_events": {k: int(v) for k, v in events["kind"].value_counts().items()},
            "n_injected": int(events["injected"].sum()), "rate_hz": float(FS), "dropped_samples": 0,
            "sim_params": {k: round(float(v), 3) for k, v in seg.p.items()}}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    ap.add_argument("--participants", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    for n in range(1, args.participants + 1):
        participant, p, start_ns = f"S{n:02d}", new_participant(rng), 10**12
        for name, seconds in SEGMENTS.items():
            save(build_segment(name, p, rng), name, participant, start_ns, args.out)
            start_ns += (seconds + 5) * 10**9
        print(f"{participant}: lead {p['lead_ms']:.0f} ms, fsr amp {p['fsr_amp']:.0f}, {p['bpm']:.0f} bpm")
    print(f"Synthetic data written to {args.out}")


if __name__ == "__main__":
    main()
