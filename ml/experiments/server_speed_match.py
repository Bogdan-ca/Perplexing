"""What the server could check: cursor speed (site, no positions) vs arm motion (band, 50 ms gyro trace, u8).
Window = 2 s of cursor activity. Human = real alignment. Hardware bot = cursor from another moment while the
arm moves on its own (shift 3-20 s). Score = best corr over lag 0..150 ms (arm leads)."""
import numpy as np, pandas as pd, sys
rng = np.random.default_rng(0)
BIN = 50_000_000
def load(seg):
    s = pd.read_csv(f'data/{seg}/signals.csv', usecols=['t_ns','gx_ddps','gy_ddps','gz_ddps']).dropna()
    e = pd.read_csv(f'data/{seg}/events.csv'); m = e[e.kind=='move']
    t0 = s.t_ns.iloc[0]; nb = int((s.t_ns.iloc[-1]-t0)//BIN)
    g = np.hypot(np.hypot(s.gx_ddps, s.gy_ddps), s.gz_ddps).to_numpy()/100  # dps
    gb = np.bincount(((s.t_ns-t0)//BIN).astype(int), g, nb+1)/np.maximum(np.bincount(((s.t_ns-t0)//BIN).astype(int), None, nb+1),1)
    gq = np.round(np.clip(np.log1p(gb)/np.log1p(500)*255,0,255))           # u8 log, what a page would carry
    d = np.r_[0, np.hypot(*np.diff(m[['x','y']].to_numpy(float),axis=0).T)]
    cb = np.bincount(((m.t_ns-t0)//BIN).astype(int).clip(0,nb), d, nb+1)
    return gq[:nb], cb[:nb]
def score(g, c):
    best = -1
    for lag in range(0, 4):
        a, b = g[:len(g)-lag] if lag else g, c[lag:]
        if a.std()>0 and b.std()>0: best = max(best, np.corrcoef(a,b)[0,1])
    return best
W = 40  # 2 s
for seg in ['P01b/mouse_click', 'P01/mouse_click', 'P01/touchpad']:
    try: g, c = load(seg)
    except FileNotFoundError: continue
    starts = [i for i in range(0, len(c)-W, W//2) if (c[i:i+W]>0).mean() > .3]
    hum = [score(g[i:i+W], c[i:i+W]) for i in starts]
    bot = []
    for i in starts:
        for _ in range(5):
            j = (i + rng.integers(60, 400)) % (len(c)-W)
            bot.append(score(g[j:j+W], c[i:i+W]))
    hum, bot = np.array(hum), np.array(bot)
    print(f'{seg:18} windows {len(hum):3}  human median r {np.median(hum):.2f}  bot median r {np.median(bot):.2f}')
    for th in (.2, .3):
        print(f'   thr {th}: human pass {np.mean(hum>th)*100:3.0f}%  bot pass {np.mean(bot>th)*100:3.0f}%', end='')
        # session = 10 windows, pass if median > th
        hs = [np.median(rng.choice(hum,10)) > th for _ in range(2000)]; bs = [np.median(rng.choice(bot,10)) > th for _ in range(2000)]
        print(f'   | 10-window session: human {np.mean(hs)*100:3.0f}%  bot {np.mean(bs)*100:3.0f}%')
