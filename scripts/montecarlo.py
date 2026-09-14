"""
Monte Carlo uncertainty analysis (manuscript Section 5.6).
Reproduces Table VI (results) and Figure 5.
Recoverability: evaluated directly with the scaling model.
Climate comparison: linear surrogate calibrated to the openLCA base totals
(S1 = -8897.6, S2 = -11547.1 kg CO2-eq) using per-kg factors read from the
openLCA contribution analysis (Al 4.715, steel 1.514) and a representative
copper factor (3.5).
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from recoverability_sweep import STREAMS

rng = np.random.default_rng(42); N = 20000

def make_interp(kind):
    if kind == 'log':
        mux  = lambda pl: np.interp(np.log10(pl), [np.log10(7), np.log10(1000)], [4, 20])
        cryo = lambda pl: np.interp(np.log10(pl), [np.log10(7), np.log10(1000)], [6, 10])
    else:
        mux  = lambda pl: np.interp(pl, [7, 1000], [4, 20])
        cryo = lambda pl: np.interp(pl, [7, 1000], [6, 10])
    return mux, cryo

def recov(pl, r_al, r_st, r_cu, r_br, r_el, r_au, kind='log'):
    mux, cryo = make_interp(kind); cf, qf = cryo(pl) / 6.0, 100 * pl / mux(pl) / 175.0
    s = [(3107.6, 'c', r_al), (2685.7, 'c', r_st), (626.0, 'm', r_cu), (2686.8, 'q', r_el),
         (108.0, 'c', r_br), (346.9, 'c', 0), (59.3, 'c', 0), (1.235, 'c', r_au)]
    tot = rec = 0.0
    for m, t, rr in s:
        x = m * cf if t == 'c' else m * qf if t == 'q' else m * (0.5 * cf + 0.5 * qf); tot += x; rec += x * rr
    return 100 * rec / tot

# ---- climate surrogate, calibrated to openLCA ----
fAl, fSt, fCu, M = 4.715, 1.514, 3.5, 9620.406
def credits(r_al, r_st, r_cu, d_al, d_cu):
    return 3107.586 * r_al * d_al * fAl + 2685.739 * r_st * d_al * fSt + 626.035 * r_cu * d_cu * fCu
base = dict(r_al1=0.45, r_al2=0.65, r_st=0.85, r_cu=0.53, r_br=0.53, d_al=0.90, d_cu=0.85, E=0.3)
c1 = credits(base['r_al1'], base['r_st'], base['r_cu'], base['d_al'], base['d_cu'])
c2 = credits(base['r_al2'], base['r_st'], base['r_cu'], base['d_al'], base['d_cu']) + 107.965 * base['r_br'] * 0.65 * base['d_cu'] * fCu
en2 = M * base['E'] * 0.4
A = np.array([[3107.586 * (1 - base['r_al1']), 1], [3107.586 * (1 - base['r_al2']), 1]])
b = np.array([-8897.6 + c1, -11547.1 + c2 - en2])
g, B = np.linalg.solve(A, b)

def S1(r_al1, r_st, r_cu, d_al, d_cu):
    return -credits(r_al1, r_st, r_cu, d_al, d_cu) + 3107.586 * (1 - r_al1) * g + B
def S2(r_al2, r_st, r_cu, r_br, d_al, d_cu, E, Au_f=None, r_au=None):
    v = -(credits(r_al2, r_st, r_cu, d_al, d_cu) + 107.965 * r_br * 0.65 * d_cu * fCu) + M * E * 0.4 + 3107.586 * (1 - r_al2) * g + B
    if Au_f is not None: v -= (Au_f - 1000) * 1.235 * r_au
    return v

if __name__ == '__main__':
    print(f"calibration: residual coeff={g:.3f}, const={B:.1f}; S1={S1(0.45,0.85,0.53,0.9,0.85):.1f} S2={S2(0.65,0.85,0.53,0.53,0.9,0.85,0.3):.1f}")
    r_al1 = rng.uniform(0.35, 0.55, N); r_al2 = rng.uniform(0.55, 0.70, N)
    r_st = rng.uniform(0.80, 0.90, N); r_cu = rng.uniform(0.43, 0.60, N); r_br = rng.uniform(0.43, 0.60, N)
    r_el = rng.uniform(0.00, 0.26, N); r_au = rng.uniform(0.10, 0.26, N)
    d_al = rng.uniform(0.80, 1.00, N); d_cu = rng.uniform(0.70, 1.00, N)
    E = np.exp(rng.uniform(np.log(0.1), np.log(1.0), N)); Au = np.exp(rng.uniform(np.log(10700), np.log(55500), N))
    kind = np.where(rng.random(N) < 0.5, 'log', 'lin')

    s1 = np.array([S1(r_al1[i], r_st[i], r_cu[i], d_al[i], d_cu[i]) for i in range(N)])
    s2 = np.array([S2(r_al2[i], r_st[i], r_cu[i], r_br[i], d_al[i], d_cu[i], E[i]) for i in range(N)])
    s2g = np.array([S2(r_al2[i], r_st[i], r_cu[i], r_br[i], d_al[i], d_cu[i], E[i], Au[i], r_au[i]) for i in range(N)])
    adv = 100 * (s1 - s2) / np.abs(s1); advg = 100 * (s1 - s2g) / np.abs(s1)
    R7 = np.array([recov(7, r_al2[i], r_st[i], r_cu[i], r_br[i], r_el[i], r_au[i], kind[i]) for i in range(N)])
    R1k = np.array([recov(1000, r_al2[i], r_st[i], r_cu[i], r_br[i], r_el[i], r_au[i], kind[i]) for i in range(N)])
    Rq = np.array([recov(24, r_al2[i], r_st[i], r_cu[i], r_br[i], r_el[i], r_au[i], kind[i]) for i in range(N)])
    Rs = np.array([recov(250, r_al2[i], r_st[i], r_cu[i], r_br[i], r_el[i], r_au[i], kind[i]) for i in range(N)])

    ci = lambda x: (np.median(x), np.percentile(x, 2.5), np.percentile(x, 97.5))
    out = {}
    for k, x in [('decline 7->1000 (pts)', R7 - R1k), ('recoverable % @1000', R1k), ('qLDPC/surface ratio', Rq / Rs),
                 ('advantage % with gold', advg), ('advantage % base metals', adv)]:
        m, lo, hi = ci(x); out[k] = [float(m), float(lo), float(hi)]
        print(f"{k:28} median {m:8.1f}   95% CI [{lo:7.1f}, {hi:7.1f}]")
    print(f"P(disassembly>shred, base metals)={np.mean(adv>0)*100:.1f}%  with gold={np.mean(advg>0)*100:.1f}%")
    print(f"P(recoverability falls)={np.mean(R1k<R7)*100:.1f}%  P(qLDPC>surface)={np.mean(Rq>Rs)*100:.1f}%")
    for kk in ('log', 'lin'):
        m = kind == kk; print(f"interp={kk}: qLDPC/surface ratio median {np.median(Rq[m]/Rs[m]):.2f}")
    json.dump(out, open('montecarlo_results.json', 'w'), indent=1)

    BLUE, GOLD, INK = '#22577a', '#c99a2e', '#1d2b34'
    plt.rcParams.update({'font.size': 11, 'font.family': 'DejaVu Sans', 'axes.linewidth': 1.1, 'axes.edgecolor': INK})
    fig, ax = plt.subplots(figsize=(6.4, 4.0)); bins = np.linspace(-40, 220, 66)
    ax.hist(adv, bins=bins, color=BLUE, alpha=0.9, lw=0); ax.hist(advg, bins=bins, color=GOLD, alpha=0.8, lw=0)
    ax.axvline(0, color=INK, lw=1.5, ls='--')
    ymax = ax.get_ylim()[1]; ax.set_ylim(0, ymax * 1.15)
    ax.text(42, ymax * 1.04, 'Base metals only', color=BLUE, fontsize=10, fontweight='bold', ha='left')
    ax.text(125, ymax * 0.55, 'With gold recovery', color=GOLD, fontsize=10, fontweight='bold', ha='center')
    ax.set_xlabel('Climate advantage of disassembly over shredding (%)', labelpad=8); ax.set_ylabel('Number of draws', labelpad=8)
    ax.set_yticks([])
    for sp in ['top', 'right', 'left']: ax.spines[sp].set_visible(False)
    fig.savefig('figures/fig5-montecarlo.png', dpi=200, bbox_inches='tight'); plt.close(fig)
    print('figure 5 written to figures/')
