"""
Recoverability vs. QEC-overhead scaling model.
Reproduces Table III and Figures 2-4 of the manuscript.
Base case: copper recovery 0.53 (Table I). Endpoints anchored to the two
configurations of Cordier et al. (2025); intermediate points interpolated
log-linearly in overhead.
"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

mux  = lambda pl: np.interp(np.log10(pl), [np.log10(7), np.log10(1000)], [4, 20])
cryo = lambda pl: np.interp(np.log10(pl), [np.log10(7), np.log10(1000)], [6, 10])
qec  = lambda pl: 100 * pl / mux(pl)

# (name, baseline mass kg, driver, disassembly recovery rate); None = electronics (varied)
STREAMS = [('Electronics', 2686.8, 'q', None), ('Aluminium', 3107.6, 'c', 0.65),
           ('Steel', 2685.7, 'c', 0.85), ('Copper', 626.0, 'm', 0.53),
           ('Brass', 108.0, 'c', 0.53), ('Nitrogen/other', 346.9, 'c', 0.0),
           ('Plastics', 59.3, 'c', 0.0), ('Gold', 1.235, 'c', 0.18)]

def model(pl, e=0.0):
    """Return (recoverable %, total mass kg, electronics share %) at overhead pl."""
    cf, qf = cryo(pl) / 6.0, qec(pl) / 175.0
    tot = rec = el = 0.0
    for _, m, t, rr in STREAMS:
        r = e if rr is None else rr
        s = m * cf if t == 'c' else m * qf if t == 'q' else m * (0.5 * cf + 0.5 * qf)
        tot += s; rec += s * r
        if t == 'q': el = s
    return 100 * rec / tot, tot, 100 * el / tot

if __name__ == '__main__':
    pls = [7, 15, 30, 50, 100, 200, 300, 500, 700, 1000]
    print(f"{'overhead':>8}{'recov %':>9}{'kg/LQ':>9}{'unrec kg/LQ':>13}{'elec %':>8}")
    rows = []
    for pl in pls:
        f, t, e = model(pl); u = t / 100 * (1 - f / 100)
        rows.append((pl, round(f, 1), round(t / 100, 1), round(u, 1), round(e, 1)))
        print(f"{pl:>8}{f:>9.1f}{t/100:>9.1f}{u:>13.1f}{e:>8.1f}")
    json.dump(rows, open('sweep.json', 'w'))
    f7, t7, _ = model(7); f1k, t1k, _ = model(1000)
    print(f"\nunrecoverable/LQ ratio 1000:7 = {(t1k/100*(1-f1k/100))/(t7/100*(1-f7/100)):.1f}x")
    print(f"code choice (12 LQ): qLDPC {model(24)[0]:.1f}%  surface {model(250)[0]:.1f}%")
    print(f"electronics 26% band: {model(7,0.26)[0]:.1f}% -> {model(1000,0.26)[0]:.1f}%")

    # ---- figures ----
    BLUE, TEAL, GOLD, RUST, GREY, INK = '#22577a', '#2a9d8f', '#e6a52c', '#e05a3f', '#9aa5b1', '#1d2b34'
    plt.rcParams.update({'font.size': 11, 'font.family': 'DejaVu Sans', 'axes.linewidth': 1.1, 'axes.edgecolor': INK})
    grid = np.logspace(np.log10(7), np.log10(1000), 50)

    fb = [model(p)[0] for p in grid]; fh = [model(p, 0.26)[0] for p in grid]
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    ax.fill_between(grid, fb, fh, color=TEAL, alpha=0.16, lw=0)
    ax.plot(grid, fb, '-', color=BLUE, lw=3, zorder=3)
    mk = [7, 30, 100, 300, 1000]; ax.plot(mk, [model(p)[0] for p in mk], 'o', ms=8, mfc='white', mec=BLUE, mew=2, zorder=4)
    ax.set_xscale('log'); ax.set_xlim(7, 1000); ax.set_ylim(0, 60)
    ax.set_xticks([7, 10, 100, 1000]); ax.set_xticklabels(['7', '10', '100', '1000']); ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.set_xlabel('Physical qubits per logical qubit', labelpad=8); ax.set_ylabel('Recoverable fraction (%)', labelpad=8)
    for sp in ['top', 'right']: ax.spines[sp].set_visible(False)
    ax.grid(True, axis='y', alpha=0.18, lw=0.7)
    ax.text(7.4, 50.5, '49%', fontsize=14, color=BLUE, fontweight='bold', va='bottom')
    ax.text(1000, 14.3, '13%', fontsize=14, color=BLUE, fontweight='bold', ha='right', va='bottom')
    ax.text(300, 45, 'shaded: electronics recovery 0\u201326%', fontsize=8.5, color=TEAL, ha='center', style='italic')
    fig.savefig('figures/fig3-recoverability.png', dpi=200, bbox_inches='tight'); plt.close(fig)

    names = [n for n, *_ in STREAMS]; comp = {n: [] for n in names}
    for p in grid:
        cf, qf = cryo(p) / 6.0, qec(p) / 175.0
        v = {n: (m * cf if t == 'c' else m * qf if t == 'q' else m * (0.5 * cf + 0.5 * qf)) for n, m, t, _ in STREAMS}
        tot = sum(v.values())
        for n in v: comp[n].append(100 * v[n] / tot)
    order = [('Electronics', RUST), ('Aluminium', BLUE), ('Steel', TEAL), ('Copper', GOLD)]
    other = [sum(x) for x in zip(comp['Brass'], comp['Nitrogen/other'], comp['Plastics'], comp['Gold'])]
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    ax.stackplot(grid, [comp[n] for n, _ in order] + [other], colors=[c for _, c in order] + [GREY],
                 labels=[n for n, _ in order] + ['Other'], alpha=0.95, lw=0)
    ax.set_xscale('log'); ax.set_xlim(7, 1000); ax.set_ylim(0, 100)
    ax.set_xticks([7, 10, 100, 1000]); ax.set_xticklabels(['7', '10', '100', '1000']); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel('Physical qubits per logical qubit', labelpad=8); ax.set_ylabel('Share of system mass (%)', labelpad=8)
    ax.legend(loc='center left', bbox_to_anchor=(1.02, 0.5), frameon=False, fontsize=10, handlelength=1.2)
    fig.savefig('figures/fig2-composition.png', dpi=200, bbox_inches='tight'); plt.close(fig)

    q, s = model(24)[0], model(250)[0]
    fig, ax = plt.subplots(figsize=(5.0, 4.5))
    b = ax.bar([0, 1], [q, s], color=[TEAL, GOLD], width=0.52, zorder=3)
    ax.set_xticks([0, 1]); ax.set_xticklabels(['qLDPC', 'Surface code'], fontsize=11.5)
    ax.set_ylabel('Recoverable fraction (%)', labelpad=8); ax.set_ylim(0, 50); ax.set_yticks([0, 10, 20, 30, 40, 50])
    for sp in ['top', 'right']: ax.spines[sp].set_visible(False)
    ax.grid(True, axis='y', alpha=0.18, lw=0.7)
    for bar, v in zip(b, [q, s]): ax.text(bar.get_x() + bar.get_width() / 2, v + 1.3, f'{v:.0f}%', ha='center', fontsize=14, fontweight='bold', color=INK)
    ax.text(0, -5.6, '288 physical', ha='center', fontsize=8.5, color=GREY); ax.text(1, -5.6, '~3000 physical', ha='center', fontsize=8.5, color=GREY)
    fig.savefig('figures/fig4-code-choice.png', dpi=200, bbox_inches='tight'); plt.close(fig)
    print('figures 2, 3, 4 written to figures/')
