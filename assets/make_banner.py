"""Build assets/snakebytes-banner.svg: the SnakeBytes poster, animated.

    python assets/make_banner.py

The poster (snakebytes-poster.png) is embedded as a JPEG; everything that moves
is an SVG overlay on top of it, aligned to the artwork's pixel coordinates
(1447 x 1087). All motion stops for readers who ask their system for reduced motion.
"""
import base64
import io
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
W, H = 1447, 1087

img = Image.open(HERE / "snakebytes-poster.png").convert("RGB")
buf = io.BytesIO()
img.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
B64 = base64.b64encode(buf.getvalue()).decode()
HREF = f"data:image/jpeg;base64,{B64}"

# --- overlays ---------------------------------------------------------------

# gears in the top frame: a circular copy of the art, turning in place
GEARS = [(495, 23, 29, 24, 1), (723, 6, 24, 18, -1), (965, 26, 29, 28, -1)]

def gear(i, x, y, r, secs, direction):
    sweep = 360 * direction
    return f'''
  <clipPath id="g{i}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>
  <g clip-path="url(#g{i})">
    <g class="spin" style="transform-origin:{x}px {y}px; animation-duration:{secs}s; --sweep:{sweep}deg">
      <use href="#art"/>
    </g>
  </g>'''

# the Snake_Byte loop: Blog -> Code -> Experiment -> Refine -> Blog
LOOP = "M1197,175 C1240,150 1270,150 1305,175 C1345,200 1345,240 1330,262 C1290,300 1200,300 1160,262 C1135,235 1160,195 1197,175 Z"

# twinkles in the purple sky and on the brass
STARS = [(392, 22), (452, 70), (1020, 40), (1085, 18), (1398, 78), (60, 18), (300, 120),
         (1130, 102), (640, 250), (835, 245), (590, 690), (870, 700), (40, 760), (1420, 740)]

def star(i, x, y):
    d = 2.2 + (i * 0.37) % 2.6
    delay = (i * 0.61) % 3.0
    return (f'<g class="twinkle" style="animation-duration:{d:.2f}s;animation-delay:{delay:.2f}s;'
            f'transform-origin:{x}px {y}px">'
            f'<path d="M{x},{y-9} L{x+2},{y-2} L{x+9},{y} L{x+2},{y+2} L{x},{y+9} L{x-2},{y+2} L{x-9},{y} L{x-2},{y-2} Z" '
            f'fill="#fff6d8"/><circle cx="{x}" cy="{y}" r="2.4" fill="#ffffff"/></g>')

# steam from the 3R mug
STEAM = "".join(
    f'<path class="steam" style="animation-delay:{k * 1.1:.1f}s" '
    f'd="M{330 + 9 * k},992 C{318 + 9 * k},975 {344 + 9 * k},962 {332 + 9 * k},945 C{322 + 9 * k},932 {340 + 9 * k},922 {333 + 9 * k},908" '
    f'fill="none" stroke="#f3e9ff" stroke-width="3" stroke-linecap="round"/>'
    for k in range(3))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"
     aria-label="SnakeBytes: code, ideas, experiments and blogs from Ted Tanner. github.com/tedtanne/snakebytes">
