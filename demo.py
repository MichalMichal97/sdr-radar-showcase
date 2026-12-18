"""A single synthetic target, one missed update and a one-second sample period."""
from pathlib import Path


def estimate(samples):
    history = []
    for t, value in enumerate(samples):
        if value is not None:
            history.append((t, value))
            yield t, value, "TRACK"
        elif len(history) >= 2:
            (a, x), (b, y) = history[-2:]
            yield t, y + (t-b)*(y-x)/(b-a), "COAST"


def render(rows):
    points = [(80+100*t, 300-7*r, state) for t, r, state in rows]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 370">',
           '<rect width="820" height="370" fill="#102037"/>',
           '<g fill="white" font-family="sans-serif" font-size="16">',
           '<text x="30" y="28">Synthetic range (m)   /   Cyan = measured   /   Amber = predicted</text>']
    for r in range(0, 40, 10):
        y = 300-7*r
        svg.append(f'<path d="M60 {y}h710" stroke="#435268"/><text x="25" y="{y+5}">{r}</text>')
    for (x,y,s),(u,v,w) in zip(points, points[1:]):
        dash = '6 5' if 'COAST' in (s,w) else 'none'
        svg.append(f'<path d="M{x} {y}L{u} {v}" stroke="white" stroke-dasharray="{dash}"/>')
    for x,y,state in points:
        color = '#ffbc51' if state == 'COAST' else '#51e1cf'
        svg.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{color}"/><text x="{x-5}" y="327">{(x-80)//100}</text>')
    return ''.join(svg) + '<text x="375" y="355">Time (s)</text></g></svg>'


if __name__ == "__main__":
    rows = list(estimate([32, 29, 26, None, 21, 18, 15, 12]))
    print(*rows, sep="\n")
    Path("demo.svg").write_text(render(rows), encoding="utf-8")
