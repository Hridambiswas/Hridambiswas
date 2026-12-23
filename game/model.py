"""The visitor-trained model on the profile page.

A hidden curve, a Gaussian process, and twenty places to look. Each visitor picks
one place. The model measures the curve there and updates. The score of a look is
how much of the model's doubt it removed, which depends only on where people looked.
Standard library only.
"""
import math, random
from html import escape

SPOTS = 'ABCDEFGHIJKLMNOPQRST'
VAR, LS, NOISE = 0.45, 0.075, 0.09
GRID = [i / 120 for i in range(121)]
DONE = 20            # a round ends when doubt falls to this percentage
MAX_LOOKS = 5        # per player, per round
PRIOR = math.sqrt(VAR)


def spot_x(s):
    return (SPOTS.index(s) + 0.5) / len(SPOTS)


def truth(round_no):
    r = random.Random(f'hidden-curve-{round_no}')
    waves = [(r.uniform(4, 24), r.uniform(0, 6.28), r.uniform(.4, 1)) for _ in range(5)]
    n = math.sqrt(sum(a * a for *_, a in waves) / 2)
    return lambda x: PRIOR * .95 * sum(a * math.sin(w * x + p) for w, p, a in waves) / n


def measure(round_no, spot, k):
    r = random.Random(f'noise-{round_no}-{spot}-{k}')
    return round(truth(round_no)(spot_x(spot)) + r.gauss(0, NOISE), 4)


def kern(a, b):
    return VAR * math.exp(-(a - b) ** 2 / (2 * LS * LS))


def posterior(looks, grid=GRID):
    """Mean and standard deviation of the model on the grid."""
    n = len(looks)
    if not n:
        return [0.0] * len(grid), [PRIOR] * len(grid)
    xs = [spot_x(l['spot']) for l in looks]
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = kern(xs[i], xs[j]) + (NOISE ** 2 if i == j else 0) - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]

    def solve(b):
        out = []
        for i in range(n):
            out.append((b[i] - sum(L[i][k] * out[k] for k in range(i))) / L[i][i])
        return out
    ys = solve([l['y'] for l in looks])
    mu, sd = [], []
    for g in grid:
        v = solve([kern(g, x) for x in xs])
        mu.append(sum(a * b for a, b in zip(v, ys)))
        sd.append(math.sqrt(max(VAR - sum(a * a for a in v), 0)))
    return mu, sd


def doubt(looks):
    """Average uncertainty, as a percentage of knowing nothing."""
    return 100 * sum(posterior(looks)[1]) / len(GRID) / PRIOR


def gains(looks):
    d = doubt(looks)
    return {s: d - doubt(looks + [{'spot': s, 'y': 0}]) for s in SPOTS}


def new_state():
    st = {'round': 0, 'looks': [], 'best': None, 'total': 0, 'players': [], 'last': None}
    return next_round(st)


def next_round(st):
    st['round'] += 1
    st['looks'] = [{'spot': s, 'y': measure(st['round'], s, 0), 'by': None, 'gain': 0} for s in 'DQ']
    return st


def play(st, spot, player):
    """Apply one look. Returns (state, reply, accepted)."""
    mine = [l for l in st['looks'] if l['by'] == player]
    if len(mine) >= MAX_LOOKS:
        return st, f'You have used your {MAX_LOOKS} looks for round {st["round"]}. Leave some for the next visitor, and come back for the next curve.', False
    g = gains(st['looks'])
    before = doubt(st['looks'])
    i = min(range(len(GRID)), key=lambda k: abs(GRID[k] - spot_x(spot)))
    sd0 = posterior(st['looks'])[1][i]
    y = measure(st['round'], spot, sum(l['spot'] == spot for l in st['looks']))
    st['prev'] = [dict(l) for l in st['looks']]
    st['looks'].append({'spot': spot, 'y': y, 'by': player, 'gain': round(g[spot], 1)})
    sd1 = posterior(st['looks'])[1][i]
    after = doubt(st['looks'])
    st['total'] += 1
    if player not in st['players']:
        st['players'].append(player)
    if not st['best'] or g[spot] > st['best']['gain']:
        st['best'] = {'by': player, 'gain': round(g[spot], 1), 'round': st['round'], 'spot': spot}
    top = max(g, key=g.get)
    msg = [f'You sent the model to **{spot}**.', '',
           f'Its uncertainty there went from ±{1.96 * sd0:.2f} to ±{1.96 * sd1:.2f}. Doubt across the whole curve went from {before:.0f}% to {after:.0f}%.', '']
    if g[top] - g[spot] < .05:
        msg.append('That was the single most useful place to look. The model would have picked the same one.')
    else:
        msg.append(f'The most useful look available was **{top}**, worth {g[top]:.1f} points. Yours was worth {g[spot]:.1f}.')
    st['last'] = {'by': player, 'spot': spot, 'gain': round(g[spot], 1)}
    if after <= DONE:
        msg += ['', f'You finished round {st["round"]}. The curve is learned, and a new one is waiting.']
        st['solved'] = {'round': st['round'], 'by': player, 'looks': len(st['looks']) - 2}
        st.pop('prev', None)
        next_round(st)
    msg += ['', 'The picture on the [profile page](https://github.com/Hridambiswas) updates within a few minutes.']
    return st, '\n'.join(msg), True


