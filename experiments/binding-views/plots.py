import json
import gzip
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

data = {}
with gzip.open('runs.jsonl.gz', 'rt') as src:
    for line in src:
        row = json.loads(line)
        key = row['port'], row['n'], row['mode'], row['trial']
        assert key not in data and len(row['ns']) == 513
        data[key] = row['ns']

sizes = sorted({k[1] for k in data})
assert len(data) == 264 and len(sizes) == 11


def stats(port, n, mode):
    a = np.array([data[port, n, mode, i] for i in range(6)]) / 1e6
    medians = np.median(a[:, 1:], axis=1)
    return np.median(a[:, 0]), np.median(medians), medians, a


green, orange, ink = '#007864', '#b94c1b', '#183444'
plt.rcParams.update({'font.size': 11, 'text.color': ink, 'axes.labelcolor': ink,
                     'xtick.color': ink, 'ytick.color': ink, 'axes.edgecolor': '#bbcaca',
                     'axes.spines.top': False, 'axes.spines.right': False})


def chart(title, subtitle):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    fig.subplots_adjust(left=.12, right=.96, bottom=.16, top=.78)
    fig.text(.045, .91, title, weight='bold', fontsize=16)
    fig.text(.045, .84, subtitle, fontsize=10)
    ax.grid(axis='y', color='#dbe6e5')
    ax.set_axisbelow(True)
    return fig, ax


with open('results.md', 'w') as table:
    print('# All sizes\n\nTimes in µs. First lead is the first integer edit with a strictly lower modeled total. Sustained lead uses the median observed cumulative curves through edit 512. A dash means no lead within the trace.\n', file=table)
    for port in ('OCaml', 'Rust'):
        print(f'## {port}\n\n| Slots | Fresh start | DCG start | Fresh edit | Repair | Median ratio | Edits sum ratio | Cumulative 512 | First lead | Sustained lead |\n|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|', file=table)
        ratios, ranges = [], []
        x = np.arange(513)
        for n in sizes:
            b, a, fm, f = stats(port, n, 'fresh')
            d, c, im, i = stats(port, n, 'inc')
            ratios.append(a/c)
            ranges.append([min(fm/im), max(fm/im)])
            fresh, inc = [np.median(z.cumsum(axis=1), axis=0) for z in (f, i)]
            lead = next((j for j in x if d+c*j < b+a*j), '–')
            last = max(np.flatnonzero(inc >= fresh), default=-1)
            sustained = last+1 if last < 512 else '–'
            total = f[:, 1:].sum()/i[:, 1:].sum()
            print(f'| {n:,} | {1000*b:.3f} | {1000*d:.3f} | {1000*a:.3f} | {1000*c:.3f} | {a/c:.3f} | {total:.3f} | {fresh[-1]/inc[-1]:.3f} | {lead} | {sustained} |', file=table)
        if port == 'OCaml': print(file=table)

        fig, ax = chart(f'{port}   /   When does the graph pay for itself?',
                        f'{n:,} definitions   ·   Lines use median costs. Dots show measured cumulative medians.')
        for label, color, start, slope, measured in [
                ('Fresh', orange, b, a, fresh), ('Adapton', green, d, c, inc)]:
            ax.plot(x, start+slope*x, color=color, lw=2.5, label=f'{label}   {start:.2f} ms + {1000*slope:.2f} µs/edit')
            ax.scatter(x[:17], measured[:17], s=24, facecolors='white', edgecolors=color, zorder=4)
        assert isinstance(lead, np.integer)
        ax.axvline(lead, ymax=.73, color=ink, ls=':', lw=1.3)
        ax.text(lead+.35, .07, f'Edit {lead}', transform=ax.get_xaxis_transform(), weight='bold')
        ax.set(xlim=(0, 16), ylim=(0, max(fresh[16], inc[16], b+16*a)*1.1), xticks=range(0, 17, 2), xlabel='Edits', ylabel='Cumulative time (ms)')
        ax.legend(loc='upper left', frameon=False, fontsize=10)
        fig.savefig(f'{port.lower()}-crossover.png', dpi=180)
        plt.close(fig)

        fig, ax = chart(f'{port}   /   How does repair scale?',
                        'Fresh time ÷ repair time   ·   Shading spans six paired runs. Both axes use log scales.')
        ax.set_xscale('log', base=2)
        ax.set_yscale('log', base=2)
        ax.fill_between(sizes, *np.array(ranges).T, color=green, alpha=.22)
        ax.axhline(1, color=ink, lw=1.3, ls='--')
        ax.plot(sizes, ratios, color=green, marker='o', lw=2.5, ms=6)
        ax.set(xlim=(26, 165000), ylim=(.0625, 2048), xlabel='Definitions in the input program', ylabel='Repair speedup')
        ax.set_xticks(sizes[::2], [f'{v:,}' for v in sizes[::2]])
        ax.set_yticks([.125, .5, 1, 2, 8, 32, 128, 512, 2048])
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f'{y:g}×'))
        ax.text(18000, 1.24, 'Parity', fontsize=10)
        for j, offset in [(0, (8, 14 if ratios[0] > 1 else -13)), (3, (-10, 14)), (-1, (-65, 4))]:
            ax.annotate(f'{ratios[j]:.2f}×', (sizes[j], ratios[j]), xytext=offset,
                        textcoords='offset points', color=green, weight='bold')
        fig.savefig(f'{port.lower()}-speedup.png', dpi=180)
        plt.close(fig)
