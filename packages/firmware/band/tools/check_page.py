"""page_core.h == packages/schema (vectors.json + the Python encoder), byte for byte. Run from packages/firmware/band."""
import json, os, random, subprocess, sys
sys.path.insert(0, "../../relay")
import perplex_wire as W
B = sys.argv[1]
v = json.load(open("../../schema/vectors.json"))
KI = {k: i for i, k in enumerate(W.KINDS)}; SI = {k: i for i, k in enumerate(W.SRCS)}
BI = {k: i for i, k in enumerate(W.BUTTONS)}; CI = {k: i for i, k in enumerate(W.KEY_CLASSES)}
lines, want = [], []
d = v["device"]; lines.append(f"K {d['x'][2:]}{d['y'][2:]}"); want.append(d["id"][2:])
rnd = random.Random(1)
for n in (0, 1, 55, 135, 136, 137, 272, 300):
    b = bytes(rnd.getrandbits(8) for _ in range(n)); lines.append(f"K {b.hex() or '00'[:0]}"); want.append(W.keccak256(b).hex())
for _ in range(200):
    r, s = rnd.randrange(1, W.P256_N), rnd.randrange(1, W.P256_N)
    lines.append(f"S {r.to_bytes(32,'big').hex()}{s.to_bytes(32,'big').hex()}")
    s2 = W.P256_N - s if s > W.P256_N // 2 else s; want.append(r.to_bytes(32, "big").hex() + s2.to_bytes(32, "big").hex())
for p in v["pages"]:
    f = p["fields"]
    for e in p["events"]:
        lines.append(f"E {e['id']} {e['t']} {KI[e['kind']]} {SI[e.get('src','unknown')]} {BI[e.get('btn','none')]} {CI[e.get('key_class','none')]} "
                     f"{e.get('dx',0)} {e.get('dy',0)} {int(bool(e.get('injected')))} {int(bool(e.get('bound')))} {e.get('conf',0)}")
    lines.append(f"P {f['device_id']} {f['seq']} {f['t0']} {f['t1']} {f['utc_off']} {f['nonce']} {f['prev']} {f['owner']} {f['live']} {f['model']}")
    want.append(p["core"][2:] + " " + p["events_hex"][2:])
inp = "\n".join(l if l != "K " else "K" for l in lines) + "\n"
out = subprocess.run([B], input=inp, capture_output=True, text=True).stdout.split("\n")
bad = [(l, o, w) for l, o, w in zip(lines, out, want) if o.strip() != w]
print(f"{len(want) - len(bad)}/{len(want)} identical (keccak, low-s, {len(v['pages'])} vector pages)")
for l, o, w in bad[:3]: print("DIFF", l[:60], "\n  got ", o[:120], "\n  want", w[:120])
sys.exit(1 if bad else 0)