# ---------------------------------------------------------------- picture
TH = {'dark': dict(ink='#e6edf3', mute='#9198a1', rule='#30363d', warm='#b07af0',band='#5b1690',o1=.5,o2=.8, cool='#6cb6ff', bg='#0d1117'),
      'light': dict(ink='#1f2328', mute='#59636e', rule='#d1d9e0', warm='#5b1690',band='#5b1690',o1=.16,o2=.24, cool='#0a5fbd', bg='#ffffff')}
W, YM, SC, TOP, BOT = 1000, 268, 84, 96, 440


def _paths(looks):
    mu, sd = posterior(looks)
    py = lambda v: min(max(YM - v * SC, TOP), BOT)

    def band(m):
        up = [f'{g * W:.0f},{py(a + m * s):.1f}' for g, a, s in zip(GRID, mu, sd)]
        lo = [f'{g * W:.0f},{py(a - m * s):.1f}' for g, a, s in zip(GRID, mu, sd)]
        return 'M' + 'L'.join(up) + 'L' + 'L'.join(lo[::-1]) + 'Z'
    return band(1.96), band(1), 'M' + 'L'.join(f'{g * W:.0f},{py(a):.1f}' for g, a in zip(GRID, mu))


def draw(st, theme):
    c = TH[theme]
    now = _paths(st['looks'])
    old = _paths(st['prev']) if st.get('prev') else now
    d = round(doubt(st['looks']))
    font = '-apple-system,BlinkMacSystemFont,Segoe UI,Noto Sans,Helvetica,Arial,sans-serif'

    def t(x, y, s, size, fill, w=400, a='start'):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{escape(str(s))}</text>'

    def morph(o, n, attrs):
        an = '' if o == n else (f'<animate attributeName="d" begin="1s" dur="1.6s" fill="freeze" calcMode="spline" '
                                f'keyTimes="0;1" keySplines=".3 0 .2 1" values="{o};{n}"/>')
        return f'<path d="{o}" {attrs}>{an}</path>'
    b = t(0, 36, f'Round {st["round"]}', 38, c['ink'], 600)
    b += t(W, 36, f'{d}% doubt left', 38, c['warm'], 600, 'end')
    b += t(0, 72, f'ends at {DONE}%', 25, c['mute'])
    n = len(st['players'])
    b += t(W, 72, f'{st["total"]} {"look" if st["total"] == 1 else "looks"} by {n} {"visitor" if n == 1 else "visitors"} so far' if st['total'] else 'Nobody has played yet. Be the first.', 25, c['mute'], 400, 'end')
    for i, s in enumerate(SPOTS):
        x = (i + .5) * W / 20
        b += f'<path d="M{x} {TOP}V{BOT}" stroke="{c["rule"]}" stroke-width="1.5"/>'
        b += t(x, BOT + 32, s, 28, c['ink'], 600, 'middle')
    b += morph(old[0], now[0], f'fill="{c["band"]}" opacity="{c["o1"]}"')
    b += morph(old[1], now[1], f'fill="{c["band"]}" opacity="{c["o2"]}"')
    b += morph(old[2], now[2], f'fill="none" stroke="{c["warm"]}" stroke-width="3.5" stroke-linejoin="round"')
    fresh = len(st['looks']) - 1 if st.get('prev') else -1
    for i, l in enumerate(st['looks']):
        x, y = spot_x(l['spot']) * W, min(max(YM - l['y'] * SC, TOP), BOT)
        if i == fresh:
            b += (f'<circle cx="{x}" cy="{y:.1f}" r="8" fill="none" stroke="{c["cool"]}" stroke-width="3">'
                  '<animate attributeName="r" values="8;36" dur="2s" repeatCount="indefinite"/>'
                  '<animate attributeName="opacity" values="1;0" dur="2s" repeatCount="indefinite"/></circle>')
        b += f'<circle cx="{x}" cy="{y:.1f}" r="8" fill="{c["cool"] if i == fresh else c["ink"]}" stroke="{c["bg"]}" stroke-width="2"/>'
    if st.get('last'):
        b += t(0, 512, f'Last look: @{st["last"]["by"]} at {st["last"]["spot"]}, {st["last"]["gain"]} points', 25, c['mute'])
    if st['best']:
        b += t(0, 548, f'Best look ever: @{st["best"]["by"]}, {st["best"]["gain"]} points', 25, c['mute'])
    H = 560 if st.get('last') else 484
    label = f'Round {st["round"]}. A curve the model is learning from visitors. {d}% of its doubt is left. The shaded band is widest where nobody has looked.'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{label}" font-family="{font}">{b}</svg>')
