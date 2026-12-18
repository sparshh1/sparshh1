"""Draw assets/scope.svg: an oscilloscope that hunts through noise, locks onto a clean
signal, then shows the tagline. Pure SVG + SMIL, so it animates inside a README <img>.

    python3 scripts/scope.py
"""
import math
import random
from pathlib import Path

W, H = 900, 300
X0, X1 = 30, 870            # screen left/right
Y0, Y1 = 44, 256            # screen top/bottom
CY, AMP = 172, 44           # trace centre line and clean amplitude
N = 220                     # samples per trace
CYCLES = 3                  # periods across the screen
DUR = "9s"

TRACE = "#A78BFA"           # matches the README accent
AMBER = "#FBBF24"
GRID = "#2A3340"
FONT = "JetBrains Mono, SFMono-Regular, Menlo, Consolas, monospace"

rng = random.Random(7)


def xs():
    return [X0 + (X1 - X0) * i / (N - 1) for i in range(N)]


def frame(noise, signal, phase, spikes=0):
    """One trace: Gaussian noise + a sine of the given weight + a few spikes."""
    ys = []
    spike_at = set(rng.sample(range(N), spikes))
    for i, x in enumerate(xs()):
        t = i / (N - 1)
        s = math.sin(2 * math.pi * CYCLES * t + phase)
        y = signal * AMP * s + noise * rng.gauss(0, 26)
        if i in spike_at:
            y += rng.choice((-1, 1)) * rng.uniform(50, 85)
        y = max(-(CY - Y0 - 6), min(Y1 - CY - 6, y))
        ys.append(CY - y)
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs(), ys))


# Untriggered: the phase drifts frame to frame, like a scope that has not locked yet.
frames = [
    frame(1.00, 0.00, 0.0, spikes=6),
    frame(0.95, 0.10, 1.7, spikes=5),
    frame(0.80, 0.30, 3.9, spikes=4),
    frame(0.55, 0.55, 0.9, spikes=2),
    frame(0.30, 0.80, 2.6, spikes=1),
    frame(0.08, 0.97, 0.15),
    frame(0.00, 1.00, 0.0),
    frame(0.00, 1.00, 0.0),
    frame(1.00, 0.00, 0.0, spikes=6),
]
#           noise ......................... lock   hold      fade back
key_times = [0, .06, .13, .20, .27, .34, .40, .93, 1]
assert len(frames) == len(key_times)


def anim_d():
    return (f'<animate attributeName="d" dur="{DUR}" repeatCount="indefinite" '
            f'keyTimes="{";".join(map(str, key_times))}" values="{";".join(frames)}"/>')


def fade(on_from, on_to, off_from, off_to, peak=1):
    kt = [0, on_from, on_to, off_from, off_to, 1]
    vals = [0, 0, peak, peak, 0, 0]
    return (f'<animate attributeName="opacity" dur="{DUR}" repeatCount="indefinite" '
            f'keyTimes="{";".join(map(str, kt))}" values="{";".join(map(str, vals))}"/>')


def grid():
    out = []
    cols, rows = 10, 8
    dx, dy = (X1 - X0) / cols, (Y1 - Y0) / rows
    for c in range(1, cols):
        x = X0 + c * dx
        out.append(f'<line x1="{x:.1f}" y1="{Y0}" x2="{x:.1f}" y2="{Y1}"/>')
    for r in range(1, rows):
        y = Y0 + r * dy
        out.append(f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}"/>')
    # minor ticks on the centre axes
    mx, my = (X0 + X1) / 2, (Y0 + Y1) / 2
    ticks = []
    for i in range(cols * 5 + 1):
        x = X0 + i * dx / 5
        ticks.append(f'<line x1="{x:.1f}" y1="{my - 3}" x2="{x:.1f}" y2="{my + 3}"/>')
    for i in range(rows * 5 + 1):
        y = Y0 + i * dy / 5
        ticks.append(f'<line x1="{mx - 3}" y1="{y:.1f}" x2="{mx + 3}" y2="{y:.1f}"/>')
    return "\n    ".join(out), "\n    ".join(ticks), mx, my


grid_lines, grid_ticks, MX, MY = grid()

