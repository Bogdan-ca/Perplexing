import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from capture import Recorder, reserve_stem, write_outputs  # noqa: E402
from myoframes import T_DATA, T_MARKER, clean_counters, encode  # noqa: E402


def test_reserve_stem_case_insensitive_and_exclusive(tmp_path):
    (tmp_path / "E3_sensors.parquet").write_bytes(b"x")
    assert reserve_stem(tmp_path, "e3") == "e3_2"
    assert reserve_stem(tmp_path, "e3") == "e3_3"  # the previous call reserved _2
    assert reserve_stem(tmp_path, "a[b]*") == "a_b__"


def test_clean_counters_outlier_dup_reset():
    c = np.array([10, 11, 0xF0000000, 12, 12, 13, 5, 6, 7], dtype=np.int64)
    keep, info = clean_counters(c)
    assert info["outliers"] == 1 and info["non_increasing"] == 1 and info["resets"] == 1
    assert list(c[keep]) == [10, 11, 12, 13]  # longest segment kept
    w = np.array([2**32 - 2, 2**32 - 1, 0, 1], dtype=np.int64)  # a real wrap is not a reset
    keep, info = clean_counters(w)
    assert keep.all() and info["resets"] == 0


class FakeKey:
    def __init__(self, char, vk):
        self.char, self.vk = char, vk

    def __eq__(self, o):
        return self.char == o.char

    def __hash__(self):
        return hash(self.char)


def test_repeat_uses_physical_key_and_never_stores_chars(tmp_path):
    r = Recorder()
    r.on_press(FakeKey("A", 65), t=1_000)
    r.on_release(FakeKey("a", 65), t=2_000)  # shift released first
    r.on_press(FakeKey("A", 65), t=3_000)
    r.on_press(FakeKey("A", 65), t=4_000)  # held -> auto-repeat
    downs = [e for e in r.events if e[1] == "key_down"]
    assert [e[4] for e in downs] == [False, False, True]
    assert "'A'" not in repr(r) and "'a'" not in repr(r)
    # write a full recording and check no character reaches disk
    for i in range(3000):
        r.on_bytes(encode(T_DATA, i, 1650, 900, 800, 1600, 0, 0, 0, 0, 0, 1000), 1_000_000 * i + 5_000)
    r.on_bytes(encode(T_MARKER, 1500, 1), 1_500_000_000)
    stem = reserve_stem(tmp_path, "T")
    meta = write_outputs(r, tmp_path, stem, {"exp": "T"})
    ev = pd.read_csv(tmp_path / f"{stem}_events.csv")
    assert set(ev["key_class"].dropna()) <= {"letter", "other", "digit", "space", "enter", "backspace", "modifier"}
    assert ev["t_ns"].is_monotonic_increasing
    assert abs(meta["achieved_rate_hz"] - 1000) < 1
    # never overwrite
    try:
        write_outputs(r, tmp_path, stem, {"exp": "T"})
        raise AssertionError("second write must fail")
    except FileExistsError:
        pass
