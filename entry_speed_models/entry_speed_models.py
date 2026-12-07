"""
Entry-speed models for emergency escape ramps (supplementary script).

Reproduces the entry speeds of the manuscript (Table 4, including the 39 t
scenario), the variable-grade check (Table 5), the controlled analysis
(Fig. 20 / Eq. 9), the sensitivity analysis (Table 6), the comparison with
the documented runaway event (Table 7) and the arrester-bed lengths (Table 8).

Data: entry_speed_data.json (50 m segment grades and video passage times
from Guzman Burelos, 2025, UAQ master's thesis).

Units of the operational form of Rakha's model (Eq. 8):
F_D [kgf] = 270*P*K/V - (K_A*A*V^2 + K_R*W + W*G/100)
P [hp], V [km/h], A [m2], W [kg], G [%] (negative on descents).
"""
import json
import numpy as np

G_ACC = 9.81

# ---------------- base parameters (Table 3 of the manuscript) ----------------
BASE = dict(P_hp=278.0, K=0.80, A=11.05, KA=0.005, KR=0.012)
RAMPS = {  # length (m), average grade (%), V0 mean / P85 / P98 (km/h)
    '57D-a': (3490, -3, (78, 88, 105)),
    '57D-b': (1170, -5, (80, 90, 105)),
    '14D-a': (3400, -6, (62, 71, 85)),
    '14D-b': (4820, -4, (62, 71, 85)),
    '14D-c': (16500, -3, (80, 88, 94)),
}


def net_force(V, W, G, P_hp, K, A, KA, KR, wind=0.0):
    """Net force F_D (kgf) of Eq. (8); wind > 0 is a tail wind (km/h)."""
    Vr = V - wind
    return 270.0 * P_hp * K / V - (KA * A * Vr * abs(Vr) + KR * W + W * G / 100.0)


def rakha_inverse(V0, W, G, L, dV=2.0, **p):
    """Inverse incremental scheme of the manuscript (constant grade)."""
    p = {**BASE, **p}
    x, V = 0.0, float(V0)
    while True:
        F = net_force(V + dV / 2, W, G, **p)
        if F <= 1e-6:
            return V  # terminal speed reached
        dx = W * (((V + dV) / 3.6) ** 2 - (V / 3.6) ** 2) / 2 / (F * G_ACC)
        if x + dx >= L:
            return V + dV * (L - x) / dx
        x += dx
        V += dV


def rakha_space(V0, W, grade_fn, L, dx=1.0, **p):
    """Spatial integration (variable grade); returns arrays x (m), V (km/h)."""
    p = {**BASE, **p}
    v2, x = (V0 / 3.6) ** 2, 0.0
    xs, Vs = [0.0], [float(V0)]
    while x < L - 1e-9:
        h = min(dx, L - x)
        V = np.sqrt(v2) * 3.6
        a = net_force(V, W, grade_fn(x + h / 2), **p) * G_ACC / W
        v2 = max(v2 + 2 * a * h, (1 / 3.6) ** 2)
        x += h
        xs.append(x)
        Vs.append(np.sqrt(v2) * 3.6)
    return np.array(xs), np.array(Vs)


def eq6(V0, L, G, mu=0.012):
    """NOM-036 energy balance (Eq. 6); G in %, L in m."""
    return np.sqrt(max(V0 ** 2 - 254 * L * (mu + G / 100.0), 0.0))


def eq7(V0, L, G):
    """Frictionless energy balance (Eq. 7)."""
    return np.sqrt(V0 ** 2 + 254 * L * abs(G) / 100.0)


def eq9_critical_length(G, V0=80.0, Vlim=140.0, mu=0.012):
    """Eq. (9): descending length at which Eq. (6) reaches Vlim."""
    return (Vlim ** 2 - V0 ** 2) / (254 * (abs(G) / 100.0 - mu))


def eq10_bed_length(VF, R=0.25, Gr=0.05):
    """Eq. (10): effective arrester-bed length (NOM-036, Section 6.3.2)."""
    return VF ** 2 / (254 * (R + Gr))