# draw-in: the beam sweeps left to right at the start of every cycle
sweep = (f'<animate attributeName="stroke-dashoffset" dur="{DUR}" repeatCount="indefinite" '
         f'keyTimes="0;0.09;1" values="1000;0;0"/>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Oscilloscope trace that searches through noise, locks onto a clean signal and shows: build the thing, then tell the story">
  <title>build the thing → tell the story</title>
  <defs>
    <radialGradient id="vignette" cx="50%" cy="50%" r="70%">
      <stop offset="0%" stop-color="#121826"/>
      <stop offset="100%" stop-color="#05070b"/>
    </radialGradient>
    <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" opacity="0.025"/>
    </pattern>
    <filter id="glow" x="-5%" y="-30%" width="110%" height="160%">
      <feGaussianBlur stdDeviation="4"/>
    </filter>
    <filter id="soft" x="-5%" y="-50%" width="110%" height="200%">
      <feGaussianBlur stdDeviation="2.2"/>
    </filter>
    <clipPath id="screen"><rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" rx="6"/></clipPath>
  </defs>

  <!-- bezel -->
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="#0a0d12" stroke="#1f2733" stroke-width="2"/>

  <!-- header readouts -->
  <g font-family="{FONT}" font-size="12" letter-spacing="1">
    <text x="{X0 + 2}" y="30" fill="#8b95a5">SPARSH TYAGI · ECE @ DTU</text>
    <text x="{X1 - 2}" y="30" fill="#8b95a5" text-anchor="end"><tspan fill="{TRACE}">■ CH1</tspan>  1.00V/div   M 5.00ms   ƒ 60.0Hz</text>
  </g>

  <!-- screen -->
  <rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" rx="6" fill="url(#vignette)" stroke="#273142"/>
  <g clip-path="url(#screen)">
    <g stroke="{GRID}" stroke-width="1" stroke-dasharray="2 4">
    {grid_lines}
    </g>
    <g stroke="#3a4658" stroke-width="1">
    <line x1="{X0}" y1="{MY}" x2="{X1}" y2="{MY}"/>
    <line x1="{MX}" y1="{Y0}" x2="{MX}" y2="{Y1}"/>
    {grid_ticks}
    </g>

    <!-- trigger level marker -->
    <path d="M{X1 - 1},{CY} l-9,-6 v12 z" fill="{AMBER}" opacity="0.9"/>

    <!-- trace: wide glow, then the sharp beam -->
    <g fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="1000" stroke-dashoffset="1000">
      <path d="{frames[0]}" pathLength="1000" stroke="{TRACE}" stroke-width="7" opacity="0.45" filter="url(#glow)">{anim_d()}{sweep}</path>
      <path d="{frames[0]}" pathLength="1000" stroke="#EDE9FE" stroke-width="1.6">{anim_d()}{sweep}</path>
    </g>

    <!-- tagline, fades in once the signal locks -->
    <g font-family="{FONT}" font-weight="600" text-anchor="middle" opacity="0">
      {fade(.42, .50, .88, .94)}
      <text x="{W / 2}" y="98" font-size="30" fill="{TRACE}" filter="url(#soft)" opacity="0.7">build the thing → tell the story</text>
      <text x="{W / 2}" y="98" font-size="30" fill="#F5F3FF">build the thing → tell the story</text>
    </g>

    <rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" fill="url(#scan)"/>
  </g>

  <!-- footer readouts: trigger state flips from searching to locked -->
  <g font-family="{FONT}" font-size="12" letter-spacing="1">
    <text x="{X0 + 2}" y="{H - 16}" fill="#8b95a5">TRIG ↑</text>
    <g>
      {fade(0, .001, .36, .40)}
      <text x="{X0 + 66}" y="{H - 16}" fill="{AMBER}">SEARCHING<tspan>
        <animate attributeName="opacity" dur="0.6s" repeatCount="indefinite" values="1;0;1"/>…</tspan></text>
    </g>
    <g opacity="0">
      {fade(.40, .41, .93, .97)}
      <text x="{X0 + 66}" y="{H - 16}" fill="{TRACE}">● LOCKED</text>
    </g>
    <text x="{X1 - 2}" y="{H - 16}" fill="#8b95a5" text-anchor="end">noise → signal   Vpp 2.00V</text>
  </g>
</svg>
'''

out = Path(__file__).resolve().parent.parent / "assets" / "scope.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(svg)
print(f"wrote {out} ({len(svg) / 1024:.1f} KB)")
