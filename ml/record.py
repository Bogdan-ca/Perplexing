"""Record band signals together with keyboard and mouse events, one folder per segment.

    python ml/record.py --sim --participant P00
    python ml/record.py --port COM5 --participant P01 --only typing
"""
import argparse
import json
import time
from pathlib import Path

import pandas as pd
from pynput import keyboard, mouse

from band import COLUMNS, Band, fit_clock

DATA_DIR = Path(__file__).parent / "data"
SEGMENTS = {  # name: seconds
    "rest": 60,
    "typing": 120,
    "mouse_click": 90,
    "touchpad": 90,
    "attack_bot_rest": 60,
    "attack_bot_mimic": 60,
    "attack_no_wearer": 30,
}
EVENT_COLUMNS = ["t_ns", "kind", "key", "button", "x", "y", "injected"]


class Recorder:
    """Owns the band stream; listens to input events only while a segment runs."""

    def __init__(self, band, participant):
        self.band = band
        self.participant = participant
        self.events = []
        self._listeners = []

    def _add(self, kind, key="", button="", x="", y="", injected=False):
        self.events.append((time.perf_counter_ns(), kind, key, button, x, y, int(injected)))
        if self.band.sim and kind in ("key_down", "click_down") and not injected:
            self.band.sim.on_event()

    def _on_key(self, kind):
        def handler(key, injected=False):
            name = getattr(key, "char", None) or getattr(key, "name", None) or f"vk{getattr(key, 'vk', '')}"
            self._add(kind, key=name, injected=injected)
        return handler

    def _on_click(self, x, y, button, pressed, injected=False):
        self._add("click_down" if pressed else "click_up", button=button.name, x=x, y=y, injected=injected)

    def _on_move(self, x, y, injected=False):
        self._add("move", x=x, y=y, injected=injected)

    def start_segment(self):
        self.events = []
        self.band.samples = []
        self._listeners = [
            keyboard.Listener(on_press=self._on_key("key_down"), on_release=self._on_key("key_up")),
            mouse.Listener(on_click=self._on_click, on_move=self._on_move),
        ]
        for listener in self._listeners:
            listener.start()

    def stop_segment(self, segment):
        """Stop listening, save the segment and return its meta dict."""
        for listener in self._listeners:
            listener.stop()
        signals = pd.DataFrame(list(self.band.samples), columns=COLUMNS)  # copy: the band thread keeps appending
        events = pd.DataFrame(self.events, columns=EVENT_COLUMNS)

        out = DATA_DIR / self.participant / segment
        take = 1
        while out.exists():  # never overwrite a recording
            take += 1
            out = DATA_DIR / self.participant / f"{segment}_{take}"
        out.mkdir(parents=True)

        meta = {
            "participant": self.participant,
            "segment": segment,
            "source": "sim" if self.band.sim else self.band.port,
            "recorded_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "n_samples": len(signals),
            "n_events": {k: int(v) for k, v in events["kind"].value_counts().items()},
            "n_injected": int(events["injected"].sum()),
            "bad_lines": self.band.bad_lines,
            "band_error": self.band.error,
        }
        if len(signals) > 1:
            t_ns, clock = fit_clock(signals["t_us"], signals["arrival_ns"])
            signals.insert(0, "t_ns", t_ns)
            span_s = (signals["t_us"].iloc[-1] - signals["t_us"].iloc[0]) / 1e6
            meta["rate_hz"] = round((len(signals) - 1) / span_s, 2)
            meta["dropped_samples"] = int((signals["seq"].diff().dropna() - 1).clip(lower=0).sum())
            meta.update(clock)
        signals.to_csv(out / "signals.csv", index=False)
        events.to_csv(out / "events.csv", index=False)
        (out / "meta.json").write_text(json.dumps(meta, indent=2))
        meta["folder"] = str(out)
        return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--sim", action="store_true", help="use the simulator instead of the band")
    src.add_argument("--port", help="serial port of the band, e.g. COM5")
    ap.add_argument("--participant", required=True, help="participant ID, e.g. P01 (no names)")
    ap.add_argument("--only", choices=SEGMENTS, help="record a single segment")
    ap.add_argument("--seconds", type=float, help="override the segment length (for quick tests)")
    args = ap.parse_args()

    band = Band(args.port)
    band.start()
    time.sleep(1.0)
    if not band.samples:
        raise SystemExit(f"No samples from the band. {band.error or 'Check the port and the firmware.'}")

    recorder = Recorder(band, args.participant)
    for segment in [args.only] if args.only else SEGMENTS:
        seconds = args.seconds or SEGMENTS[segment]
        input(f"\n[{segment}] {seconds:g} s. Press Enter to start...")
        recorder.start_segment()
        for left in range(int(seconds), 0, -1):
            print(f"\r  {left:3d} s ", end="", flush=True)
            time.sleep(1)
        meta = recorder.stop_segment(segment)
        print("\r" + json.dumps(meta, indent=2))
    band.stop()


if __name__ == "__main__":
    main()
