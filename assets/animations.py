"""Lightweight, GPU-friendly interactive animation components for RoamWise AI.

Pure HTML / CSS / SVG / vanilla Canvas generators — zero heavy frontend dependencies.
All animations respect `prefers-reduced-motion: reduce` and pause when off-screen.
"""

from __future__ import annotations

import html
import json
from typing import Any


def _esc(text: object) -> str:
    return html.escape(str(text or ""))


def _flatten_html(markup: str) -> str:
    """Strip indentation and blank lines so Markdown never treats HTML/SVG as a code block."""
    return "".join(line.strip() for line in markup.splitlines() if line.strip())


def build_ambient_particles_html() -> str:
    """Global travel-themed live ambient background rendered across all 7 pages.

    Includes drifting mist glows, fine SVG flight paths, gliding aircraft silhouettes,
    pulsing destination beacons, faint coordinates, an infinity orbital arc, and
    soft floating sage/champagne-gold/ivory particles. Strictly behind content (`pointer-events: none`).
    """
    specs = [
        (5, 16, 4.5, "#B89B6A", 0.42, 19, 0, -44),
        (11, 68, 3.5, "#6F8F78", 0.36, 23, -4, -38),
        (17, 29, 5.5, "#FFFFFF", 0.78, 17, -7, -50),
        (24, 84, 4, "#B89B6A", 0.35, 25, -2, -34),
        (32, 12, 4.5, "#6F8F78", 0.30, 21, -9, -46),
        (41, 56, 3.5, "#FFFFFF", 0.70, 18, -3, -40),
        (49, 20, 5, "#B89B6A", 0.34, 24, -6, -42),
        (58, 76, 4, "#6F8F78", 0.34, 20, -11, -48),
        (66, 38, 3.5, "#FFFFFF", 0.72, 22, -5, -36),
        (74, 14, 5, "#B89B6A", 0.36, 26, -8, -44),
        (82, 62, 4.5, "#6F8F78", 0.36, 19, -1, -50),
        (90, 26, 4, "#FFFFFF", 0.75, 21, -12, -38),
        (94, 80, 4.5, "#B89B6A", 0.32, 24, -10, -42),
        (15, 92, 3.5, "#6F8F78", 0.28, 27, -14, -40),
        (71, 91, 4.5, "#FFFFFF", 0.68, 22, -13, -46),
        (87, 46, 3.5, "#B89B6A", 0.30, 23, -5, -36),
        (38, 88, 4, "#A9B9A4", 0.34, 26, -9, -42),
        (8, 42, 4, "#FFFFFF", 0.66, 20, -6, -38),
    ]
    dots = "".join(
        f'<span class="rw-amb-dot" style="left:{lx}%;top:{ty}%;width:{sz}px;height:{sz}px;'
        f'background:{col};opacity:{op};animation-duration:{dur}s;animation-delay:{dly}s;'
        f'--rw-dy:{dy}px;"></span>'
        for lx, ty, sz, col, op, dur, dly, dy in specs
    )
    coords = (
        '<span class="rw-bg-coord rw-bg-coord-1">35.0116° N · 135.7681° E</span>'
        '<span class="rw-bg-coord rw-bg-coord-2">38.7223° N · 9.1393° W</span>'
        '<span class="rw-bg-coord rw-bg-coord-3">26.9124° N · 75.7873° E</span>'
        '<span class="rw-bg-coord rw-bg-coord-4">64.1466° N · 21.9426° W</span>'
    )
    bg_svg = (
        '<svg class="rw-bg-svg" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
        # Fine sweeping flight arcs across outer edges
        '<path id="rwBgArc1" class="rw-bg-arc" d="M-40,210 Q380,40 820,170 T1480,120" fill="none" stroke="rgba(35,75,58,0.28)" stroke-width="1.4" stroke-dasharray="7 9"/>'
        '<path id="rwBgArc2" class="rw-bg-arc rw-bg-arc-slow" d="M-30,740 Q420,560 900,720 T1490,620" fill="none" stroke="rgba(184,155,106,0.34)" stroke-width="1.4" stroke-dasharray="6 10"/>'
        # Faint orbital arc + infinity whisper in lower right corner
        '<ellipse cx="1290" cy="770" rx="220" ry="72" transform="rotate(-14 1290 770)" fill="none" stroke="rgba(35,75,58,0.14)" stroke-width="1.1"/>'
        '<path class="rw-bg-arc" d="M1260,150 C1232,118 1172,118 1172,150 C1172,182 1232,182 1260,150 C1288,118 1348,118 1348,150 C1348,182 1288,182 1260,150 Z" fill="none" stroke="rgba(184,155,106,0.24)" stroke-width="1.3" stroke-dasharray="14 18"/>'
        # Moving aircraft along flight arcs
        '<g class="rw-bg-plane"><polygon points="9,0 -6,-5 -3,0 -6,5" fill="rgba(35,75,58,0.58)"/>'
        '<animateMotion dur="26s" repeatCount="indefinite" rotate="auto"><mpath href="#rwBgArc1"/></animateMotion></g>'
        '<g class="rw-bg-plane"><polygon points="8,0 -5.5,-4.2 -2.5,0 -5.5,4.2" fill="rgba(184,155,106,0.68)"/>'
        '<animateMotion dur="32s" repeatCount="indefinite" rotate="auto"><mpath href="#rwBgArc2"/></animateMotion></g>'
        # Subtle glowing destination beacons along edges
        '<circle cx="132" cy="148" r="3" fill="#B89B6A" opacity="0.5"/>'
        '<circle cx="132" cy="148" r="10" fill="none" stroke="#B89B6A" stroke-width="1" class="rw-bg-beacon"/>'
        '<circle cx="1318" cy="150" r="3" fill="#234B3A" opacity="0.45"/>'
        '<circle cx="1318" cy="150" r="11" fill="none" stroke="#234B3A" stroke-width="1" class="rw-bg-beacon rw-bg-beacon-2"/>'
        '<circle cx="96" cy="698" r="2.8" fill="#234B3A" opacity="0.42"/>'
        '<circle cx="96" cy="698" r="10" fill="none" stroke="#234B3A" stroke-width="1" class="rw-bg-beacon rw-bg-beacon-2"/>'
        '<circle cx="1338" cy="645" r="3" fill="#B89B6A" opacity="0.48"/>'
        '<circle cx="1338" cy="645" r="11" fill="none" stroke="#B89B6A" stroke-width="1" class="rw-bg-beacon"/>'
        '</svg>'
    )
    return _flatten_html(
        '<div class="rw-ambient-layer" aria-hidden="true">'
        '<div class="rw-amb-glow rw-amb-glow-1"></div>'
        '<div class="rw-amb-glow rw-amb-glow-2"></div>'
        '<div class="rw-amb-mist"></div>'
        f"{bg_svg}"
        f"{coords}"
        f"{dots}"
        "</div>"
    )


def build_infinity_badge_html(label: str = "Eight interconnected AI travel agents") -> str:
    """Subtle inline infinity-shaped travel path with a traveling light particle."""
    return _flatten_html(f"""
<div class="rw-ai-pill">
<svg class="rw-infinity-mini" width="32" height="15" viewBox="0 0 60 28" aria-hidden="true">
<path id="rwInfPathMini" d="M30,14 C23,4 7,4 7,14 C7,24 23,24 30,14 C37,4 53,4 53,14 C53,24 37,24 30,14 Z" fill="none" stroke="#C7D4CA" stroke-width="2.2" stroke-linecap="round"/>
<path d="M30,14 C23,4 7,4 7,14 C7,24 23,24 30,14 C37,4 53,4 53,14 C53,24 37,24 30,14 Z" fill="none" stroke="#1F4A38" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="28 112" class="rw-inf-trace"/>
<circle r="2.7" fill="#B89B6A" class="rw-inf-particle">
<animateMotion dur="4.2s" repeatCount="indefinite" rotate="auto"><mpath href="#rwInfPathMini"/></animateMotion>
</circle>
</svg>
<span>{_esc(label)}</span>
</div>
""")


