import numpy as np
def stats(areas, lcz=(54.24, 37.30, 2.77, 5.69)):
    tot = sum(areas.values()); p = {k: v / tot for k, v in areas.items()}
    a = np.array(list(p.values())); H = -(a * np.log(a)).sum(); S = len(a)
    D = 1 - (a ** 2).sum()
    g = {"built": p[7], "veg": p[5] + p[11] + p[2] + p[4], "bare": p[8], "water": p[1]}
    b = np.array([g["built"], g["veg"], g["bare"], g["water"]]) * 100
    L = np.array(lcz); O = np.minimum(L, b).sum() / 100
    P_, Q = L / L.sum(), b / b.sum(); M = (P_ + Q) / 2
    kl = lambda x, y: (x * np.log2(x / y)).sum(); JSD = 0.5 * kl(P_, M) + 0.5 * kl(Q, M)
    srt = sorted(a, reverse=True); n80 = int(np.searchsorted(np.cumsum(srt), 0.8) + 1)
    return dict(tot=tot, H=H, J=H / np.log(S), D=D, N1=np.exp(H), N2=1 / (a ** 2).sum(), BP=max(a), n80=n80,
                groups=b, O=O, JSD=JSD, delta=L - b, shares={k: 100 * v for k, v in p.items()})
y17 = {7: 171.567, 5: 164.219, 11: 35.092, 2: 8.740, 4: 3.128, 8: 0.214, 1: 28.398}
px18 = {1: 237816, 2: 33555, 4: 10379, 5: 1657863, 7: 1779495, 8: 1595, 11: 392881}
y18 = {k: v * 100 / 1e6 for k, v in px18.items()}
for n, y in [("2017", y17), ("2018", y18)]:
    s = stats(y); print(n, {k: (round(v, 4) if np.isscalar(v) else (np.round(v, 2) if not isinstance(v, dict) else {a: round(b, 2) for a, b in v.items()})) for k, v in s.items()})
    print("   areas", {k: round(v, 3) for k, v in y.items()})
