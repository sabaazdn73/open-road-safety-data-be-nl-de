"""Figures of README.md from results/*.csv. Unit: change of injury crashes in percent when the volume is 10% higher, 100 x (1.1 ^ exponent - 1).
Usage: python figures.py          writes exponents.png and lags.png"""
import os, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)) + '/'; R = H + 'results/'; pc = lambda b: 100 * (1.1 ** b - 1); sg = lambda v: '0' if round(v) == 0 else f'{v:+.0f}'.replace('-', '\u2212'); GREY, RED, BLUE, GREEN = '#5B6470', '#B5321F', '#1F5FA8', '#2F7A3B'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False, 'savefig.dpi': 200, 'savefig.bbox': 'tight'})
def exponents():
    c = pd.read_csv(R + 'classes.csv'); c = c[c.outcome.eq('crashes_injury')].set_index(['country', 'cls']); b = pd.read_csv(R + 'belgium_regional_between.csv'); b = b[b.outcome.eq('crashes_injury')].set_index('cls'); rows = []
    for k, n in ((('BE', 'motorway'), 'Belgium, motorways'), (('NL', 'motorway'), 'Netherlands, motorways'), (('DE', 'motorway'), 'Germany, motorways'), (('DE', 'outside, separate carriageways'), 'Germany, federal roads,\nseparate carriageways'), (('DE', 'outside, one carriageway'), 'Germany, federal roads,\none carriageway')): q = c.loc[k]; rows.append((n, int(q['crashes']), (q['between'], q['se_between']), (q['same_corrected'], q['se_corrected'])))
    for k, n in (('outside, separate carriageways', 'Flanders, regional roads,\nseparate carriageways'), ('outside, one carriageway', 'Flanders, regional roads,\none carriageway'), ('inside built-up area', 'Flanders, regional roads,\nbuilt-up area')): q = b.loc[k]; rows.append((n, int(q['crashes']), (q['between'], q['se_between']), None))
    fig, ax = plt.subplots(figsize=(9.6, 5.4)); lo, hi = -10, 50; ax.axvspan(pc(1.117), pc(1.495), color='#ECECEA', lw=0, zorder=0); ax.axvline(0, color=GREY, lw=1, zorder=1)
    for i, (n, cr, bt, sm) in enumerate(rows):
        y = len(rows) - 1 - i
        for v, dy, col, m, face in ((bt, .16, GREY, 's', 'white'), (sm, -.16, RED, 'o', RED)):
            if v is None: ax.text(hi + 2, y + dy, 'one volume per section only', color=GREY, va='center', fontsize=8); continue
            p, l, u = pc(v[0]), pc(v[0] - 1.96 * v[1]), pc(v[0] + 1.96 * v[1]); ax.plot([l, u], [y + dy] * 2, color=col, lw=1.8, zorder=2); ax.plot(p, y + dy, m, color=col, mfc=face, mew=1.6, ms=6.5, zorder=3)
            ax.text(hi + 2, y + dy, f'{sg(p)}%  ({sg(l)} to {sg(u)})', color=col, va='center')
        ax.text(lo - 1.2, y, f'{n}', ha='right', va='center'); ax.text(hi + 22, y, f'{cr:,}', ha='right', va='center', color=GREY)
        if i: ax.plot([lo - 22, hi + 22], [y + .5] * 2, color='#EDEDED', lw=.8, clip_on=False, zorder=0)
    t = len(rows) - .3; ax.text(hi + 2, t, 'change (95% interval)', color=GREY, va='bottom'); ax.text(hi + 22, t, 'crashes', color=GREY, ha='right', va='bottom'); ax.text((pc(1.117) + pc(1.495)) / 2, t, 'freeways,\n17 estimates [1]', color=GREY, ha='center', va='bottom', fontsize=8)
    ax.set_xlim(lo, hi); ax.set_ylim(-.55, len(rows) - .4); ax.set_yticks([]); ax.set_xticks([-10, 0, 10, 20, 30, 40, 50]); ax.set_xticklabels(['\u221210%', '0', '10%', '20%', '30%', '40%', '50%']); ax.tick_params(axis='x', color='#BBBBBB'); ax.spines['bottom'].set_color('#BBBBBB'); ax.set_xlabel('Injury crashes when the volume is 10% higher')
    ax.plot([], [], 's', color=GREY, mfc='white', mew=1.6, ms=6.5, label='comparison between roads'); ax.plot([], [], 'o', color=RED, ms=6.5, label='change on the same road over the years'); ax.legend(loc='lower left', bbox_to_anchor=(-.36, 1.1), ncol=2, frameon=False); fig.savefig(H + 'exponents.png'); plt.close(fig)
def lags():
    d = pd.read_csv(R + 'lags.csv'); fig, ax = plt.subplots(figsize=(8.6, 3.9)); ax.spines['left'].set_visible(True); ax.spines['left'].set_color('#BBBBBB'); ax.spines['bottom'].set_color('#BBBBBB'); ax.axhline(0, color=GREY, lw=1)
    for i, (c, k, n, m, col, off) in enumerate((('DE', 'motorway', 'Germany, motorways', 'o', BLUE, -.14), ('DE', 'outside, one carriageway', 'Germany, federal roads, one carriageway', '^', GREEN, 0), ('BE', 'motorway', 'Belgium, motorways', 'D', RED, .14))):
        q = d[(d.country == c) & (d.cls == k)]; ax.plot(q.lag + off, pc(q.b), color=col, lw=1, alpha=.5)
        for j, b, s, p in zip(q.lag, q.b, q.se, q.pairs): ax.plot([j + off] * 2, [pc(b - 1.96 * s), pc(b + 1.96 * s)], color=col, lw=1.5); ax.plot(j + off, pc(b), m, color=col, mfc='white' if p < 600 else col, mew=1.5, ms=6); ax.text(j, -31 - 4.6 * i, f'{p:,}', ha='center', va='center', color=col, fontsize=8, clip_on=False)
        ax.plot([], [], m, color=col, ms=6, label=n); ax.text(.42, -31 - 4.6 * i, n.replace(', federal roads', ''), ha='right', va='center', color=col, fontsize=8, clip_on=False)
    ax.text(.42, -26.6, 'pairs of years', ha='right', va='center', color=GREY, fontsize=8, clip_on=False); ax.set_xlim(.5, 8.5); ax.set_ylim(-18, 33); ax.set_xticks(range(1, 9)); ax.set_yticks([-10, 0, 10, 20, 30]); ax.set_yticklabels(['\u221210%', '0', '10%', '20%', '30%']); ax.tick_params(color='#BBBBBB'); ax.set_xlabel('Years between the two observations', labelpad=2); ax.set_ylabel('Injury crashes when the\nvolume is 10% higher'); ax.legend(loc='upper left', frameon=False, ncol=3, bbox_to_anchor=(-.02, 1.16), columnspacing=1.2, handletextpad=.3); fig.savefig(H + 'lags.png'); plt.close(fig)
if __name__ == '__main__': exponents(); lags()
