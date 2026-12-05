import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from myoframes import (  # noqa: E402
    T_DATA, T_MARKER, T_STATUS, FrameParser, encode, fit_clock, unwrap_counter,
)


def data(c):
    return encode(T_DATA, c, 1650, 1651, 800, 1600, 0, 0, 0, -5, 10, 1000)


def test_roundtrip_all_types():
    p = FrameParser()
    out = p.feed(data(7) + encode(T_STATUS, 1000, 999, 2, 87, 0x02, 410, 998) + encode(T_MARKER, 1001, 3))
    assert [t for t, _ in out] == [T_DATA, T_STATUS, T_MARKER]
    assert out[0][1] == (7, 1650, 1651, 800, 1600, 0, 0, 0, -5, 10, 1000)
    assert out[1][1] == (1000, 999, 2, 87, 0x02, 410, 998)
    assert out[2][1] == (1001, 3)
    assert p.stats.bad_checksum == 0 and p.stats.skipped_bytes == 0


def test_split_across_chunks_byte_by_byte():
    stream = b"".join(data(i) for i in range(50))
    p = FrameParser()
    got = []
    for b in stream:
        got += p.feed(bytes([b]))
    assert [v[0] for _, v in got] == list(range(50))


def test_garbage_and_corruption_resync():
    good = [data(i) for i in range(10)]
    bad = bytearray(good[3])
    bad[6] ^= 0xFF  # corrupt payload -> checksum fails
    stream = b"\x00\x13garbage\xa5" + b"".join(good[:3]) + bytes(bad) + b"".join(good[4:])
    p = FrameParser()
    got = p.feed(stream)
    assert [v[0] for _, v in got] == [0, 1, 2, 4, 5, 6, 7, 8, 9]
    assert p.stats.bad_checksum == 1
    assert p.stats.skipped_bytes > 0


def test_sync_bytes_inside_payload():
    # counter whose bytes contain A5 5A must still parse
    c = 0x5AA55AA5
    p = FrameParser()
    got = p.feed(data(c) + data(c + 1))
    assert [v[0] for _, v in got] == [c, c + 1]


def test_unwrap_counter():
    c = np.array([2**32 - 2, 2**32 - 1, 0, 1], dtype=np.uint64)
    assert list(unwrap_counter(c)) == [2**32 - 2, 2**32 - 1, 2**32, 2**32 + 1]


def test_clock_fit_recovers_line_under_latency():
    rng = np.random.default_rng(0)
    n = 30_000
    counter = np.arange(n)
    true_a = 1e6 * 1.0002  # device crystal 200 ppm slow
    true_b = 5e9
    send = true_a * counter + true_b
    # frames arrive in chunks of 20; each chunk arrives at the time of its last
    # frame plus 1 ms fixed + exponential latency
    chunk_lat = 1e6 + rng.exponential(3e6, n // 20)
    arrival = np.empty(n)
    for k in range(n // 20):
        s = slice(20 * k, 20 * k + 20)
        arrival[s] = send[20 * k + 19] + chunk_lat[k]
    fit = fit_clock(counter, arrival)
    assert abs(fit.a - true_a) / true_a < 2e-5
    # mapped time = true send time + min latency (1 ms); error well under 1 ms beyond that
    err = fit.to_pc_ns(counter) - send
    assert abs(np.median(err) - 1e6) < 0.5e6
    assert np.all(fit.to_pc_ns(counter) <= arrival + 1)  # envelope under every point
    assert fit.jitter_ns < 1e6


def test_clock_fit_needs_two_points():
    with pytest.raises(ValueError):
        fit_clock([1], [1])
