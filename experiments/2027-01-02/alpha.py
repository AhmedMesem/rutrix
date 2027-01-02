"""Does structure buy the exponent? States visited to the first exact solution, as a function of the
description length H of the solution found.

Model under test: states ~ 2^(alpha * H). Blind enumeration by description length has alpha = 1 by
Kraft: the number of programs shorter than H is about 2^H, so you pay the information content of the
answer. The question is what the structured order pays.

Orders, all over the same 131,072-program space (f, g, s0) and the same 12 domains as loop.py:
  fixed    lexicographic, (f, g, s0). Blind with no length ordering at all.
  costlex  by cost, ties lexicographic. This is the pure blind-by-length order, the one alpha = 1 is
           about.
  costsim  by cost, ties by similarity to programs already found. loop.py's 'cost' order.
  sim      by similarity first, then cost. loop.py's prior order, the one analyse.py prices.

For each domain and order: states visited (1-based position of the first exact program), H in bits
(cost_anf(f) + cost_anf(g) + 1), and log2(states)/H.

Three things reported as carefully as the numbers themselves:
  - whether each order finds the same program, so H is comparable across orders;
  - the space cap: log2(131072) = 17, so any order's log2(states) is at most 17 and alpha is at most
    17/H by construction. Where H > 17 the space itself bounds alpha below 1 and the comparison of
    alphas across orders is confounded with that cap;
  - the sample: 12 domains, so the slope is reported with its residuals and R^2 and is not offered as
    a law.
"""
import json, math
import numpy as np
import loop as L
from grammar import cost_anf

SPACE = 131072
LOG2_SPACE = math.log2(SPACE)


def all_programs():
    """Every program with its cost, in lexicographic order. 131,072 rows."""
    rows = []
    for f in range(256):
        cf = cost_anf(f)[0]
        for g in range(256):
            c = cf + cost_anf(g)[0] + 1
            for s0 in (0, 1):
                rows.append((c, f, g, s0))
    return rows


def position(order, best, found, progs):
    """1-based rank of `best` in the given order."""
    if order == 'fixed':
        return 1 + best['f'] * 512 + best['g'] * 2 + best['s0']
    if order == 'costlex':
        key = lambda p: (p['cost'], p['f'], p['g'], p['s0'])
    elif order == 'costsim':
        key = lambda p: (p['cost'], -max([L.sim(p, q) for q in found], default=0), p['f'], p['g'], p['s0'])
    else:
        key = lambda p: (-max([L.sim(p, q) for q in found], default=0), p['cost'], p['f'], p['g'], p['s0'])
    kb = key(best)
    n = 0
    for c, f, g, s0 in progs:
        if key(dict(cost=c, f=f, g=g, s0=s0)) < kb:
            n += 1
    return n + 1


def choose(order, ex, found):
    if order in ('fixed', 'costlex'):
        return min(ex, key=lambda p: (p['cost'], p['f'], p['g'], p['s0']))
    if order == 'costsim':
        return min(ex, key=lambda p: (p['cost'], -max([L.sim(p, q) for q in found], default=0),
                                      p['f'], p['g'], p['s0']))
    return min(ex, key=lambda p: (-max([L.sim(p, q) for q in found], default=0), p['cost'],
                                  p['f'], p['g'], p['s0']))


def run(order, seeds, progs):
    found = list(seeds)
    rows = []
    for i, (task, k, note) in enumerate(L.SEQ):
        ex = L.cached_scan(task, k)
        best = choose(order, ex, found)
        m = position(order, best, found, progs)
        h_min = min(p['cost'] for p in ex)
        rows.append(dict(i=i + 1, domain='%s%d' % (task, k), note=note, states=m,
                         H=best['cost'], H_min=h_min, found_min=(best['cost'] == h_min),
                         f=best['f'], g=best['g'], s0=best['s0'],
                         alpha=math.log2(m) / best['cost'],
                         log2_states=math.log2(m),
                         n_exact=len(ex), cat=('seed' if any(L.sim(best, s) == 3 for s in seeds) else
                                               'repeat' if any(L.sim(best, s) == 3 for s in found) else
                                               'shape' if any(L.sim(best, s) >= 2 for s in found) else 'novel')))
        if i < L.TAIL_FROM and not any(L.sim(best, s) == 3 for s in found):
            found.append(best)
    return rows