<title>SnakeBytes</title>
<style>
  .spin {{ animation: spin linear infinite; }}
  @keyframes spin {{ to {{ transform: rotate(var(--sweep)); }} }}
  .glow {{ animation: glow 4.5s ease-in-out infinite; mix-blend-mode: screen; }}
  @keyframes glow {{ 0%,100% {{ opacity: .15 }} 50% {{ opacity: .55 }} }}
  .lamp {{ animation: glow 3s ease-in-out infinite; mix-blend-mode: screen; }}
  .twinkle {{ animation: twinkle ease-in-out infinite; opacity: 0; }}
  @keyframes twinkle {{ 0%,100% {{ opacity: 0; transform: scale(.3) }} 50% {{ opacity: .95; transform: scale(1) }} }}
  .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0 }} }}
  .steam {{ animation: steam 3.3s ease-out infinite; opacity: 0; }}
  @keyframes steam {{ 0% {{ opacity: 0; transform: translateY(8px) }} 30% {{ opacity: .55 }} 100% {{ opacity: 0; transform: translateY(-26px) }} }}
  .scan {{ animation: scan 3.8s linear infinite; mix-blend-mode: screen; }}
  @keyframes scan {{ from {{ transform: translateY(0) }} to {{ transform: translateY(118px) }} }}
  .eye {{ animation: eye 8s ease-in-out infinite; opacity: 0; }}
  .halo {{ animation-name: halo; }}
  @keyframes eye {{
    0%   {{ opacity: 0;   fill: #39ff14 }}
    10%  {{ opacity: 1;   fill: #39ff14 }}
    35%  {{ opacity: 1;   fill: #e27dff }}
    60%  {{ opacity: 1;   fill: #39ff14 }}
    80%  {{ opacity: 0;   fill: #39ff14 }}
    100% {{ opacity: 0;   fill: #39ff14 }}
  }}
  @keyframes halo {{
    0%   {{ opacity: 0;   fill: #39ff14 }}
    10%  {{ opacity: .75; fill: #39ff14 }}
    35%  {{ opacity: .85; fill: #e27dff }}
    60%  {{ opacity: .75; fill: #39ff14 }}
    80%  {{ opacity: 0;   fill: #39ff14 }}
    100% {{ opacity: 0;   fill: #39ff14 }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    .spin, .glow, .lamp, .twinkle, .cursor, .steam, .scan, .eye {{ animation: none; }}
    .twinkle, .steam, .scan, .eye {{ opacity: 0; }}
    .runner {{ display: none; }}
  }}
</style>
<defs>
  <image id="art" href="{HREF}" width="{W}" height="{H}"/>
  <radialGradient id="snakeGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#d98bff" stop-opacity=".9"/>
    <stop offset=".55" stop-color="#a24bff" stop-opacity=".35"/>
    <stop offset="1" stop-color="#7a2bff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="lampGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#fff2b8" stop-opacity=".9"/>
    <stop offset="1" stop-color="#ffcc55" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="runnerGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#ffffff"/>
    <stop offset=".35" stop-color="#ffd27a"/>
    <stop offset="1" stop-color="#ff9d2e" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="scanLine" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c88cff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#e7c9ff" stop-opacity=".35"/>
    <stop offset="1" stop-color="#c88cff" stop-opacity="0"/>
  </linearGradient>
  <filter id="eyeBlur" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="8"/></filter>
  <filter id="eyeSoft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2"/></filter>
  <clipPath id="screen"><rect x="612" y="452" width="226" height="128" rx="4"/></clipPath>
</defs>

<use href="#art"/>
{"".join(gear(i, *g) for i, g in enumerate(GEARS))}

<!-- the ouroboros breathes -->
<ellipse class="glow" cx="725" cy="500" rx="250" ry="230" fill="url(#snakeGlow)"/>
<!-- the snake's eyes: green, to purple, back to green, then fade -->
<g>
  <ellipse class="eye halo" cx="700.5" cy="321" rx="26" ry="19" filter="url(#eyeBlur)"/>
  <ellipse class="eye" cx="700.5" cy="321" rx="9" ry="6.5" filter="url(#eyeSoft)"/>
  <ellipse class="eye halo" cx="665.5" cy="327.5" rx="15" ry="12" filter="url(#eyeBlur)" style="animation-delay:.15s"/>
  <ellipse class="eye" cx="665.5" cy="327.5" rx="5.5" ry="4.5" filter="url(#eyeSoft)" style="animation-delay:.15s"/>
</g>
<!-- the GitHub lamp above the laptop -->
<circle class="lamp" cx="718" cy="418" r="62" fill="url(#lampGlow)"/>
<!-- a scanline across the laptop screen, and a cursor after tedtanne/snakebytes -->
<g clip-path="url(#screen)"><rect class="scan" x="612" y="440" width="226" height="14" fill="url(#scanLine)"/></g>
<rect class="cursor" x="808" y="530" width="9" height="16" fill="#e9d2ff"/>

<!-- the Snake_Byte loop: a spark runs Blog -> Code -> Experiment -> Refine, forever -->
<g class="runner">
  <circle r="22" fill="url(#runnerGlow)">
    <animateMotion dur="6s" repeatCount="indefinite" path="{LOOP}" rotate="auto"/>
  </circle>
  <circle r="5" fill="#fff">
    <animateMotion dur="6s" repeatCount="indefinite" path="{LOOP}"/>
  </circle>
</g>

{"".join(star(i, x, y) for i, (x, y) in enumerate(STARS))}
{STEAM}
</svg>
'''
(HERE / "snakebytes-banner.svg").write_text(svg)
print(f"wrote snakebytes-banner.svg, {len(svg) / 1e6:.2f} MB")