def build_globe_html(destinations: list[dict[str, Any]], height: int = 335) -> str:
    """Interactive 3D orthographic rotating Earth rendered on HTML5 Canvas.

    Features:
    - Real simplified continent outlines in RoamWise sage/forest palette
    - Latitude/longitude graticule & subtle atmospheric rim
    - Drag-to-rotate with smooth inertia + gentle auto-rotation
    - Pulsing destination markers with interactive hover tooltips
    - Curved great-circle routes with tiny aircraft moving along heading
    - Soft ambient floating particles
    - IntersectionObserver pause when scrolled out of view
    - Reduced-motion support + static SVG fallback
    """
    markers = [
        {
            "name": d["name"],
            "lat": float(d["lat"]),
            "lon": float(d["lon"]),
            "region": d.get("region", ""),
            "daily": int(d.get("typical_daily_usd", 100)),
        }
        for d in destinations
    ]
    markers_json = json.dumps(markers)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: {height}px;
    overflow: hidden;
    background: transparent;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  }}
  .stage {{
    position: relative;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 14px;
    background: radial-gradient(circle at 50% 48%, #FFFFFF 0%, #F1F4EF 68%, #E7EEE8 100%);
    border: 1px solid #E2E6E0;
    overflow: hidden;
  }}
  canvas {{
    width: 100%;
    height: 100%;
    display: block;
    cursor: grab;
    touch-action: none;
  }}
  canvas:active {{ cursor: grabbing; }}
  .tooltip {{
    position: absolute;
    pointer-events: none;
    background: #FFFFFF;
    border: 1px solid #CBD8CE;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 11.5px;
    color: #252824;
    box-shadow: 0 6px 18px rgba(37, 40, 36, 0.12);
    opacity: 0;
    transform: translate(-50%, -120%);
    transition: opacity 0.16s ease;
    white-space: nowrap;
    z-index: 5;
  }}
  .tooltip strong {{ font-weight: 600; color: #285C45; display: block; }}
  .tooltip span {{ font-size: 10.5px; color: #777C76; }}
  .hint {{
    position: absolute;
    bottom: 10px;
    right: 12px;
    font-size: 10.5px;
    color: #777C76;
    background: rgba(255,255,255,0.82);
    border: 1px solid #E8EAE6;
    border-radius: 999px;
    padding: 2px 9px;
    pointer-events: none;
  }}
  .badge {{
    position: absolute;
    top: 10px;
    left: 12px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 10.5px;
    font-weight: 500;
    color: #285C45;
    background: rgba(255,255,255,0.86);
    border: 1px solid #CBD8CE;
    border-radius: 999px;
    padding: 3px 9px;
    pointer-events: none;
  }}
  .dot {{
    width: 6px; height: 6px; border-radius: 50%; background: #C77B5B;
  }}
  .fallback-svg {{ display: none; width: 220px; height: 220px; }}
</style>
</head>
<body>
<div class="stage" id="globeStage">
  <canvas id="globeCanvas" aria-label="Interactive 3D globe showing RoamWise featured destinations and travel routes"></canvas>
  <svg class="fallback-svg" id="fallbackSvg" viewBox="0 0 200 200" aria-hidden="true">
    <circle cx="100" cy="100" r="82" fill="#F8F9F6" stroke="#CBD8CE" stroke-width="1.5"/>
    <ellipse cx="100" cy="100" rx="40" ry="82" fill="none" stroke="#DCE4DD" stroke-width="1"/>
    <line x1="18" y1="100" x2="182" y2="100" stroke="#DCE4DD" stroke-width="1"/>
    <path d="M52 78 Q100 32 148 92" fill="none" stroke="#285C45" stroke-width="1.6" stroke-dasharray="4 3"/>
    <circle cx="52" cy="78" r="4" fill="#C77B5B"/>
    <circle cx="148" cy="92" r="4" fill="#285C45"/>
  </svg>
  <div class="badge"><span class="dot"></span>Global route explorer</div>
  <div class="hint">Drag to rotate</div>
  <div class="tooltip" id="tooltip"></div>
</div>
<script>
(function() {{
  const canvas = document.getElementById('globeCanvas');
  const stage = document.getElementById('globeStage');
  const tooltip = document.getElementById('tooltip');
  const ctx = canvas.getContext && canvas.getContext('2d');
  if (!ctx) {{
    canvas.style.display = 'none';
    document.getElementById('fallbackSvg').style.display = 'block';
    return;
  }}

  const reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const destinations = {markers_json};

  // Curated simplified continent outlines [lat, lon]
  const LAND = [
    // North America
    [[70,-162],[72,-140],[68,-115],[63,-95],[58,-78],[51,-60],[44,-66],[40,-74],[35,-76],[26,-80],[29,-85],[29,-94],[21,-97],[18,-88],[14,-84],[9,-79],[11,-86],[16,-95],[22,-106],[29,-113],[34,-118],[42,-124],[49,-125],[57,-135],[61,-150],[56,-160],[63,-165]],
    // Greenland
    [[60,-44],[66,-53],[74,-56],[81,-48],[81,-22],[74,-19],[68,-26],[62,-39]],
    // South America
    [[11,-74],[10,-62],[4,-52],[-4,-35],[-13,-39],[-23,-43],[-34,-54],[-42,-65],[-52,-68],[-54,-73],[-44,-74],[-30,-71],[-18,-71],[-5,-81],[4,-77]],
    // Europe
    [[36,-9],[43,-9],[48,-5],[51,2],[55,8],[59,10],[64,11],[70,22],[69,32],[61,30],[54,28],[46,30],[44,24],[40,24],[38,16],[44,12],[43,6],[37,-2]],
    // UK & Ireland
    [[50,-5],[53,-3],[58,-5],[58,-2],[53,1],[51,1]],
    // Iceland
    [[64,-23],[66,-22],[66,-14],[64,-15]],
    // Africa
    [[35,-6],[37,10],[32,16],[31,32],[22,37],[12,43],[10,50],[1,41],[-10,40],[-24,35],[-34,26],[-34,18],[-24,14],[-12,13],[-2,9],[5,3],[6,-11],[15,-17],[26,-14]],
    // Madagascar
    [[-13,49],[-18,49],[-25,47],[-24,44],[-16,45]],
    // Asia
    [[41,28],[45,38],[54,48],[64,55],[70,75],[73,108],[70,140],[66,170],[59,162],[52,141],[43,132],[35,129],[38,121],[30,122],[21,110],[10,105],[1,103],[8,98],[21,90],[14,80],[8,77],[22,69],[26,62],[25,52],[13,44],[26,35],[36,36]],
    // India detail refinement already in Asia; add Sri Lanka
    [[9,80],[6,81],[6,80]],
    // Japan
    [[32,130],[35,134],[38,139],[43,145],[44,141],[39,141],[35,140],[33,135]],
    // Indonesia / Java-Sumatra-Bali band
    [[5,95],[-1,101],[-6,106],[-8,115],[-8,118],[-6,114],[0,109]],
    // Australia
    [[-12,131],[-12,142],[-20,148],[-28,153],[-37,149],[-38,140],[-34,132],[-33,115],[-22,114],[-15,124]]
  ];

  // Great-circle travel arcs (indices into destinations)
  const ROUTE_PAIRS = [
    [1, 5], // Lisbon -> Reykjavik
    [1, 3], // Lisbon -> Jaipur
    [3, 0], // Jaipur -> Kyoto
    [0, 2], // Kyoto -> Bali
    [1, 4], // Lisbon -> Oaxaca
    [4, 5], // Oaxaca -> Reykjavik
  ].filter(p => p[0] < destinations.length && p[1] < destinations.length);

  // Subtle ambient particles
  const particles = Array.from({{ length: 22 }}, (_, i) => ({{
    x: (i * 47 % 100) / 100,
    y: (i * 73 % 100) / 100,
    r: 1 + (i % 3) * 0.55,
    vx: (Math.sin(i * 1.9) * 0.00018),
    vy: (Math.cos(i * 1.3) * 0.00014),
    a: 0.14 + (i % 4) * 0.05
  }}));

  let width = 400, height = {height}, dpr = 1;
  let rotLon = -24 * Math.PI / 180;
  let rotLat = 22 * Math.PI / 180;
  let velLon = 0.0022;
  let dragging = false, lastX = 0, lastY = 0;
  let pointerX = -999, pointerY = -999;
  let visible = true;
  let rafId = null;
  let t = 0;

  function resize() {{
    const rect = stage.getBoundingClientRect();
    width = Math.max(240, rect.width);
    height = Math.max(220, rect.height);
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }}
  resize();
  window.addEventListener('resize', resize);

  const DEG = Math.PI / 180;
  function toVec(lat, lon) {{
    const phi = lat * DEG, lam = lon * DEG;
    return [
      Math.cos(phi) * Math.cos(lam),
      Math.sin(phi),
      Math.cos(phi) * Math.sin(lam)
    ];
  }}

  function project(lat, lon, cx, cy, R, altitude = 1) {{
    const phi = lat * DEG;
    const lam = lon * DEG - rotLon;
    const sinP = Math.sin(phi), cosP = Math.cos(phi);
    const sinL = Math.sin(lam), cosL = Math.cos(lam);
    const sinR = Math.sin(rotLat), cosR = Math.cos(rotLat);
    const z = sinR * sinP + cosR * cosP * cosL;
    const x = cosP * sinL;
    const y = cosR * sinP - sinR * cosP * cosL;
    return {{ x: cx + x * R * altitude, y: cy - y * R * altitude, z }};
  }}

  function slerp(v1, v2, f) {{
    const dot = Math.max(-1, Math.min(1, v1[0]*v2[0] + v1[1]*v2[1] + v1[2]*v2[2]));
    const omega = Math.acos(dot);
    if (omega < 0.0001) return v1;
    const s = Math.sin(omega);
    const a = Math.sin((1 - f) * omega) / s;
    const b = Math.sin(f * omega) / s;
    const x = a*v1[0] + b*v2[0], y = a*v1[1] + b*v2[1], z = a*v1[2] + b*v2[2];
    const lat = Math.asin(Math.max(-1, Math.min(1, y))) / DEG;
    const lon = Math.atan2(z, x) / DEG;
    return [lat, lon];
  }}

  function drawPlane(x, y, angle, alpha) {{
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    ctx.globalAlpha = alpha;
    ctx.fillStyle = '#285C45';
    ctx.beginPath();
    ctx.moveTo(6.5, 0);
    ctx.lineTo(-4.5, -4.4);
    ctx.lineTo(-2.2, 0);
    ctx.lineTo(-4.5, 4.4);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }}

  function draw() {{
    ctx.clearRect(0, 0, width, height);
    const cx = width * 0.5;
    const cy = height * 0.5;
    const R = Math.min(width, height) * 0.39;

    // Soft floating ambient particles
    for (const p of particles) {{
      if (!reducedMotion) {{
        p.x = (p.x + p.vx + 1) % 1;
        p.y = (p.y + p.vy + 1) % 1;
      }}
      ctx.beginPath();
      ctx.arc(p.x * width, p.y * height, p.r, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(40, 92, 69, ${{p.a}})`;
      ctx.fill();
    }}

    // Soft outer orbital halo
    ctx.beginPath();
    ctx.arc(cx, cy, R * 1.12, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(40, 92, 69, 0.08)';
    ctx.lineWidth = 1;
    ctx.stroke();

    // Globe sphere fill (soft editorial alabaster-sage shading)
    const sphereGrad = ctx.createRadialGradient(cx - R * 0.32, cy - R * 0.32, R * 0.12, cx, cy, R);
    sphereGrad.addColorStop(0, '#FFFFFF');
    sphereGrad.addColorStop(0.68, '#F2F5F0');
    sphereGrad.addColorStop(1, '#DCE5DE');
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.fillStyle = sphereGrad;
    ctx.fill();
    ctx.strokeStyle = '#C7D3C9';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    // Clip graticule and continents to sphere
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, R - 0.5, 0, Math.PI * 2);
    ctx.clip();

    // Graticule lines
    ctx.strokeStyle = 'rgba(40, 92, 69, 0.09)';
    ctx.lineWidth = 0.7;
    for (let lat = -60; lat <= 60; lat += 30) {{
      ctx.beginPath();
      let started = false;
      for (let lon = -180; lon <= 180; lon += 6) {{
        const pt = project(lat, lon, cx, cy, R);
        if (pt.z > 0) {{
          if (!started) {{ ctx.moveTo(pt.x, pt.y); started = true; }}
          else ctx.lineTo(pt.x, pt.y);
        }} else started = false;
      }}
      ctx.stroke();
    }}
    for (let lon = -180; lon < 180; lon += 30) {{
      ctx.beginPath();
      let started = false;
      for (let lat = -84; lat <= 84; lat += 6) {{
        const pt = project(lat, lon, cx, cy, R);
        if (pt.z > 0) {{
          if (!started) {{ ctx.moveTo(pt.x, pt.y); started = true; }}
          else ctx.lineTo(pt.x, pt.y);
        }} else started = false;
      }}
      ctx.stroke();
    }}

    // Continents
    ctx.fillStyle = '#C4D4C8';
    ctx.strokeStyle = 'rgba(40, 92, 69, 0.34)';
    ctx.lineWidth = 0.85;
    for (const poly of LAND) {{
      ctx.beginPath();
      let any = false;
      let started = false;
      for (let i = 0; i <= poly.length; i++) {{
        const pair = poly[i % poly.length];
        const pt = project(pair[0], pair[1], cx, cy, R);
        if (pt.z > -0.08) {{
          any = true;
          if (!started) {{ ctx.moveTo(pt.x, pt.y); started = true; }}
          else ctx.lineTo(pt.x, pt.y);
        }} else started = false;
      }}
      if (any) {{
        ctx.fill();
        ctx.stroke();
      }}
    }}
    ctx.restore();

    // Curved great-circle routes + moving aircraft
    ROUTE_PAIRS.forEach((pair, idx) => {{
      const d1 = destinations[pair[0]];
      const d2 = destinations[pair[1]];
      const v1 = toVec(d1.lat, d1.lon);
      const v2 = toVec(d2.lat, d2.lon);
      const steps = 28;
      ctx.beginPath();
      let started = false;
      for (let s = 0; s <= steps; s++) {{
        const f = s / steps;
        const ll = slerp(v1, v2, f);
        const arcLift = 1 + Math.sin(Math.PI * f) * 0.14;
        const pt = project(ll[0], ll[1], cx, cy, R, arcLift);
        if (pt.z > 0.02) {{
          if (!started) {{ ctx.moveTo(pt.x, pt.y); started = true; }}
          else ctx.lineTo(pt.x, pt.y);
        }} else started = false;
      }}
      ctx.strokeStyle = idx % 2 === 0 ? 'rgba(40, 92, 69, 0.42)' : 'rgba(199, 123, 91, 0.48)';
      ctx.lineWidth = 1.25;
      ctx.setLineDash([4, 4]);
      ctx.lineDashOffset = reducedMotion ? 0 : -t * 16;
      ctx.stroke();
      ctx.setLineDash([]);

      // Animated aircraft gliding along arc
      if (!reducedMotion) {{
        const f = ((t * 0.16) + idx * 0.21) % 1;
        const f2 = Math.min(1, f + 0.025);
        const ll1 = slerp(v1, v2, f);
        const ll2 = slerp(v1, v2, f2);
        const p1 = project(ll1[0], ll1[1], cx, cy, R, 1 + Math.sin(Math.PI * f) * 0.14);
        const p2 = project(ll2[0], ll2[1], cx, cy, R, 1 + Math.sin(Math.PI * f2) * 0.14);
        if (p1.z > 0.08 && p2.z > 0.06) {{
          const ang = Math.atan2(p2.y - p1.y, p2.x - p1.x);
          drawPlane(p1.x, p1.y, ang, Math.min(1, p1.z * 2));
        }}
      }}
    }});

    // Destination markers + hover hit testing
    let hovered = null;
    for (let i = 0; i < destinations.length; i++) {{
      const d = destinations[i];
      const pt = project(d.lat, d.lon, cx, cy, R);
      if (pt.z <= 0.04) continue;
      const pulse = reducedMotion ? 0.4 : (Math.sin(t * 2.6 + i * 1.1) * 0.5 + 0.5);
      const isTerracotta = i % 2 === 1;
      const color = isTerracotta ? '#C77B5B' : '#285C45';

      // Soft pulsing ring
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, 4.5 + pulse * 5.2, 0, Math.PI * 2);
      ctx.strokeStyle = isTerracotta ? `rgba(199,123,91,${{0.45 * (1 - pulse)}})` : `rgba(40,92,69,${{0.45 * (1 - pulse)}})`;
      ctx.lineWidth = 1.25;
      ctx.stroke();

      // Core dot
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, 3.8, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 1.4;
      ctx.stroke();

      // Compact city label
      const shortName = d.name.split(',')[0];
      ctx.font = '600 10px Inter, sans-serif';
      ctx.fillStyle = '#252824';
      ctx.fillText(shortName, pt.x + 7, pt.y + 3);

      const dx = pointerX - pt.x, dy = pointerY - pt.y;
      if (dx * dx + dy * dy < 196) hovered = {{ d, x: pt.x, y: pt.y }};
    }}

    if (hovered) {{
      tooltip.innerHTML = `<strong>${{hovered.d.name}}</strong><span>${{hovered.d.region}} &middot; ~$${{hovered.d.daily}}/day est.</span>`;
      tooltip.style.left = `${{hovered.x}}px`;
      tooltip.style.top = `${{hovered.y}}px`;
      tooltip.style.opacity = '1';
    }} else {{
      tooltip.style.opacity = '0';
    }}
  }}

  function tick() {{
    if (!visible) {{ rafId = null; return; }}
    t += 0.016;
    if (!dragging && !reducedMotion) {{
      rotLon += velLon;
      velLon += (0.0020 - velLon) * 0.04;
    }}
    draw();
    if (!reducedMotion) rafId = requestAnimationFrame(tick);
  }}

  // Drag interactions
  canvas.addEventListener('pointerdown', (e) => {{
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    canvas.setPointerCapture && canvas.setPointerCapture(e.pointerId);
  }});
  canvas.addEventListener('pointermove', (e) => {{
    const rect = canvas.getBoundingClientRect();
    pointerX = e.clientX - rect.left;
    pointerY = e.clientY - rect.top;
    if (dragging) {{
      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      rotLon -= dx * 0.0075;
      rotLat = Math.max(-1.0, Math.min(1.0, rotLat + dy * 0.0065));
      velLon = -dx * 0.0018;
      lastX = e.clientX;
      lastY = e.clientY;
      if (reducedMotion) draw();
    }}
  }});
  window.addEventListener('pointerup', () => {{ dragging = false; }});
  canvas.addEventListener('pointerleave', () => {{ pointerX = -999; pointerY = -999; }});

  // Pause rendering when off-screen
  if ('IntersectionObserver' in window) {{
    const io = new IntersectionObserver((entries) => {{
      visible = entries[0].isIntersecting;
      if (visible && !rafId && !reducedMotion) tick();
    }}, {{ threshold: 0.05 }});
    io.observe(stage);
  }}

  draw();
  if (!reducedMotion) tick();
}})();
</script>
</body>
</html>"""


def build_editorial_hero_html(
    destinations: list[dict[str, Any]],
    vignettes: list[dict[str, str]] | None = None,
    height: int = 510,
) -> str:
    """Cinematic luxury editorial hero with oversized ROAMWISE serif masthead,
    floating 3D sculptural Earth diorama (Canvas + clouds + shadow + gliding aircraft),
    subtle photo vignettes, and mouse-driven parallax.
    """
    markers = [
        {
            "name": d["name"],
            "lat": float(d["lat"]),
            "lon": float(d["lon"]),
            "region": d.get("region", ""),
            "daily": int(d.get("typical_daily_usd", 100)),
        }
        for d in destinations
    ]
    markers_json = json.dumps(markers)
    vig = vignettes or []
    vig_left = vig[0] if len(vig) > 0 else None
    vig_right = vig[1] if len(vig) > 1 else None
    vig_left_html = (
        f'<div class="vig vig-left" data-depth="18">'
        f'<img src="{vig_left["src"]}" alt="{_esc(vig_left["label"])}"/>'
        f'<span>{_esc(vig_left["label"])}</span></div>'
        if vig_left else ""
    )
    vig_right_html = (
        f'<div class="vig vig-right" data-depth="22">'
        f'<img src="{vig_right["src"]}" alt="{_esc(vig_right["label"])}"/>'
        f'<span>{_esc(vig_right["label"])}</span></div>'
        if vig_right else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%; height: {height}px; overflow: hidden;
    background: #F8F7F0;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #252820;
  }}
  .hero {{
    position: relative;
    width: 100%; height: 100%;
    background:
      radial-gradient(circle at 50% 48%, #FFFFFF 0%, #F8F7F0 58%, #EFECE1 100%);
    border: 1px solid #E5E3D9;
    border-radius: 14px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    padding: 28px 28px 24px 28px;
  }}
  .masthead {{
    position: relative;
    z-index: 2;
    text-align: center;
    animation: fadeDown 800ms cubic-bezier(0.22,1,0.36,1) both;
  }}
  .eyebrow {{
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 10.5px; font-weight: 500;
    letter-spacing: 0.22em; text-transform: uppercase;
    color: #B89B6A;
    margin-bottom: 6px;
  }}
  .wordmark {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: clamp(3rem, 8.6vw, 6.4rem);
    font-weight: 400;
    letter-spacing: 0.2em;
    line-height: 0.94;
    color: #234B3A;
    padding-left: 0.2em;
  }}
  .world-stage {{
    position: absolute;
    inset: 0;
    z-index: 3;
    pointer-events: auto;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  canvas {{
    width: 100%; height: 100%;
    display: block;
    cursor: grab;
    touch-action: none;
  }}
  canvas:active {{ cursor: grabbing; }}
  .vig {{
    position: absolute;
    z-index: 4;
    background: #FFFFFF;
    padding: 6px 6px 20px 6px;
    border: 1px solid #E5E3D9;
    border-radius: 6px;
    box-shadow: 0 18px 40px rgba(35, 75, 58, 0.11);
    transition: transform 280ms cubic-bezier(0.22,1,0.36,1);
    pointer-events: none;
  }}
  .vig img {{
    width: 122px; height: 84px; object-fit: cover; display: block; border-radius: 3px;
  }}
  .vig span {{
    position: absolute; bottom: 4px; left: 8px;
    font-size: 9.5px; letter-spacing: 0.12em; text-transform: uppercase;
    color: #5E635A; font-weight: 500;
  }}
  .vig-left {{ left: 4.5%; bottom: 26%; animation: floatA 9s ease-in-out infinite; }}
  .vig-right {{ right: 4.5%; top: 31%; animation: floatB 10.5s ease-in-out infinite; }}
  .cloud {{
    position: absolute; z-index: 3; pointer-events: none;
    background: radial-gradient(ellipse at center, rgba(255,255,255,0.88) 0%, rgba(255,255,255,0) 70%);
    border-radius: 999px;
    filter: blur(8px);
  }}
  .cloud-1 {{ width: 220px; height: 48px; top: 36%; left: 18%; animation: drift1 18s ease-in-out infinite; opacity: 0.65; }}
  .cloud-2 {{ width: 200px; height: 44px; bottom: 32%; right: 16%; animation: drift2 22s ease-in-out infinite; opacity: 0.58; }}
  .bottom-bar {{
    position: relative;
    z-index: 5;
    width: 100%;
    max-width: 820px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 16px;
    pointer-events: none;
    animation: fadeUp 900ms cubic-bezier(0.22,1,0.36,1) 120ms both;
  }}
  .headline {{
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: clamp(1.35rem, 2.5vw, 1.95rem);
    font-weight: 500;
    color: #252820;
    line-height: 1.12;
  }}
  .subline {{
    font-size: 13px;
    font-weight: 400;
    color: #5E635A;
    margin-top: 3px;
  }}
  .drag-hint {{
    font-size: 10.5px; letter-spacing: 0.14em; text-transform: uppercase;
    color: #848980;
    border-top: 1px solid #D0CEC2;
    padding-top: 5px;
    white-space: nowrap;
  }}
  .tooltip {{
    position: absolute; z-index: 8; pointer-events: none;
    background: #FFFFFF; border: 1px solid #C7D3C3; border-radius: 7px;
    padding: 5px 10px; font-size: 11px; color: #252820;
    box-shadow: 0 8px 20px rgba(35,75,58,0.12);
    opacity: 0; transform: translate(-50%, -125%);
    transition: opacity 160ms ease; white-space: nowrap;
  }}
  .tooltip strong {{ display: block; color: #234B3A; font-weight: 600; }}
  .tooltip span {{ font-size: 10px; color: #5E635A; }}
  @keyframes fadeDown {{ from {{ opacity: 0; transform: translateY(-10px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes floatA {{ 0%,100% {{ margin-top: 0; }} 50% {{ margin-top: -10px; }} }}
  @keyframes floatB {{ 0%,100% {{ margin-top: 0; }} 50% {{ margin-top: 10px; }} }}
  @keyframes drift1 {{ 0%,100% {{ transform: translateX(0); }} 50% {{ transform: translateX(34px); }} }}
  @keyframes drift2 {{ 0%,100% {{ transform: translateX(0); }} 50% {{ transform: translateX(-30px); }} }}
  @media (max-width: 760px) {{
    .vig {{ display: none; }}
    .bottom-bar {{ flex-direction: column; align-items: center; text-align: center; }}
    .drag-hint {{ border-top: none; padding-top: 0; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    .vig, .cloud, .masthead, .bottom-bar {{ animation: none !important; }}
  }}
</style>
</head>
<body>
<div class="hero" id="heroStage">
  <div class="masthead">
    <div class="eyebrow">Atelier of Intelligent Travel</div>
    <div class="wordmark">ROAMWISE</div>
  </div>
  <div class="cloud cloud-1"></div>
  <div class="cloud cloud-2"></div>
  <div class="world-stage">
    <canvas id="worldCanvas" aria-label="Interactive floating miniature 3D Earth with travel routes"></canvas>
  </div>
  {vig_left_html}
  {vig_right_html}
  <div class="bottom-bar">
    <div>
      <div class="headline">Discover the world. Thoughtfully.</div>
      <div class="subline">Your journeys, intelligently imagined.</div>
    </div>
    <div class="drag-hint">Drag globe to explore</div>
  </div>
  <div class="tooltip" id="tip"></div>
</div>
<script>
(function() {{
  const canvas = document.getElementById('worldCanvas');
  const stage = document.getElementById('heroStage');
  const tip = document.getElementById('tip');
  const ctx = canvas.getContext && canvas.getContext('2d');
  if (!ctx) return;

  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const destinations = {markers_json};

  const LAND = [
    [[70,-162],[72,-140],[68,-115],[63,-95],[58,-78],[51,-60],[44,-66],[40,-74],[35,-76],[26,-80],[29,-85],[29,-94],[21,-97],[18,-88],[14,-84],[9,-79],[11,-86],[16,-95],[22,-106],[29,-113],[34,-118],[42,-124],[49,-125],[57,-135],[61,-150],[56,-160],[63,-165]],
    [[60,-44],[66,-53],[74,-56],[81,-48],[81,-22],[74,-19],[68,-26],[62,-39]],
    [[11,-74],[10,-62],[4,-52],[-4,-35],[-13,-39],[-23,-43],[-34,-54],[-42,-65],[-52,-68],[-54,-73],[-44,-74],[-30,-71],[-18,-71],[-5,-81],[4,-77]],
    [[36,-9],[43,-9],[48,-5],[51,2],[55,8],[59,10],[64,11],[70,22],[69,32],[61,30],[54,28],[46,30],[44,24],[40,24],[38,16],[44,12],[43,6],[37,-2]],
    [[50,-5],[53,-3],[58,-5],[58,-2],[53,1],[51,1]],
    [[64,-23],[66,-22],[66,-14],[64,-15]],
    [[35,-6],[37,10],[32,16],[31,32],[22,37],[12,43],[10,50],[1,41],[-10,40],[-24,35],[-34,26],[-34,18],[-24,14],[-12,13],[-2,9],[5,3],[6,-11],[15,-17],[26,-14]],
    [[-13,49],[-18,49],[-25,47],[-24,44],[-16,45]],
    [[41,28],[45,38],[54,48],[64,55],[70,75],[73,108],[70,140],[66,170],[59,162],[52,141],[43,132],[35,129],[38,121],[30,122],[21,110],[10,105],[1,103],[8,98],[21,90],[14,80],[8,77],[22,69],[26,62],[25,52],[13,44],[26,35],[36,36]],
    [[32,130],[35,134],[38,139],[43,145],[44,141],[39,141],[35,140],[33,135]],
    [[5,95],[-1,101],[-6,106],[-8,115],[-8,118],[-6,114],[0,109]],
    [[-12,131],[-12,142],[-20,148],[-28,153],[-37,149],[-38,140],[-34,132],[-33,115],[-22,114],[-15,124]]
  ];
  const ROUTES = [[1,5],[1,3],[3,0],[0,2],[1,4],[4,5]].filter(p => p[0]<destinations.length && p[1]<destinations.length);
  const particles = Array.from({{ length: 28 }}, (_, i) => ({{
    x: ((i * 53) % 100) / 100,
    y: ((i * 71) % 100) / 100,
    r: 1.1 + (i % 3) * 0.7,
    c: i % 3 === 0 ? '184,155,106' : (i % 3 === 1 ? '35,75,58' : '255,255,255'),
    a: i % 3 === 2 ? 0.85 : 0.28,
    vx: Math.sin(i * 1.7) * 0.00016,
    vy: Math.cos(i * 1.1) * 0.00015
  }}));

  let W = 900, H = {height}, dpr = 1;
  let rotLon = -20 * Math.PI / 180, rotLat = 20 * Math.PI / 180, velLon = 0.0018;
  let dragging = false, lx = 0, ly = 0, px = -999, py = -999;
  let mx = 0, my = 0; // parallax normalized
  let visible = true, t = 0, raf = null;

  function resize() {{
    const r = stage.getBoundingClientRect();
    W = Math.max(260, r.width); H = Math.max(300, r.height);
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }}
  resize(); window.addEventListener('resize', resize);

  const DEG = Math.PI / 180;
  function toVec(lat, lon) {{
    const p = lat * DEG, l = lon * DEG;
    return [Math.cos(p)*Math.cos(l), Math.sin(p), Math.cos(p)*Math.sin(l)];
  }}
  function slerp(a, b, f) {{
    const dot = Math.max(-1, Math.min(1, a[0]*b[0]+a[1]*b[1]+a[2]*b[2]));
    const w = Math.acos(dot); if (w < 1e-4) return [0,0];
    const s = Math.sin(w), ka = Math.sin((1-f)*w)/s, kb = Math.sin(f*w)/s;
    const x = ka*a[0]+kb*b[0], y = ka*a[1]+kb*b[1], z = ka*a[2]+kb*b[2];
    return [Math.asin(Math.max(-1,Math.min(1,y)))/DEG, Math.atan2(z,x)/DEG];
  }}
  function proj(lat, lon, cx, cy, R, alt=1) {{
    const p = lat*DEG, l = lon*DEG - rotLon;
    const sp = Math.sin(p), cp = Math.cos(p), sl = Math.sin(l), cl = Math.cos(l);
    const sr = Math.sin(rotLat), cr = Math.cos(rotLat);
    return {{ x: cx + cp*sl*R*alt, y: cy - (cr*sp - sr*cp*cl)*R*alt, z: sr*sp + cr*cp*cl }};
  }}
  function plane(x, y, ang, a) {{
    ctx.save(); ctx.translate(x,y); ctx.rotate(ang); ctx.globalAlpha = a;
    ctx.fillStyle = '#234B3A';
    ctx.beginPath(); ctx.moveTo(7,0); ctx.lineTo(-5,-4.5); ctx.lineTo(-2.5,0); ctx.lineTo(-5,4.5); ctx.closePath();
    ctx.fill(); ctx.restore();
  }}

  function draw() {{
    ctx.clearRect(0, 0, W, H);
    const bob = reduced ? 0 : Math.sin(t * 0.9) * 6;
    const cx = W * 0.5 + mx * 6;
    const cy = H * 0.55 + bob + my * 4;
    const R = Math.min(W * 0.25, H * 0.30);

    // Ambient particles
    for (const p of particles) {{
      if (!reduced) {{ p.x = (p.x + p.vx + 1) % 1; p.y = (p.y + p.vy + 1) % 1; }}
      ctx.beginPath(); ctx.arc(p.x*W, p.y*H, p.r, 0, Math.PI*2);
      ctx.fillStyle = `rgba(${{p.c}},${{p.a}})`; ctx.fill();
    }}

    // Soft floating ground shadow below miniature world
    const shGrad = ctx.createRadialGradient(cx, H*0.87, R*0.05, cx, H*0.87, R*0.82);
    shGrad.addColorStop(0, 'rgba(35, 75, 58, 0.14)');
    shGrad.addColorStop(1, 'rgba(35, 75, 58, 0)');
    ctx.save(); ctx.translate(0, 0); ctx.scale(1, 0.22);
    ctx.beginPath(); ctx.arc(cx, (H*0.87)/0.22, R*0.82, 0, Math.PI*2);
    ctx.fillStyle = 'rgba(35, 75, 58, 0.09)'; ctx.fill(); ctx.restore();

    // Champagne gold orbital ring
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.18);
    ctx.beginPath(); ctx.ellipse(0, 0, R*1.32, R*0.36, 0, 0, Math.PI*2);
    ctx.strokeStyle = 'rgba(184, 155, 106, 0.42)'; ctx.lineWidth = 1.1; ctx.stroke();
    ctx.restore();

    // Sculptural 3D sphere body
    const g = ctx.createRadialGradient(cx - R*0.35, cy - R*0.38, R*0.08, cx, cy, R);
    g.addColorStop(0, '#FFFFFF');
    g.addColorStop(0.55, '#F0F4EE');
    g.addColorStop(0.88, '#D7E2D8');
    g.addColorStop(1, '#B8C8BA');
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI*2);
    ctx.fillStyle = g; ctx.fill();
    ctx.strokeStyle = 'rgba(35, 75, 58, 0.22)'; ctx.lineWidth = 1.1; ctx.stroke();

    // Clip graticule + continents
    ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R-0.5, 0, Math.PI*2); ctx.clip();
    ctx.strokeStyle = 'rgba(35, 75, 58, 0.08)'; ctx.lineWidth = 0.7;
    for (let lat=-60; lat<=60; lat+=30) {{
      ctx.beginPath(); let s=false;
      for (let lon=-180; lon<=180; lon+=6) {{
        const pt = proj(lat, lon, cx, cy, R);
        if (pt.z>0) {{ if (!s) {{ ctx.moveTo(pt.x,pt.y); s=true; }} else ctx.lineTo(pt.x,pt.y); }} else s=false;
      }} ctx.stroke();
    }}
    ctx.fillStyle = '#9DB39F';
    ctx.strokeStyle = 'rgba(35, 75, 58, 0.36)'; ctx.lineWidth = 0.8;
    for (const poly of LAND) {{
      ctx.beginPath(); let any=false, s=false;
      for (let i=0; i<=poly.length; i++) {{
        const pr = poly[i%poly.length];
        const pt = proj(pr[0], pr[1], cx, cy, R);
        if (pt.z>-0.08) {{ any=true; if (!s) {{ ctx.moveTo(pt.x,pt.y); s=true; }} else ctx.lineTo(pt.x,pt.y); }} else s=false;
      }}
      if (any) {{ ctx.fill(); ctx.stroke(); }}
    }}
    // Soft atmospheric rim highlight
    const rim = ctx.createRadialGradient(cx, cy, R*0.72, cx, cy, R);
    rim.addColorStop(0, 'rgba(255,255,255,0)');
    rim.addColorStop(1, 'rgba(255,255,255,0.48)');
    ctx.fillStyle = rim; ctx.fillRect(cx-R, cy-R, R*2, R*2);
    ctx.restore();

    // Geodesic curved travel routes & gliding aircraft
    ROUTES.forEach((pair, idx) => {{
      const d1 = destinations[pair[0]], d2 = destinations[pair[1]];
      const v1 = toVec(d1.lat, d1.lon), v2 = toVec(d2.lat, d2.lon);
      ctx.beginPath(); let s=false;
      for (let k=0; k<=28; k++) {{
        const f = k/28, ll = slerp(v1, v2, f);
        const pt = proj(ll[0], ll[1], cx, cy, R, 1 + Math.sin(Math.PI*f)*0.17);
        if (pt.z>0.02) {{ if (!s) {{ ctx.moveTo(pt.x,pt.y); s=true; }} else ctx.lineTo(pt.x,pt.y); }} else s=false;
      }}
      ctx.strokeStyle = idx%2===0 ? 'rgba(35,75,58,0.46)' : 'rgba(184,155,106,0.62)';
      ctx.lineWidth = 1.2; ctx.setLineDash([4,4]);
      ctx.lineDashOffset = reduced ? 0 : -t*15; ctx.stroke(); ctx.setLineDash([]);
      if (!reduced) {{
        const f = ((t*0.14) + idx*0.19) % 1;
        const ll1 = slerp(v1, v2, f), ll2 = slerp(v1, v2, Math.min(1, f+0.025));
        const p1 = proj(ll1[0], ll1[1], cx, cy, R, 1 + Math.sin(Math.PI*f)*0.17);
        const p2 = proj(ll2[0], ll2[1], cx, cy, R, 1 + Math.sin(Math.PI*Math.min(1,f+0.025))*0.17);
        if (p1.z>0.06 && p2.z>0.04) plane(p1.x, p1.y, Math.atan2(p2.y-p1.y, p2.x-p1.x), Math.min(1, p1.z*2));
      }}
    }});

    // Pulsing beacons
    let hov = null;
    destinations.forEach((d, i) => {{
      const pt = proj(d.lat, d.lon, cx, cy, R);
      if (pt.z <= 0.04) return;
      const pulse = reduced ? 0.35 : (Math.sin(t*2.4 + i*1.1)*0.5 + 0.5);
      const col = i%2===1 ? '#B89B6A' : '#234B3A';
      ctx.beginPath(); ctx.arc(pt.x, pt.y, 4 + pulse*5.5, 0, Math.PI*2);
      ctx.strokeStyle = i%2===1 ? `rgba(184,155,106,${{0.5*(1-pulse)}})` : `rgba(35,75,58,${{0.48*(1-pulse)}})`;
      ctx.lineWidth = 1.25; ctx.stroke();
      ctx.beginPath(); ctx.arc(pt.x, pt.y, 3.6, 0, Math.PI*2);
      ctx.fillStyle = col; ctx.fill(); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 1.3; ctx.stroke();
      ctx.font = '500 10px Inter, sans-serif'; ctx.fillStyle = '#252820';
      ctx.fillText(d.name.split(',')[0], pt.x+7, pt.y+3);
      if ((px-pt.x)**2 + (py-pt.y)**2 < 210) hov = {{ d, x: pt.x, y: pt.y }};
    }});
    if (hov) {{
      tip.innerHTML = `<strong>${{hov.d.name}}</strong><span>${{hov.d.region}} &middot; ~$${{hov.d.daily}}/day est.</span>`;
      tip.style.left = `${{hov.x}}px`; tip.style.top = `${{hov.y}}px`; tip.style.opacity = '1';
    }} else tip.style.opacity = '0';

    // Parallax on photo vignettes
    if (!reduced) {{
      document.querySelectorAll('.vig').forEach(el => {{
        const depth = parseFloat(el.dataset.depth || '16');
        el.style.transform = `translate3d(${{mx*depth}}px, ${{my*depth*0.6}}px, 0)`;
      }});
    }}
  }}

  function tick() {{
    if (!visible) {{ raf = null; return; }}
    t += 0.016;
    if (!dragging && !reduced) {{
      rotLon += velLon; velLon += (0.0018 - velLon) * 0.04;
    }}
    draw();
    if (!reduced) raf = requestAnimationFrame(tick);
  }}

  canvas.addEventListener('pointerdown', e => {{
    dragging = true; lx = e.clientX; ly = e.clientY;
    canvas.setPointerCapture && canvas.setPointerCapture(e.pointerId);
  }});
  stage.addEventListener('pointermove', e => {{
    const r = stage.getBoundingClientRect();
    px = e.clientX - r.left; py = e.clientY - r.top;
    mx = (px / r.width - 0.5) * 2; my = (py / r.height - 0.5) * 2;
    if (dragging) {{
      rotLon -= (e.clientX - lx) * 0.007;
      rotLat = Math.max(-1, Math.min(1, rotLat + (e.clientY - ly) * 0.006));
      velLon = -(e.clientX - lx) * 0.0016;
      lx = e.clientX; ly = e.clientY;
      if (reduced) draw();
    }}
  }});
  window.addEventListener('pointerup', () => dragging = false);
  stage.addEventListener('pointerleave', () => {{ px = -999; py = -999; mx = 0; my = 0; }});
  if ('IntersectionObserver' in window) {{
    new IntersectionObserver(es => {{
      visible = es[0].isIntersecting;
      if (visible && !raf && !reduced) tick();
    }}, {{ threshold: 0.05 }}).observe(stage);
  }}
  draw();
  if (!reduced) tick();
}})();
</script>
</body>
</html>"""


def build_agent_network_svg(
    agent_meta: list[dict[str, str]],
    trace_map: dict[str, Any],
    live_states: dict[str, str] | None = None,
) -> str:
    """Animated SVG network showing all 8 real ADK agents connected around a central infinity loop.

    Reflects ONLY real execution states passed via `trace_map` and/or `live_states`.
    """
    cx, cy = 460, 175
    positions: dict[str, tuple[int, int]] = {
        "TravelCoordinator": (460, 52),
        "TravelerProfileAgent": (190, 86),
        "DestinationResearchAgent": (118, 198),
        "ActivitiesAndFoodAgent": (225, 290),
        "SustainabilityAgent": (460, 298),
        "BudgetOptimizationAgent": (695, 290),
        "FinalItineraryAgent": (802, 198),
        "ItineraryReviewerAgent": (730, 86),
    }

    short_labels = {
        "TravelCoordinator": "Coordinator",
        "TravelerProfileAgent": "Profile",
        "DestinationResearchAgent": "Destination",
        "ActivitiesAndFoodAgent": "Activities & Food",
        "SustainabilityAgent": "Sustainability",
        "BudgetOptimizationAgent": "Budget",
        "FinalItineraryAgent": "Itinerary",
        "ItineraryReviewerAgent": "Reviewer",
    }

    edges = [
        ("TravelCoordinator", "TravelerProfileAgent"),
        ("TravelerProfileAgent", "DestinationResearchAgent"),
        ("TravelerProfileAgent", "ActivitiesAndFoodAgent"),
        ("TravelerProfileAgent", "SustainabilityAgent"),
        ("DestinationResearchAgent", "BudgetOptimizationAgent"),
        ("ActivitiesAndFoodAgent", "BudgetOptimizationAgent"),
        ("SustainabilityAgent", "BudgetOptimizationAgent"),
        ("BudgetOptimizationAgent", "FinalItineraryAgent"),
        ("FinalItineraryAgent", "ItineraryReviewerAgent"),
        ("ItineraryReviewerAgent", "TravelCoordinator"),
    ]

    def _get_state(name: str) -> str:
        if live_states and name in live_states:
            return live_states[name]
        ev = trace_map.get(name)
        if not ev:
            return "pending"
        return getattr(ev, "status", "completed") or "completed"

    edge_svg_parts: list[str] = []
    for src, dst in edges:
        x1, y1 = positions[src]
        x2, y2 = positions[dst]
        s_src = _get_state(src)
        s_dst = _get_state(dst)
        active = s_src == "running" or s_dst == "running"
        done = s_src == "completed" and s_dst == "completed"
        if active:
            cls = "rw-net-edge rw-net-edge-active"
            stroke = "#C77B5B"
        elif done:
            cls = "rw-net-edge rw-net-edge-done"
            stroke = "#285C45"
        else:
            cls = "rw-net-edge"
            stroke = "#D6DAD3"
        edge_svg_parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="1.6" class="{cls}" />'
        )

    node_svg_parts: list[str] = []
    for m in agent_meta:
        name = m["agent_name"]
        if name not in positions:
            continue
        x, y = positions[name]
        st = _get_state(name)
        ev = trace_map.get(name)
        dur = f"{ev.duration_ms} ms" if (ev and getattr(ev, "duration_ms", 0)) else ""

        if st == "completed":
            fill, border, txt, dot_fill = "#E7EEE8", "#285C45", "#1E4634", "#285C45"
            ring = ""
        elif st == "running":
            fill, border, txt, dot_fill = "#FBF3EE", "#C77B5B", "#8F4E34", "#C77B5B"
            ring = f'<rect x="{x-76}" y="{y-24}" width="152" height="48" rx="12" fill="none" stroke="#C77B5B" stroke-width="1.5" class="rw-net-pulse"/>'
        elif st == "error":
            fill, border, txt, dot_fill = "#FCEEEB", "#B94A38", "#8C3325", "#B94A38"
            ring = ""
        else:
            fill, border, txt, dot_fill = "#FFFFFF", "#D6DAD3", "#252824", "#B4B8B2"
            ring = ""

        label = short_labels.get(name, m["label"])
        sub = dur if dur else ("Running..." if st == "running" else ("Done" if st == "completed" else m["stage"]))
        node_svg_parts.append(_flatten_html(f"""
<g class="rw-net-node">
{ring}
<rect x="{x-70}" y="{y-20}" width="140" height="40" rx="9" fill="{fill}" stroke="{border}" stroke-width="1.4" />
<circle cx="{x-54}" cy="{y-2}" r="4" fill="{dot_fill}" />
<text x="{x-43}" y="{y-1}" font-family="Inter, sans-serif" font-size="11.5" font-weight="600" fill="{txt}">{_esc(label)}</text>
<text x="{x-43}" y="{y+13}" font-family="Inter, sans-serif" font-size="9.5" fill="#5E645E">{_esc(sub)}</text>
</g>
"""))

    any_running = any(_get_state(m["agent_name"]) == "running" for m in agent_meta)
    any_done = any(_get_state(m["agent_name"]) == "completed" for m in agent_meta)
    inf_color = "#B96B4B" if any_running else ("#1F4A38" if any_done else "#949993")
    dur_s = "2.2s" if any_running else "5.4s"

    return _flatten_html(f"""
<div class="rw-network-wrap">
<svg viewBox="0 0 920 345" width="100%" role="img" aria-label="RoamWise AI 8-agent orchestration network connected around a central infinity symbol">
<defs>
<radialGradient id="rwCenterBg" cx="50%" cy="50%" r="50%">
<stop offset="0%" stop-color="#E9EFEA" stop-opacity="0.95"/>
<stop offset="100%" stop-color="#F9F8F4" stop-opacity="0"/>
</radialGradient>
<filter id="rwNodeGlow" x="-30%" y="-30%" width="160%" height="160%">
<feGaussianBlur stdDeviation="2.6" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>
<circle cx="{cx}" cy="{cy}" r="118" fill="url(#rwCenterBg)" />
{''.join(edge_svg_parts)}
<g transform="translate({cx-66}, {cy-30})">
<path id="rwCoreInf" d="M66,30 C50,6 16,6 16,30 C16,54 50,54 66,30 C82,6 116,6 116,30 C116,54 82,54 66,30 Z" fill="none" stroke="#DCE3DD" stroke-width="3.2" stroke-linecap="round"/>
<path d="M66,30 C50,6 16,6 16,30 C16,54 50,54 66,30 C82,6 116,6 116,30 C116,54 82,54 66,30 Z" fill="none" stroke="{inf_color}" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="58 220" class="rw-inf-trace"/>
<circle r="4.2" fill="#B89B6A" filter="url(#rwNodeGlow)">
<animateMotion dur="{dur_s}" repeatCount="indefinite"><mpath href="#rwCoreInf"/></animateMotion>
</circle>
<rect x="-12" y="61" width="156" height="20" rx="10" fill="#FFFFFF" stroke="#E5E3D9" stroke-width="1"/>
<text x="66" y="74.5" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="#5E635A">Shared ADK session state</text>
</g>
{''.join(node_svg_parts)}
</svg>
</div>
""")


def build_agent_network_html(
    agent_meta: list[dict[str, str]],
    trace_map: dict[str, Any],
    live_states: dict[str, str] | None = None,
) -> str:
    """Complete self-contained HTML document for rendering the animated SVG network via st.iframe.

    Avoids Streamlit Markdown parsing / DOMPurify stripping of SVG elements.
    """
    inner_svg = build_agent_network_svg(agent_meta, trace_map=trace_map, live_states=live_states)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    overflow: hidden;
  }}
  .rw-network-wrap {{
    background: #FFFFFF;
    border: 1px solid #E4E6E0;
    border-radius: 12px;
    padding: 8px 12px 4px 12px;
  }}
  svg {{ display: block; width: 100%; height: auto; max-height: 344px; }}
  .rw-inf-trace {{ animation: rwDash 3.6s linear infinite; }}
  .rw-net-edge-active {{ stroke-dasharray: 6 6; animation: rwEdge 0.85s linear infinite; }}
  .rw-net-edge-done {{ stroke-dasharray: 10 4; animation: rwEdge 2.4s linear infinite; }}
  .rw-net-pulse {{ transform-box: fill-box; transform-origin: center; animation: rwPulse 1.5s ease-in-out infinite; }}
  .rw-net-node {{ transition: transform 180ms ease; }}
  .rw-net-node:hover {{ filter: drop-shadow(0 4px 10px rgba(31,74,56,0.12)); }}
  @keyframes rwDash {{ from {{ stroke-dashoffset: 278; }} to {{ stroke-dashoffset: 0; }} }}
  @keyframes rwEdge {{ from {{ stroke-dashoffset: 24; }} to {{ stroke-dashoffset: 0; }} }}
  @keyframes rwPulse {{ 0%,100% {{ opacity: 0.9; transform: scale(1); }} 50% {{ opacity: 0.25; transform: scale(1.04); }} }}
  @media (prefers-reduced-motion: reduce) {{
    .rw-inf-trace, .rw-net-edge-active, .rw-net-edge-done, .rw-net-pulse {{ animation: none !important; }}
  }}
</style>
</head>
<body>{inner_svg}</body>
</html>"""


def build_budget_counters_html(
    total_estimated: float,
    user_budget: float,
    remaining_or_over: float,
    per_person: float,
    daily_avg: float,
    utilization_pct: float,
    within_budget: bool,
    travelers: int,
    duration_days: int,
) -> str:
    """Animated numeric counters and budget utilization progress bar."""
    rem_label = "Budget remaining" if within_budget else "Over budget target"
    rem_color = "#285C45" if within_budget else "#9A563B"
    rem_sign = "" if within_budget else "-"
    rem_abs = abs(remaining_or_over)
    bar_width = max(2.0, min(100.0, utilization_pct))
    bar_color = "#285C45" if within_budget else "#C77B5B"
    trav_lbl = f"{travelers} traveller{'s' if travelers > 1 else ''}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: #252824;
  }}
  .strip {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    background: #FFFFFF;
    border: 1px solid #E8EAE6;
    border-radius: 10px;
    overflow: hidden;
  }}
  .cell {{
    padding: 15px 18px;
    border-right: 1px solid #E8EAE6;
  }}
  .cell:last-child {{ border-right: none; }}
  .label {{ font-size: 12px; font-weight: 500; color: #777C76; margin-bottom: 4px; }}
  .val {{ font-family: 'Manrope', 'Inter', sans-serif; font-size: 22px; font-weight: 700; line-height: 1.2; }}
  .hint {{ font-size: 12px; color: #777C76; margin-top: 3px; }}
  .bar-wrap {{
    margin-top: 10px;
    background: #FFFFFF;
    border: 1px solid #E8EAE6;
    border-radius: 10px;
    padding: 11px 16px 12px 16px;
  }}
  .bar-top {{
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #777C76;
    margin-bottom: 7px;
  }}
  .bar-top strong {{ color: #252824; font-weight: 600; }}
  .track {{
    width: 100%;
    height: 8px;
    background: #ECEFE9;
    border-radius: 999px;
    overflow: hidden;
  }}
  .fill {{
    height: 100%;
    width: 0%;
    background: {bar_color};
    border-radius: 999px;
    transition: width 900ms cubic-bezier(0.22, 1, 0.36, 1);
  }}
  @media (max-width: 720px) {{
    .strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .cell {{ border-bottom: 1px solid #E8EAE6; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    .fill {{ transition: none; width: {bar_width:.1f}%; }}
  }}
</style>
</head>
<body>
  <div class="strip">
    <div class="cell">
      <div class="label">Total estimated cost</div>
      <div class="val" id="cTotal">$0</div>
      <div class="hint">{utilization_pct:.1f}% of ${user_budget:,.0f} target</div>
    </div>
    <div class="cell">
      <div class="label">{rem_label}</div>
      <div class="val" id="cRem" style="color:{rem_color};">{rem_sign}$0</div>
      <div class="hint">{'Within target ceiling' if within_budget else 'Consider adjustments below'}</div>
    </div>
    <div class="cell">
      <div class="label">Cost per person</div>
      <div class="val" id="cPP">$0</div>
      <div class="hint">{trav_lbl}</div>
    </div>
    <div class="cell">
      <div class="label">Estimated daily average</div>
      <div class="val" id="cDay">$0</div>
      <div class="hint">{duration_days} days total</div>
    </div>
  </div>
  <div class="bar-wrap">
    <div class="bar-top">
      <span><strong>Budget utilization</strong> ({utilization_pct:.1f}%)</span>
      <span>${total_estimated:,.0f} estimated / ${user_budget:,.0f} target</span>
    </div>
    <div class="track"><div class="fill" id="barFill"></div></div>
  </div>
<script>
(function() {{
  const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const targets = [
    {{ id: 'cTotal', val: {total_estimated:.2f}, prefix: '$' }},
    {{ id: 'cRem', val: {rem_abs:.2f}, prefix: '{rem_sign}$' }},
    {{ id: 'cPP', val: {per_person:.2f}, prefix: '$' }},
    {{ id: 'cDay', val: {daily_avg:.2f}, prefix: '$' }},
  ];
  const bar = document.getElementById('barFill');
  const fmt = (n) => Math.round(n).toLocaleString('en-US');

  if (reduced) {{
    targets.forEach(t => document.getElementById(t.id).textContent = t.prefix + fmt(t.val));
    bar.style.width = '{bar_width:.1f}%';
    return;
  }}

  requestAnimationFrame(() => {{ bar.style.width = '{bar_width:.1f}%'; }});
  const start = performance.now();
  const dur = 820;
  function step(now) {{
    const p = Math.min(1, (now - start) / dur);
    const eased = 1 - Math.pow(1 - p, 3);
    targets.forEach(t => {{
      document.getElementById(t.id).textContent = t.prefix + fmt(t.val * eased);
    }});
    if (p < 1) requestAnimationFrame(step);
  }}
  requestAnimationFrame(step);
}})();
</script>
</body>
</html>"""
