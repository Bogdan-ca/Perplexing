"""Direction: does the arm move the same way the cursor moves? And does the click land on the arm's stop?
Cursor: dx, dy per 50 ms (no absolute position). Arm: hub gyro xyz + accel xyz (high-passed) per 50 ms.
A linear map arm -> (vx, vy) is fitted on the first half of the take (calibration), tested on the second half.
Bot = same map, but cursor from another moment while the arm moves on its own."""
import numpy as np, pandas as pd
from scipy.signal import butter, sosfiltfilt
rng = np.random.default_rng(0); BIN = 50_000_000; LAGS = range(-2, 5)  # arm leads by up to 200 ms
def load(seg):
    s = pd.read_csv(f'data/{seg}/signals.csv', usecols=['t_ns','ax_mg','ay_mg','az_mg','gx_ddps','gy_ddps','gz_ddps']).dropna()
    e = pd.read_csv(f'data/{seg}/events.csv')
    t0 = s.t_ns.iloc[0]; b = ((s.t_ns - t0)//BIN).astype(int).to_numpy(); nb = b.max()
    acc = s[['ax_mg','ay_mg','az_mg']].to_numpy(float); acc = acc - sosfiltfilt(butter(2, 0.5, 'low', fs=1000, output='sos'), acc, axis=0)
    X = np.c_[s[['gx_ddps','gy_ddps','gz_ddps']].to_numpy(float)/100, acc]
    A = np.stack([np.bincount(b, X[:,k], nb+1)/np.maximum(np.bincount(b, None, nb+1),1) for k in range(6)], 1)[:nb]
    m = e[e.kind=='move']; xy = m[['x','y']].to_numpy(float); d = np.r_[[[0,0]], np.diff(xy, axis=0)]
    bm = ((m.t_ns-t0)//BIN).astype(int).clip(0,nb-1).to_numpy()
    V = np.stack([np.bincount(bm, d[:,0], nb), np.bincount(bm, d[:,1], nb)], 1)
    clicks = ((e[e.kind.isin(['click_down'])].t_ns - t0)/1e6).to_numpy()  # ms
    g = np.linalg.norm(s[['gx_ddps','gy_ddps','gz_ddps']].to_numpy(float), axis=1)/100
    return A, V, clicks, (s.t_ns.to_numpy()-t0)/1e6, g, e.kind.unique()
def lagged(A):
    return np.concatenate([np.roll(A, -l, 0) for l in LAGS], 1)
def fit(X, Y, lam=1.0):
    mu, sd = X.mean(0), X.std(0)+1e-9; Z = (X-mu)/sd
    W = np.linalg.solve(Z.T@Z + lam*len(Z)*np.eye(Z.shape[1]), Z.T@(Y-Y.mean(0)))
    return lambda X2: ((X2-mu)/sd)@W + Y.mean(0)
def corr(a, b): return np.corrcoef(a, b)[0,1] if a.std()>0 and b.std()>0 else 0
for seg in ['P01/mouse_click', 'P01/touchpad', 'P01b/mouse_click']:
    A, V, clicks, ts, g, kinds = load(seg); X = lagged(A); n = len(V); h = n//2
    f = fit(X[:h], V[:h]); P = f(X[h:]); Vt = V[h:]
    W = 40; hum, bot, cosh, cosb = [], [], [], []
    for i in range(0, len(Vt)-W, W//2):
        if (np.abs(Vt[i:i+W]).sum(1)>0).mean() < .3: continue
        hum.append(np.mean([corr(P[i:i+W,k], Vt[i:i+W,k]) for k in (0,1)]))
        mv = np.hypot(*Vt[i:i+W].T) > 5
        if mv.sum() > 3:
            c = (P[i:i+W][mv]*Vt[i:i+W][mv]).sum(1)/(np.linalg.norm(P[i:i+W][mv],axis=1)*np.linalg.norm(Vt[i:i+W][mv],axis=1)+1e-9); cosh.append(np.mean(c>0))
        for _ in range(5):
            j = (i + rng.integers(60, 400)) % (len(Vt)-W)
            bot.append(np.mean([corr(P[j:j+W,k], Vt[i:i+W,k]) for k in (0,1)]))
            if mv.sum() > 3:
                Pj = P[j:j+W][mv]; c = (Pj*Vt[i:i+W][mv]).sum(1)/(np.linalg.norm(Pj,axis=1)*np.linalg.norm(Vt[i:i+W][mv],axis=1)+1e-9); cosb.append(np.mean(c>0))
    hum, bot = np.array(hum), np.array(bot)
    print(f'{seg:18} windows {len(hum):3}  direction r: human {np.median(hum):.2f}  bot {np.median(bot):.2f}   '
          f'same direction (cos>0): human {np.median(cosh)*100:.0f}%  bot {np.median(cosb)*100:.0f}%')
    for th in (.15, .25):
        hs = np.mean([np.median(rng.choice(hum,10)) > th for _ in range(2000)]); bs = np.mean([np.median(rng.choice(bot,10)) > th for _ in range(2000)])
        print(f'   thr {th}: per window human {np.mean(hum>th)*100:3.0f}% bot {np.mean(bot>th)*100:3.0f}%  | 10 windows: human {hs*100:3.0f}% bot {bs*100:3.0f}%')
    # click moment vs arm stop: time of the gyro minimum in [-400, +200] ms around each click
    if len(clicks) == 0: print('   no click events, kinds:', kinds); continue
    def stop_off(tc):
        w = (ts >= tc-400) & (ts <= tc+200)
        if w.sum() < 300: return None
        gs = np.convolve(g[w], np.ones(30)/30, 'same'); return ts[w][np.argmin(gs[15:-15])+15] - tc
    real = np.array([x for x in (stop_off(c) for c in clicks) if x is not None])
    rand = np.array([x for x in (stop_off(c) for c in rng.uniform(ts[2000], ts[-2000], 400)) if x is not None])
    print(f'   click vs arm stop: real n={len(real)} median {np.median(real):+.0f} ms, within ±100 ms {np.mean(np.abs(real)<=100)*100:.0f}%'
          f'   | random moments within ±100 ms {np.mean(np.abs(rand)<=100)*100:.0f}%')
