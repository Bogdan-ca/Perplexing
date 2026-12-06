"""Baseline for the paper: the team's click/key rule, on our recordings.

The rule is not rewritten here. packages/app/perplex_app/judge.py (the Python twin of the band
firmware) is imported unchanged and fed a recording as if it were live: a press is "bound" when,
on any wired piezo, activity rises above median + 3 MAD of the quiet baseline 20-300 ms before it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages" / "app"))
from perplex_app.judge import Judge  # noqa: E402
from perplex_app.stream import Batch, Sample  # noqa: E402

from band import ANALOG, unwrap_us  # noqa: E402  (ANALOG: same channel order as theirs)

BATCH = 50  # samples per batch, as a serial read would deliver them


def rule_bound(signals, press_ns, kinds):
    """Their verdict for every press of one recording.

    signals: the recorder's table. press_ns: laptop time of each press, in time order.
    kinds: "click" or "key" per press. Returns a list of True / False.
    """
    judge = Judge()  # their defaults: k_piezo = 3, window 20-300 ms, 1 kHz
    t_ns, t_us = signals["t_ns"].to_numpy(), unwrap_us(signals["t_us"])
    seq, values = signals["seq"].to_numpy(), signals[ANALOG].to_numpy()
    events, n = [], 0
    for a in range(0, len(signals), BATCH):
        b = min(a + BATCH, len(signals))
        while n < len(press_ns) and press_ns[n] <= t_ns[b - 1]:  # their app adds an event when the OS reports it
            events.append(judge.add_event(int(press_ns[n]), kinds[n]))
            n += 1
        # Arrival = the aligned time of the batch's last sample, so their clock offset is exact.
        judge.ingest(Batch(int(t_ns[b - 1]), [Sample(int(seq[i]), int(t_us[i]), tuple(values[i])) for i in range(a, b)]))
        judge.poll(int(t_ns[b - 1]))
    events += [judge.add_event(int(t), k) for t, k in zip(press_ns[n:], kinds[n:])]  # after the signal ends: no data
    return [bool(ev.result and ev.result["bound"]) for ev in events]