def segment_profile(segs, smooth_m=250.0, step=5.0):
    """Grade function (%) from [length, grade%] segments, moving-average smoothed."""
    xs = np.concatenate([[0], np.cumsum([d for d, g in segs])])
    zs = np.concatenate([[0], np.cumsum([d * g / 100 for d, g in segs])])
    xx = np.arange(0, xs[-1] + 1e-6, step)
    zz = np.interp(xx, xs, zs)
    if smooth_m:
        k = int(smooth_m / step) + 1
        zz = np.convolve(np.pad(zz, (k // 2, k // 2), mode='edge'), np.ones(k) / k, 'valid')
    gr = np.gradient(zz, xx) * 100
    return (lambda s: np.interp(s, xx, gr)), xs[-1], 100 * zs[-1] / xs[-1]


def nom_segments(segs, V0, mu=0.012):
    v2 = V0 ** 2
    for d, g in segs:
        v2 = max(v2 - 254 * d * (mu + g / 100.0), 0.0)
    return np.sqrt(v2)


if __name__ == '__main__':
    data = json.load(open('entry_speed_data.json', encoding='utf-8'))

    print('Table 4 - entry speeds (km/h), constant grade')
    for r, (L, G, v0s) in RAMPS.items():
        out = {W: [round(rakha_inverse(v, W, G, L)) for v in v0s] for W in (16000, 27500, 39000)}
        print(f'  {r}: Rakha 16 t {out[16000]}, 27.5 t {out[27500]}, 39 t {out[39000]}; '
              f'Eq.6 {[round(eq6(v, L, G)) for v in v0s]}; Eq.7 {[round(eq7(v, L, G)) for v in v0s]}')

    print('Table 5 - variable grade (V0 = P85): constant / variable (km/h)')
    for r, (L, G, v0s) in RAMPS.items():
        gf, Lp, Gm = segment_profile(data['segments'][r])
        row = []
        for W in (16000, 27500, 39000):
            vc = rakha_space(v0s[1], W, lambda s: Gm, Lp)[1][-1]
            vv = rakha_space(v0s[1], W, gf, Lp)[1]
            row.append(f'{W/1000:g} t {vc:.0f}/{vv[-1]:.0f} (max {vv.max():.0f})')
        print(f'  {r} (mean grade {Gm:.2f}%): ' + '; '.join(row))

    print('Eq. 9 - critical lengths of Eq. 6 (V0 = 80 km/h):',
          {g: round(eq9_critical_length(g)) for g in (-3, -4, -5, -6, -7, -8)})

    print('Table 6 - sensitivity at 14D-b (27.5 t, V0 = 71 km/h)')
    run = lambda **kw: rakha_space(kw.pop('V0', 71), kw.pop('W', 27500), (lambda s, g=kw.pop('G', -4): g), 4820, dx=2, **kw)[1][-1]
    for lab, kw in [('base', {}), ('KA 0.0034', dict(KA=0.0034)), ('KA 0.00625', dict(KA=0.00625)),
                    ('no tractive force', dict(K=1e-9)), ('16 t', dict(W=16000)), ('39 t', dict(W=39000)),
                    ('KR 0.020', dict(KR=0.020)), ('KR 0.009', dict(KR=0.009))]:
        print(f'  {lab}: {run(**kw):.1f}')

    print('Table 7 - documented runaway event, Mexico-Puebla 150D km 39+220 (observed approx. 158 km/h)')
    segs = data['segments']['150D']
    Ch = 1 - 8.5e-5 * 2585
    veh = dict(P_hp=328.1 / 0.7457, K=0.8, A=11.44, KR=0.012)
    def ev(V0, W, KA, power=True):
        gf, Lp, _ = segment_profile(segs, smooth_m=0)
        p = dict(veh, KA=KA, K=(0.8 if power else 1e-9))
        return rakha_space(V0, W, gf, Lp, **p)[1][-1]
    c1g = 0.047285 / 9.8066
    for lab, KAs, pw in [('base KA = 0.005, full power', [0.005], True), ('base KA = 0.005, no tractive force', [0.005], False),
                         ('Cd 0.70-0.80 * Ch, full power', [c1g * 0.70 * Ch, c1g * 0.80 * Ch], True),
                         ('Cd 0.70-0.80 * Ch, no tractive force', [c1g * 0.70 * Ch, c1g * 0.80 * Ch], False)]:
        vals = [ev(V0, W, KA, pw) for KA in KAs for V0 in (56, 80) for W in (30000, 39900, 46500)]
        print(f'  Rakha, {lab}: {min(vals):.0f}-{max(vals):.0f}')
    print('  Eq. 6:', [round(nom_segments(segs, V0, mu)) for V0 in (56, 80) for mu in (0.010, 0.012)])
    x, t = np.array(data['video']['x_m']), np.array(data['video']['t_s'])
    print(f'  observed mean speed, last 350 m: {350 / (t[-1] - t[-8]) * 3.6:.1f} km/h')

    print('Table 8 - effective bed length (pea gravel R = 0.25, Gr = +5%):',
          {v: round(eq10_bed_length(v)) for v in (140, 164, 176, 290)})