def fit(rows):
    x = np.array([r['H'] for r in rows], float)
    y = np.array([r['log2_states'] for r in rows], float)
    slope, intercept = np.polyfit(x, y, 1)
    pred = slope * x + intercept
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    through = float((x * y).sum() / (x * x).sum())
    return {'slope': float(slope), 'intercept': float(intercept),
            'r2': 1 - ss_res / ss_tot if ss_tot else None,
            'slope_through_origin': through,
            'mean_alpha': float(np.mean([r['alpha'] for r in rows])),
            'min_alpha': float(np.min([r['alpha'] for r in rows])),
            'max_alpha': float(np.max([r['alpha'] for r in rows])),
            'n': len(rows)}


def cost_distribution(progs):
    """How many of the 131,072 programs sit at each cost, so that 2^H / states can be read as a property
    of the space's own cost distribution rather than of any search."""
    from collections import Counter
    c = Counter(p[0] for p in progs)
    rows, cum = [], 0
    for cost in sorted(c):
        cum += c[cost]
        rows.append({'cost': cost, 'n_at_cost': c[cost], 'cumulative': cum,
                     'log2_cumulative': math.log2(cum), 'two_pow_cost': 2 ** cost,
                     'two_pow_over_cumulative': 2 ** cost / cum})
    return rows


def main():
    progs = all_programs()
    seeds = L.resolve_seeds()
    print('seeds:', [(s['name'], s['cost']) for s in seeds])
    print('space %d = 2^%.0f, so log2(states) <= %.0f for every order\n' % (SPACE, LOG2_SPACE, LOG2_SPACE))

    out = {'space': SPACE, 'log2_space': LOG2_SPACE, 'seeds': [(s['name'], s['cost']) for s in seeds],
           'orders': {}, 'note': 'states = 1-based rank of the first exact program; H = cost_anf(f)+cost_anf(g)+1'}
    for order in ('fixed', 'costlex', 'costsim', 'sim'):
        rows = run(order, seeds, progs)
        out['orders'][order] = {'rows': rows, 'fit': fit(rows)}
        f = out['orders'][order]['fit']
        print('== %s: slope %.3f (intercept %.2f, R2 %s) through-origin %.3f, mean alpha %.3f [%.3f, %.3f], n=%d' % (
            order, f['slope'], f['intercept'],
            ('%.3f' % f['r2']) if f['r2'] is not None else 'n/a',
            f['slope_through_origin'], f['mean_alpha'], f['min_alpha'], f['max_alpha'], f['n']))
        for r in rows:
            print('   %-2d %-7s states %7d  H %2d  Hmin %2d  log2 %5.2f  alpha %.3f  %s%s' % (
                r['i'], r['domain'], r['states'], r['H'], r['H_min'], r['log2_states'], r['alpha'],
                r['cat'], '' if r['found_min'] else '  (not the shortest exact program)'))

    # are the found programs the same across orders, so that H is comparable?
    same = {}
    for a in out['orders']:
        for b in out['orders']:
            if a >= b:
                continue
            ra = [(r['f'], r['g'], r['s0'], r['H']) for r in out['orders'][a]['rows']]
            rb = [(r['f'], r['g'], r['s0'], r['H']) for r in out['orders'][b]['rows']]
            diff = [i for i in range(len(ra)) if ra[i] != rb[i]]
            same['%s_vs_%s' % (a, b)] = {'differing_domains': len(diff),
                                         'indices': [i + 1 for i in diff],
                                         'H_pairs': [(ra[i][3], rb[i][3]) for i in diff]}
    out['program_agreement'] = same
    print('\nprogram agreement between orders:')
    for k, v in same.items():
        print('  %-16s %d of 12 domains differ  %s' % (k, v['differing_domains'],
              ('H pairs ' + str(v['H_pairs'])) if v['H_pairs'] else ''))

    dist = cost_distribution(progs)
    out['cost_distribution'] = dist
    hs = sorted({r['H'] for o in out['orders'] for r in out['orders'][o]['rows']})
    print('\nprograms at each cost (cost = cost_anf(f)+cost_anf(g)+1), and how far the space is from a '
          'free code at that length:')
    print('  cost  n_at_cost  cumulative  log2(cum)     2^cost   2^cost/cum   H of a found program')
    for r in dist:
        if r['cost'] < 9:
            continue
        print('  %4d %10d %11d %10.2f %11d %12.0f   %s' % (
            r['cost'], r['n_at_cost'], r['cumulative'], r['log2_cumulative'], r['two_pow_cost'],
            r['two_pow_over_cumulative'], '<-- ' + str(r['cost']) if r['cost'] in hs else ''))

    json.dump(out, open('results/alpha.json', 'w'), indent=1)
    print('\nwritten results/alpha.json')


if __name__ == '__main__':
    main()
