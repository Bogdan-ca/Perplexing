"""Windows app shell: settings, status folding, and the relay thread with a fake page_relay (no BLE, no Tk)."""
import queue
import time
from types import SimpleNamespace

from perplex_app import win_app as W


def drain(q, until, timeout=10.0):
    got, end = [], time.time() + timeout
    while time.time() < end:
        try:
            m = q.get(timeout=0.05)
        except queue.Empty:
            continue
        got.append(m)
        if until(m):
            break
    return got


def test_settings_roundtrip_and_defaults(tmp_path):
    p = tmp_path / "Perplex" / "settings.json"
    assert W.load_settings(p) == W.DEFAULTS
    W.save_settings({"verifier": "https://v.example", "band": "Perplex-1", "junk": 1}, p)
    assert W.load_settings(p) == {"verifier": "https://v.example", "band": "Perplex-1"}
    for bad in ("{broken", "[]", '{"verifier": null, "band": 3}'):
        p.write_text(bad)
        assert W.load_settings(p) == W.DEFAULTS


def test_fold_pages_counts_and_errors():
    st = W.new_state()
    for m in [{"type": "ble", "state": "connected", "name": "Perplex", "device": "0xab"},
              {"type": "link_code", "code": 123456},
              {"type": "page", "seq": 1, "n_ev": 4, "n_bound": 3, "n_inj": 0},  # what run() sends
              {"type": "page_ack", "ok": True, "seq": 1, "error": None},
              {"type": "page", "seq": 2, "n_ev": 0, "n_bound": 0, "n_inj": 0},
              {"type": "page_ack", "ok": False, "seq": None, "error": "bad sig"},
              {"type": "counts", "move": 9, "btn_down": 1}]:
        W.fold(st, m)
    assert st["ble"] == "connected" and st["device"] == "0xab" and st["code"] == "123456"
    assert (st["sent"], st["ok"], st["refused"]) == (2, 1, 1) and "bad sig" in st["error"]
    assert st["last"]["seq"] == 2
    assert st["counts"] == {"move": 9, "btn_down": 1}
    for i in range(250):
        W.fold(st, {"type": "log", "text": str(i)})
    assert len(st["log"]) == 200 and st["log"][-1] == "249" and st["log_n"] == 250


class FakeBand:
    def __init__(self, name=None):
        self.name, self.key, self.device, self.tries = name, b"\x04" + b"\x01" * 64, "0x" + "cd" * 32, 0

    def wait_key(self, timeout=30.0):
        self.tries += 1
        if self.tries < 2:
            raise RuntimeError("no Perplex band found over Bluetooth")


def fake_relay(**over):
    async def run(args, band, on_status=None):
        on_status({"type": "link_code", "code": "777"})
        on_status({"type": "page", "seq": 1, "n_ev": 2, "n_bound": 2, "n_inj": 0})
        on_status({"type": "page_ack", "ok": True, "seq": 1, "error": None})
    return SimpleNamespace(BandBLE=FakeBand, run=run, http=lambda *a: {"ok": True}, **over)


def test_relay_keeps_searching_then_forwards_status():
    q = queue.Queue()
    r = W.Relay(q, fake_relay())
    r.start({"verifier": "http://localhost:8787/", "band": ""})
    got = drain(q, lambda m: m["type"] == "stopped")
    types = [m["type"] for m in got]
    assert types == ["ble", "ble", "ble", "running", "link_code", "page", "page_ack", "stopped"]
    assert got[2]["state"] == "connected" and got[2]["device"].startswith("0xcd")
    st = W.new_state()
    for m in got:
        W.fold(st, m)
    assert st["code"] == "777" and st["ok"] == 1 and not st["running"]


def test_relay_reports_login_refusal_and_old_run_signature():
    async def run(args, band):  # page_relay before on_status existed
        raise SystemExit("challenge refused: {} (run 'register' first?)")
    q = queue.Queue()
    W.Relay(q, SimpleNamespace(BandBLE=FakeBand, run=run, http=None)).start(W.DEFAULTS)
    got = drain(q, lambda m: m["type"] == "stopped")
    err = [m for m in got if m["type"] == "error"]
    assert err and "register" in err[0]["text"]


def test_queue_writer_splits_lines():
    q = queue.Queue()
    w = W.QueueWriter(q)
    w.write("bluetooth: Perplex connected\npage 1"); w.write("2\n\n")
    assert [q.get_nowait()["text"], q.get_nowait()["text"]] == ["bluetooth: Perplex connected", "page 12"]


def test_relay_uses_the_real_run_and_shows_a_login_refusal(monkeypatch):
    """The real page_relay.run, with login refused the way the verifier refuses an unregistered band."""
    from perplex_app import page_relay as P
    monkeypatch.setattr(P, "http", lambda *a, **k: {"error": "unknown device", "status": 404})
    monkeypatch.setattr(P.Inputs, "start", lambda self: [])  # no real OS hooks in a test
    R = SimpleNamespace(BandBLE=FakeBand, run=P.run, http=P.http)
    q = queue.Queue()
    W.Relay(q, R).start(W.DEFAULTS)
    got = drain(q, lambda m: m["type"] == "stopped")
    err = [m for m in got if m["type"] == "error"]
    assert err and "challenge refused" in err[0]["text"] and "press Register" in err[0]["text"]


def test_queue_writer_survives_threads():
    import threading
    q = queue.Queue()
    w = W.QueueWriter(q)
    def spam(k):
        for i in range(2000):
            w.write(f"t{k} line {i}\n")
    ts = [threading.Thread(target=spam, args=(k,)) for k in range(4)]
    [t.start() for t in ts]; [t.join() for t in ts]
    lines = [q.get_nowait()["text"] for _ in range(q.qsize())]
    assert len(lines) == 8000 and all(l.startswith("t") and " line " in l for l in lines)


def test_fold_reconnecting_then_recovered():
    st = W.new_state()
    W.fold(st, {"type": "link_code", "code": "1"})
    assert st["server"] == "logged in"
    W.fold(st, {"type": "reconnecting", "error": "ConnectionClosedError: no close frame", "in_s": 4}, now=100.0)
    assert st["server"] == "reconnecting" and st["retry_at"] == 104.0 and "ConnectionClosed" in st["error"]
    W.fold(st, {"type": "page_ack", "ok": True, "seq": 9, "error": None})
    assert st["server"] == "connected" and st["error"] == "" and st["ok"] == 1
    W.fold(st, {"type": "stopped"})
    assert st["server"] == "idle"


def test_admin_secret_is_asked_for_a_hosted_verifier(monkeypatch):
    monkeypatch.delenv("ADMIN_SECRET", raising=False)
    assert W.admin_secret("http://localhost:8787") == W.DEV_ADMIN_SECRET
    assert W.admin_secret("https://v.example") is None
    assert W.admin_secret("https://v.example", lambda: "typed") == "typed"
    monkeypatch.setenv("ADMIN_SECRET", "from-env")
    assert W.admin_secret("https://v.example", lambda: "typed") == "from-env"
    assert W.DEFAULTS["verifier"].startswith("https://")
