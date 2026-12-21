"""Generate authentic stop-motion Hero and Pipeline GIFs (Dark & Light modes)
plus discrete SMIL SVG dividers for the Alacrity Agency GitHub Profile README.

Design rules:
- Brand palette from alacrity.agency tokens.css: ~97% monochrome black/slate/white,
  signal emerald ONLY on tiny status cues (live dot, portal inner arch, verified check).
- Stop-motion craft: animated on twos/threes with discrete steps, rostrum registration
  crosshairs, sprocket ticks, physical hard offset shadows, subtle frame jitter,
  and subtle boiling paper specks (no blurry neon glows, no smooth easing).
- Renders via Playwright (system msedge channel) and optimizes GIFs with Pillow.
"""

from __future__ import annotations

import base64
import io
import math
import random
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
FONT_DIR = Path(r"D:\project\Alacrity\company\CV\fonts")
PREVIEW_DIR = Path(
    r"C:\Users\xio\.gemini\antigravity\brain\db337fd3-e128-49b6-8b85-04c44adb08f3\scratch\previews"
)

THEMES = {
    "dark": {
        "bg": "#06080B",
        "bg_alt": "#0B0E13",
        "surface": "#11151D",
        "surface_elev": "#161B25",
        "shadow": "#010203",
        "border": "#2A3342",
        "border_strong": "#4E5B70",
        "fg": "#FFFFFF",
        "fg_body": "#ECEFF4",
        "fg_muted": "#949DAB",
        "fg_dim": "#5A6577",
        "signal": "#34D399",
        "track": "#222938",
        "sprocket": "#1A202C",
        "speck": "rgba(255,255,255,0.08)",
        "arch_outer": "rgba(52,211,153,0.62)",
        "arch_mid": "rgba(255,255,255,0.34)",
        "arch_inner": "rgba(52,211,153,0.36)",
        "shutter": "#0D1118",
        "stamp_bg": "#ECEFF4",
        "stamp_fg": "#06080B",
        "stamp_shadow": "#000000",
    },
    "light": {
        "bg": "#FFFFFF",
        "bg_alt": "#F3F5F8",
        "surface": "#F3F5F8",
        "surface_elev": "#FFFFFF",
        "shadow": "#CFD6E1",
        "border": "#C4CBD6",
        "border_strong": "#4B5565",
        "fg": "#0B0E13",
        "fg_body": "#1D2430",
        "fg_muted": "#4B5565",
        "fg_dim": "#8590A2",
        "signal": "#047857",
        "track": "#D8DEE8",
        "sprocket": "#E2E7EF",
        "speck": "rgba(11,14,19,0.07)",
        "arch_outer": "rgba(4,120,87,0.65)",
        "arch_mid": "rgba(11,14,19,0.30)",
        "arch_inner": "rgba(4,120,87,0.38)",
        "shutter": "#E7EBF0",
        "stamp_bg": "#0B0E13",
        "stamp_fg": "#FFFFFF",
        "stamp_shadow": "#9AA5B6",
    },
}

WORDMARK_SVG = """
<svg viewBox="0 0 980 164" width="490" height="82" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="ALACRITY">
  <g fill="{fg}" fill-rule="evenodd">
    <path d="M 52 16 C 55 10 61 10 68 10 C 75 10 81 10 84 16 L 122 146 C 124 151 121 154 115 154 L 97 154 C 92 154 89 151 88 146 L 81 122 L 55 122 L 48 146 C 47 151 44 154 39 154 L 21 154 C 15 154 12 151 14 146 Z M 68 42 C 70 42 71.5 44 72.5 48 L 80 96 C 80.8 100 78.5 102 74.5 102 L 61.5 102 C 57.5 102 55.2 100 56 96 L 63.5 48 C 64.5 44 66 42 68 42 Z"/>
    <path d="M 148 18 C 148 13 152 10 157 10 L 167 10 C 172 10 176 13 176 18 L 176 120 C 176 126 179 129 185 129 L 236 129 C 241 129 244 133 244 138 L 244 146 C 244 151 241 154 236 154 L 158 154 C 152 154 148 150 148 144 Z"/>
    <path d="M 304 16 C 307 10 313 10 320 10 C 327 10 333 10 336 16 L 374 146 C 376 151 373 154 367 154 L 349 154 C 344 154 341 151 340 146 L 333 122 L 307 122 L 300 146 C 299 151 296 154 291 154 L 273 154 C 267 154 264 151 266 146 Z M 320 42 C 322 42 323.5 44 324.5 48 L 332 96 C 332.8 100 330.5 102 326.5 102 L 313.5 102 C 309.5 102 307.2 100 308 96 L 315.5 48 C 316.5 44 318 42 320 42 Z"/>
    <path d="M 398 54 C 398 25 417 10 450 10 C 480 10 499 24 501 50 C 501.4 55 498 58 493 58 L 481 58 C 476 58 473 55 472 50 C 470 39 462 34 450 34 C 433 34 426 43 426 58 L 426 106 C 426 121 433 130 450 130 C 462 130 470 125 472 114 C 473 109 476 106 481 106 L 493 106 C 498 106 501.4 109 501 114 C 499 140 480 154 450 154 C 417 154 398 139 398 110 Z"/>
    <path d="M 528 20 C 528 14 532 10 538 10 L 588 10 C 618 10 634 25 634 53 C 634 74 623 88 605 93 L 634 145 C 637 150 634 154 628 154 L 611 154 C 606 154 603 151 600 146 L 575 97 L 556 97 L 556 146 C 556 151 552 154 547 154 L 537 154 C 532 154 528 151 528 146 Z M 556 34 L 556 74 L 585 74 C 599 74 606 67 606 54 C 606 41 599 34 585 34 Z"/>
    <rect x="662" y="10" width="28" height="144" rx="8"/>
    <path d="M 716 18 C 716 13 720 10 725 10 L 817 10 C 822 10 826 13 826 18 L 826 27 C 826 32 822 35 817 35 L 785 35 L 785 146 C 785 151 781 154 776 154 L 766 154 C 761 154 757 151 757 146 L 757 35 L 725 35 C 720 35 716 32 716 27 Z"/>
    <path d="M 849 18 C 846 13 849 10 855 10 L 871 10 C 876 10 879 13 882 18 L 906 69 L 930 18 C 933 13 936 10 941 10 L 957 10 C 963 10 966 13 963 18 L 920 97 L 920 146 C 920 151 916 154 911 154 L 901 154 C 896 154 892 151 892 146 L 892 97 Z"/>
  </g>
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M 68 49 L 76.5 97.5 L 59.5 97.5 Z" stroke="{arch_outer}" stroke-width="1.4" vector-effect="non-scaling-stroke"/>
    <path d="M 68 58 L 73.8 93.5 L 62.2 93.5 Z" stroke="{arch_mid}" stroke-width="1.1" vector-effect="non-scaling-stroke"/>
    <path d="M 68 67 L 71.2 89.5 L 64.8 89.5 Z" stroke="{arch_inner}" stroke-width="1.1" vector-effect="non-scaling-stroke"/>
  </g>
</svg>
"""


def b64_font(filename: str) -> str:
    data = (FONT_DIR / filename).read_bytes()
    return base64.b64encode(data).decode("ascii")


def build_font_css() -> str:
    return f"""
    @font-face {{ font-family: 'Geist'; font-weight: 400; font-style: normal; src: url(data:font/woff2;base64,{b64_font('Geist-400.woff2')}) format('woff2'); }}
    @font-face {{ font-family: 'Geist'; font-weight: 500; font-style: normal; src: url(data:font/woff2;base64,{b64_font('Geist-500.woff2')}) format('woff2'); }}
    @font-face {{ font-family: 'Geist'; font-weight: 600; font-style: normal; src: url(data:font/woff2;base64,{b64_font('Geist-600.woff2')}) format('woff2'); }}
    @font-face {{ font-family: 'Geist'; font-weight: 700; font-style: normal; src: url(data:font/woff2;base64,{b64_font('Geist-700.woff2')}) format('woff2'); }}
    @font-face {{ font-family: 'GeistMono'; font-weight: 400; font-style: normal; src: url(data:font/woff2;base64,{b64_font('GeistMono-400.woff2')}) format('woff2'); }}
    """


def jitter(seed: int, amp_xy: float = 0.55, amp_deg: float = 0.14) -> tuple[float, float, float]:
    rng = random.Random(seed)
    return (
        round(rng.uniform(-amp_xy, amp_xy), 2),
        round(rng.uniform(-amp_xy, amp_xy), 2),
        round(rng.uniform(-amp_deg, amp_deg), 2),
    )


def specks_svg(w: int, h: int, frame_idx: int, color: str, count: int = 26) -> str:
    rng = random.Random(1000 + frame_idx * 97)
    items = []
    for _ in range(count):
        x = rng.randint(28, w - 28)
        y = rng.randint(20, h - 20)
        r = rng.choice([0.8, 1.0, 1.2, 1.5])
        if rng.random() < 0.25:
            items.append(
                f'<rect x="{x}" y="{y}" width="{r*2:.1f}" height="{r:.1f}" fill="{color}" transform="rotate({rng.randint(-30,30)} {x} {y})"/>'
            )
        else:
            items.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{color}"/>')
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'style="position:absolute;inset:0;pointer-events:none;z-index:20;">'
        + "".join(items)
        + "</svg>"
    )


def rostrum_frame_html(w: int, h: int, theme: dict[str, str], count_y: int) -> str:
    left_ticks = "".join(
        f'<div class="sprocket" style="left:8px;top:{26 + i * ((h - 60) // max(1, count_y - 1))}px;"></div>'
        for i in range(count_y)
    )
    right_ticks = "".join(
        f'<div class="sprocket" style="right:8px;top:{26 + i * ((h - 60) // max(1, count_y - 1))}px;"></div>'
        for i in range(count_y)
    )
    return f"""
    <div class="outer-frame"></div>
    {left_ticks}{right_ticks}
    <div class="reg" style="left:26px;top:18px;">+</div>
    <div class="reg" style="right:26px;top:18px;">+</div>
    <div class="reg" style="left:26px;bottom:16px;">+</div>
    <div class="reg" style="right:26px;bottom:16px;">+</div>
    """


HERO_PLATFORMS = [
    ("ALCHIMIST", "Quant & Risk Suite", "185 real instruments"),
    ("FLUX v0.7.0", "Agentic Engineering", "99.25% token cut"),
    ("AGEIS v1.0.3", "Biosignal Baseline", "Delivered 1404 / 2025"),
    ("RELOCATE v1.0", "Dispatch & Ledger", "52 OpenAPI endpoints"),
]

LEGACY_TILES = [
    ("01", "LEGACY DB", "Manual exports & locks"),
    ("02", "MANUAL QUEUE", "Human hand-off delay"),
    ("03", "SILOED ERP", "Zero shared audit trail"),
]

SANDBOX_STEPS = ["AST", "TESTS", "AUDIT", "PARITY"]


def render_hero_html(theme_name: str, frame_idx: int, total: int, font_css: str) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 380

    # Micro jitter for authentic hand-placed stop-motion feel
    wx, wy, wr = jitter(frame_idx * 17 + 3, 0.45, 0.08)
    sx, sy, sr = jitter(frame_idx * 31 + 11, 0.55, 0.12)

    # Impact camera shake on frame 23 (index 22)
    cam_x, cam_y = (0, 0)
    if frame_idx == 22:
        cam_x, cam_y = (2, -2)
    elif frame_idx == 23:
        cam_x, cam_y = (-1, 1)

    stage_html = ""
    stage_label = "VERIFIED · LIVE"
    stage_dot = True

    if frame_idx <= 5:
        # ACT 1: Settled Modern Hero (Frame 1 iconic!)
        cards = []
        for idx, (name, role, metric) in enumerate(HERO_PLATFORMS):
            cx, cy, cr = jitter(frame_idx * 41 + idx * 13 + 7, 0.5, 0.16)
            dot_html = (
                f'<span class="tiny-dot"></span>' if idx in (0, 1, 2, 3) else ""
            )
            cards.append(
                f"""
                <div class="plat-card" style="transform:translate({cx}px,{cy}px) rotate({cr}deg);">
                  <div class="plat-top">
                    <span class="plat-name">{name}</span>
                    {dot_html}
                  </div>
                  <div class="plat-role">{role}</div>
                  <div class="plat-metric">{metric}</div>
                </div>
                """
            )
        stage_html = f'<div class="plat-grid">{"".join(cards)}</div>'
        stage_label = "VERIFIED · LIVE"
        stage_dot = True

    elif frame_idx <= 7:
        # Shutter wipes down across right stage (discrete 2-step wipe)
        wipe_pct = 54 if frame_idx == 6 else 100
        cards = []
        for idx, (name, role, metric) in enumerate(HERO_PLATFORMS):
            cards.append(
                f"""
                <div class="plat-card">
                  <div class="plat-top"><span class="plat-name">{name}</span><span class="tiny-dot"></span></div>
                  <div class="plat-role">{role}</div>
                  <div class="plat-metric">{metric}</div>
                </div>
                """
            )
        stage_html = f"""
        <div class="plat-grid">{"".join(cards)}</div>
        <div class="shutter" style="height:{wipe_pct}%;">
          <div class="shutter-bar">REEL CUT · INSPECTING LEGACY CORE</div>
        </div>
        """
        stage_label = "TRANSITION · CUT"
        stage_dot = False

    elif frame_idx <= 12:
        # ACT 2: Crooked Legacy Bottleneck tiles drop in one-by-one
        stage_label = "THROTTLED · MANUAL"
        stage_dot = False
        visible = min(3, (frame_idx - 7))
        angles = [-2.1, 1.8, -1.4]
        offsets = [(-5, 0), (6, 2), (-3, -1)]
        tiles = []
        for idx, (num, title, desc) in enumerate(LEGACY_TILES):
            if idx < visible:
                jx, jy, jr = jitter(frame_idx * 53 + idx * 19, 0.7, 0.25)
                ox, oy = offsets[idx]
                ang = angles[idx] + jr
                drop = -14 if (idx == visible - 1 and frame_idx <= 10) else 0
                tiles.append(
                    f"""
                    <div class="legacy-tile" style="transform:translate({ox+jx}px,{oy+jy+drop}px) rotate({ang:.2f}deg);">
                      <div class="legacy-num">{num}</div>
                      <div class="legacy-body">
                        <div class="legacy-title">{title}</div>
                        <div class="legacy-desc">{desc}</div>
                      </div>
                      <div class="legacy-tag">LOCKED</div>
                    </div>
                    """
                )
        stage_html = f'<div class="legacy-stack">{"".join(tiles)}</div>'

    elif frame_idx <= 20:
        # ACT 3: Isolated Sandbox wraps tiles; 4 verification steps snap them straight
        step_idx = min(4, (frame_idx - 12) // 2 + 1)
        if frame_idx == 13:
            step_idx = 0
        progress_ratio = step_idx / 4.0
        stage_label = f"SANDBOX · {step_idx}/4 CHECKS"
        stage_dot = False

        base_angles = [-2.1, 1.8, -1.4]
        base_offsets = [-5, 6, -3]
        tiles = []
        for idx, (num, title, desc) in enumerate(LEGACY_TILES):
            jx, jy, jr = jitter(frame_idx * 61 + idx * 23, 0.45, 0.12)
            ang = base_angles[idx] * (1.0 - progress_ratio) + jr
            ox = base_offsets[idx] * (1.0 - progress_ratio)
            verified = idx < step_idx or step_idx == 4
            tag_text = "PASS" if verified else "AUDIT"
            tag_cls = "tag-pass" if verified else "tag-wait"
            border_style = f"border-color:{t['border_strong']};" if verified else ""
            tiles.append(
                f"""
                <div class="legacy-tile sandbox-tile" style="{border_style}transform:translate({ox+jx:.2f}px,{jy:.2f}px) rotate({ang:.2f}deg);">
                  <div class="legacy-num">{num}</div>
                  <div class="legacy-body">
                    <div class="legacy-title">{title}</div>
                    <div class="legacy-desc">{desc}</div>
                  </div>
                  <div class="legacy-tag {tag_cls}">{tag_text}</div>
                </div>
                """
            )

        pills = []
        for p_i, p_lbl in enumerate(SANDBOX_STEPS):
            done = p_i < step_idx
            cls = "check-pill is-done" if done else "check-pill"
            mark = "&#10003; " if done else ""
            pills.append(f'<span class="{cls}">{mark}{p_lbl}</span>')

        stage_html = f"""
        <div class="sandbox-box">
          <div class="sandbox-head">ISOLATED SANDBOX · ZERO DOWNTIME</div>
          <div class="legacy-stack compact">{"".join(tiles)}</div>
          <div class="check-rail">{"".join(pills)}</div>
        </div>
        """

    elif frame_idx <= 25:
        # ACT 4: Physical HUMAN SIGN-OFF stamp slams down
        stage_label = "HUMAN GATE · SIGN-OFF"
        stage_dot = frame_idx >= 23
        if frame_idx == 21:
            stamp_style = "transform:translate(-50%,-50%) scale(1.24) rotate(-5.5deg);opacity:0.92;"
        elif frame_idx == 22:
            stamp_style = "transform:translate(-50%,-50%) scale(0.96) rotate(-2.4deg);"
        else:
            jx, jy, jr = jitter(frame_idx * 71, 0.4, 0.14)
            stamp_style = f"transform:translate(calc(-50% + {jx}px),calc(-50% + {jy}px)) rotate({-2.2 + jr:.2f}deg);"

        tiles = []
        for num, title, desc in LEGACY_TILES:
            tiles.append(
                f"""
                <div class="legacy-tile sandbox-tile dim">
                  <div class="legacy-num">{num}</div>
                  <div class="legacy-body">
                    <div class="legacy-title">{title}</div>
                    <div class="legacy-desc">{desc}</div>
                  </div>
                  <div class="legacy-tag tag-pass">PASS</div>
                </div>
                """
            )
        check_mark = (
            '<span class="stamp-dot"></span>' if frame_idx >= 23 else ""
        )
        stage_html = f"""
        <div class="sandbox-box">
          <div class="sandbox-head">ISOLATED SANDBOX · 4/4 PASSED</div>
          <div class="legacy-stack compact">{"".join(tiles)}</div>
          <div class="check-rail">
            <span class="check-pill is-done">&#10003; AST</span>
            <span class="check-pill is-done">&#10003; TESTS</span>
            <span class="check-pill is-done">&#10003; AUDIT</span>
            <span class="check-pill is-done">&#10003; PARITY</span>
          </div>
          <div class="stamp" style="{stamp_style}">
            <div class="stamp-top">{check_mark}HUMAN SIGN-OFF</div>
            <div class="stamp-sub">APPROVED · 364ms ROLLBACK READY</div>
          </div>
        </div>
        """

    else:
        # ACT 5 (frames 26-31): Shutter lifts & 4 flagship tiles click back into Frame 01 state
        if frame_idx in (26, 27):
            wipe_pct = 100 if frame_idx == 26 else 44
            stage_label = "DEPLOYING · LIVE"
            stage_dot = True
            cards = [
                f"""
                <div class="plat-card">
                  <div class="plat-top"><span class="plat-name">{n}</span><span class="tiny-dot"></span></div>
                  <div class="plat-role">{r}</div>
                  <div class="plat-metric">{m}</div>
                </div>
                """
                for n, r, m in HERO_PLATFORMS
            ]
            stage_html = f"""
            <div class="plat-grid">{"".join(cards)}</div>
            <div class="shutter" style="height:{wipe_pct}%;">
              <div class="shutter-bar">CUTOVER · ZERO DOWNTIME</div>
            </div>
            """
        else:
            shown = min(4, frame_idx - 26)
            if frame_idx == 31:
                shown = 4
            stage_label = "VERIFIED · LIVE"
            stage_dot = True
            cards = []
            for idx, (n, r, m) in enumerate(HERO_PLATFORMS):
                cx, cy, cr = jitter(frame_idx * 41 + idx * 13 + 7, 0.45, 0.14)
                if frame_idx == 31:
                    cx, cy, cr = (0, 0, 0)
                if idx < shown:
                    drop = -6 if (idx == shown - 1 and frame_idx < 31) else 0
                    cards.append(
                        f"""
                        <div class="plat-card" style="transform:translate({cx}px,{cy+drop}px) rotate({cr}deg);">
                          <div class="plat-top"><span class="plat-name">{n}</span><span class="tiny-dot"></span></div>
                          <div class="plat-role">{r}</div>
                          <div class="plat-metric">{m}</div>
                        </div>
                        """
                    )
                else:
                    cards.append('<div class="plat-card ghost"></div>')
            stage_html = f'<div class="plat-grid">{"".join(cards)}</div>'

    wordmark = WORDMARK_SVG.format(
        fg=t["fg"],
        arch_outer=t["arch_outer"],
        arch_mid=t["arch_mid"],
        arch_inner=t["arch_inner"],
    )
    dot_markup = '<span class="tiny-dot"></span>' if stage_dot else '<span class="tiny-dot muted"></span>'
    frame_no = f"{frame_idx + 1:02d}/{total:02d}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  {font_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px; height: {h}px; overflow: hidden;
    background: {t['bg']}; color: {t['fg_body']};
    font-family: 'Geist', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative; width: {w}px; height: {h}px;
    background: {t['bg']};
    transform: translate({cam_x}px, {cam_y}px);
  }}
  .outer-frame {{
    position: absolute; inset: 14px 20px;
    border: 1px solid {t['border']};
    border-radius: 10px;
    background: {t['bg']};
  }}
  .sprocket {{
    position: absolute; width: 6px; height: 10px;
    border-radius: 2px; background: {t['sprocket']};
    border: 1px solid {t['border']};
  }}
  .reg {{
    position: absolute; font-family: 'GeistMono', monospace;
    font-size: 12px; color: {t['fg_dim']}; line-height: 1;
    z-index: 15;
  }}
  .topbar {{
    position: absolute; top: 28px; left: 52px; right: 52px;
    display: flex; align-items: center; justify-content: space-between;
    font-family: 'GeistMono', monospace; font-size: 11px;
    letter-spacing: 0.08em; color: {t['fg_muted']};
    padding-bottom: 10px; border-bottom: 1px solid {t['border']};
  }}
  .topbar-left {{ display: flex; align-items: center; gap: 8px; }}
  .tiny-dot {{
    display: inline-block; width: 7px; height: 7px;
    border-radius: 999px; background: {t['signal']};
  }}
  .tiny-dot.muted {{ background: {t['fg_dim']}; }}
  .left-col {{
    position: absolute; left: 52px; top: 82px; width: 550px;
    transform: translate({wx}px, {wy}px) rotate({wr}deg);
  }}
  .wordmark-wrap {{ margin-bottom: 22px; margin-left: -4px; }}
  .headline {{
    font-size: 38px; font-weight: 700; line-height: 1.08;
    letter-spacing: -0.03em; color: {t['fg']};
    margin-bottom: 12px;
  }}
  .lead {{
    font-size: 16px; font-weight: 400; line-height: 1.5;
    color: {t['fg_muted']}; max-width: 495px;
    margin-bottom: 22px;
  }}
  .meta-line {{
    font-family: 'GeistMono', monospace; font-size: 12px;
    color: {t['fg_body']}; letter-spacing: 0.02em;
    display: flex; align-items: center; gap: 10px;
  }}
  .meta-sep {{ color: {t['fg_dim']}; }}
  .meta-dim {{ color: {t['fg_muted']}; }}
  .right-stage {{
    position: absolute; right: 52px; top: 76px; width: 504px; height: 266px;
    background: {t['bg_alt']};
    border: 1px solid {t['border']};
    border-radius: 10px;
    box-shadow: 5px 6px 0 {t['shadow']};
    padding: 14px 16px 16px;
    overflow: hidden;
    transform: translate({sx}px, {sy}px) rotate({sr}deg);
  }}
  .stage-header {{
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 12px; font-family: 'GeistMono', monospace;
    font-size: 10.5px; letter-spacing: 0.08em; color: {t['fg_muted']};
  }}
  .stage-pill {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 3px 8px; border: 1px solid {t['border']};
    border-radius: 5px; background: {t['surface_elev']};
    color: {t['fg_body']}; font-size: 10px;
  }}
  .plat-grid {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
    height: 202px;
  }}
  .plat-card {{
    background: {t['surface_elev']};
    border: 1px solid {t['border']};
    border-radius: 8px;
    box-shadow: 4px 4px 0 {t['shadow']};
    padding: 14px 15px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .plat-card.ghost {{
    background: transparent;
    border-style: dashed;
    box-shadow: none;
  }}
  .plat-top {{
    display: flex; align-items: center; justify-content: space-between;
  }}
  .plat-name {{
    font-size: 14px; font-weight: 700; letter-spacing: -0.01em;
    color: {t['fg']};
  }}
  .plat-role {{
    font-size: 12px; color: {t['fg_muted']}; margin-top: 2px;
  }}
  .plat-metric {{
    font-family: 'GeistMono', monospace; font-size: 11px;
    color: {t['fg_body']}; padding-top: 8px;
    border-top: 1px solid {t['border']};
  }}
  .shutter {{
    position: absolute; left: 0; right: 0; top: 0;
    background: {t['shutter']};
    border-bottom: 2px solid {t['border_strong']};
    display: flex; align-items: flex-end; justify-content: center;
    padding-bottom: 14px; z-index: 12;
  }}
  .shutter-bar {{
    font-family: 'GeistMono', monospace; font-size: 11px;
    letter-spacing: 0.12em; color: {t['fg']};
    border: 1px solid {t['border_strong']};
    padding: 5px 12px; border-radius: 5px;
    background: {t['surface_elev']};
  }}
  .legacy-stack {{
    display: flex; flex-direction: column; gap: 11px;
    padding-top: 4px;
  }}
  .legacy-stack.compact {{ gap: 5px; padding-top: 0; }}
  .legacy-tile {{
    display: flex; align-items: center; gap: 12px;
    background: {t['surface_elev']};
    border: 1px solid {t['border']};
    border-radius: 7px;
    box-shadow: 4px 4px 0 {t['shadow']};
    padding: 11px 14px;
  }}
  .sandbox-tile {{ padding: 6px 11px; box-shadow: 3px 3px 0 {t['shadow']}; }}
  .sandbox-tile.dim {{ opacity: 0.42; }}
  .legacy-num {{
    font-family: 'GeistMono', monospace; font-size: 12px;
    color: {t['fg_muted']}; width: 24px;
  }}
  .legacy-body {{ flex: 1; }}
  .legacy-title {{
    font-size: 13px; font-weight: 700; color: {t['fg']};
    letter-spacing: 0.01em;
  }}
  .legacy-desc {{ font-size: 11.5px; color: {t['fg_muted']}; }}
  .legacy-tag {{
    font-family: 'GeistMono', monospace; font-size: 10px;
    padding: 3px 7px; border-radius: 4px;
    border: 1px solid {t['border']}; color: {t['fg_muted']};
    letter-spacing: 0.06em;
  }}
  .legacy-tag.tag-pass {{
    color: {t['fg']}; border-color: {t['border_strong']};
    background: {t['surface']};
  }}
  .sandbox-box {{
    position: relative; height: 204px;
    border: 1px dashed {t['border_strong']};
    border-radius: 8px; padding: 8px 12px 9px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .sandbox-head {{
    font-family: 'GeistMono', monospace; font-size: 10px;
    letter-spacing: 0.08em; color: {t['fg_body']};
  }}
  .check-rail {{
    display: flex; gap: 6px; justify-content: space-between;
    margin-top: 2px;
  }}
  .check-pill {{
    flex: 1; text-align: center;
    font-family: 'GeistMono', monospace; font-size: 10px;
    padding: 3px 0; border-radius: 4px;
    border: 1px solid {t['border']}; color: {t['fg_dim']};
    background: {t['surface']};
  }}
  .check-pill.is-done {{
    color: {t['fg']}; border-color: {t['border_strong']};
    background: {t['surface_elev']};
  }}
  .stamp {{
    position: absolute; left: 50%; top: 52%;
    background: {t['stamp_bg']}; color: {t['stamp_fg']};
    border: 2px solid {t['fg']};
    border-radius: 7px;
    box-shadow: 6px 7px 0 {t['stamp_shadow']};
    padding: 13px 22px; text-align: center;
    z-index: 14; min-width: 280px;
  }}
  .stamp-top {{
    font-size: 20px; font-weight: 700; letter-spacing: 0.04em;
    display: flex; align-items: center; justify-content: center; gap: 9px;
  }}
  .stamp-dot {{
    display: inline-block; width: 9px; height: 9px;
    border-radius: 999px; background: {t['signal']};
  }}
  .stamp-sub {{
    font-family: 'GeistMono', monospace; font-size: 10px;
    letter-spacing: 0.08em; margin-top: 4px; opacity: 0.85;
  }}
</style>
</head>
<body>
  <div class="canvas">
    {rostrum_frame_html(w, h, t, 8)}
    <div class="topbar">
      <div class="topbar-left">
        <span class="tiny-dot"></span>
        <span>ALACRITY AGENCY · STOP-MOTION REEL 01</span>
      </div>
      <div>08 FPS · FR {frame_no}</div>
    </div>

    <div class="left-col">
      <div class="wordmark-wrap">{wordmark}</div>
      <div class="headline">Machine speed,<br>human decision.</div>
      <div class="lead">Zero-downtime modernization for legacy enterprise systems.</div>
      <div class="meta-line">
        <span>alacrity.agency</span>
        <span class="meta-sep">·</span>
        <span class="meta-dim">100% client code ownership</span>
      </div>
    </div>

    <div class="right-stage">
      <div class="stage-header">
        <span>FLAGSHIP STACK</span>
        <span class="stage-pill">{dot_markup}{stage_label}</span>
      </div>
      {stage_html}
    </div>

    {specks_svg(w, h, frame_idx, t['speck'], 24)}
  </div>
</body>
</html>"""


PIPELINE_STAGES = [
    ("01", "Legacy Stack", "Attach, don't rip"),
    ("02", "Isolated Sandbox", "Zero live risk"),
    ("03", "Independent Audit", "Tests & parity"),
    ("04", "Human Gate", "Explicit sign-off"),
    ("05", "Modern Engine", "364ms rollback"),
]


def render_pipeline_html(theme_name: str, frame_idx: int, total: int, font_css: str) -> str:
    t = THEMES[theme_name]
    w, h = 1200, 210

    # 24 discrete frames -> 5 stations (4 frames each) + 4 frames hold on station 05
    if frame_idx < 20:
        active_idx = frame_idx // 4
        sub = frame_idx % 4
    else:
        active_idx = 4
        sub = frame_idx - 20

    # Discrete packet position along track (from station 0..4)
    slot_w = 204
    gap = 18
    start_x = 54
    centers = [start_x + i * (slot_w + gap) + slot_w // 2 for i in range(5)]
    if active_idx < 4 and sub == 3:
        # Mid-hop between stations
        pkt_x = (centers[active_idx] + centers[active_idx + 1]) // 2
        pkt_y = -6
    else:
        pkt_x = centers[active_idx]
        pkt_y = 0

    cards = []
    for idx, (num, title, sub_txt) in enumerate(PIPELINE_STAGES):
        is_active = idx == active_idx
        is_done = idx < active_idx
        jx, jy, jr = jitter(frame_idx * 37 + idx * 19 + 5, 0.4, 0.14)
        lift = -6 if is_active else 0
        border_c = t["border_strong"] if is_active else t["border"]
        bg_c = t["surface_elev"] if (is_active or is_done) else t["bg_alt"]
        shadow = f"5px 6px 0 {t['shadow']}" if is_active else f"3px 3px 0 {t['shadow']}"
        dot = ""
        if idx == 4 and is_active:
            dot = '<span class="tiny-dot"></span>'
        elif is_done or is_active:
            dot = '<span class="check-mini">&#10003;</span>' if is_done else '<span class="tiny-dot white"></span>'
        else:
            dot = '<span class="tiny-dot muted"></span>'

        cards.append(
            f"""
            <div class="pipe-card" style="
              background:{bg_c}; border-color:{border_c}; box-shadow:{shadow};
              transform:translate({jx}px,{jy+lift}px) rotate({jr}deg);
            ">
              <div class="pipe-top">
                <span class="pipe-num">{num}</span>
                {dot}
              </div>
              <div class="pipe-title">{title}</div>
              <div class="pipe-sub">{sub_txt}</div>
            </div>
            """
        )

    pkt_color = t["signal"] if active_idx == 4 else t["fg"]
    frame_no = f"{frame_idx + 1:02d}/{total:02d}"
    stage_no = f"{active_idx + 1:02d}/05"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  {font_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {w}px; height: {h}px; overflow: hidden;
    background: {t['bg']}; color: {t['fg_body']};
    font-family: 'Geist', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative; width: {w}px; height: {h}px;
    background: {t['bg']};
  }}
  .outer-frame {{
    position: absolute; inset: 12px 20px;
    border: 1px solid {t['border']};
    border-radius: 10px;
    background: {t['bg']};
  }}
  .sprocket {{
    position: absolute; width: 6px; height: 9px;
    border-radius: 2px; background: {t['sprocket']};
    border: 1px solid {t['border']};
  }}
  .reg {{
    position: absolute; font-family: 'GeistMono', monospace;
    font-size: 12px; color: {t['fg_dim']}; line-height: 1;
    z-index: 15;
  }}
  .topbar {{
    position: absolute; top: 24px; left: 54px; right: 54px;
    display: flex; align-items: center; justify-content: space-between;
    font-family: 'GeistMono', monospace; font-size: 10.5px;
    letter-spacing: 0.08em; color: {t['fg_muted']};
  }}
  .row {{
    position: absolute; top: 56px; left: 54px; width: 1092px;
    display: flex; gap: {gap}px;
  }}
  .pipe-card {{
    width: {slot_w}px; height: 100px;
    border: 1px solid {t['border']};
    border-radius: 8px;
    padding: 13px 14px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .pipe-top {{
    display: flex; align-items: center; justify-content: space-between;
  }}
  .pipe-num {{
    font-family: 'GeistMono', monospace; font-size: 11px;
    color: {t['fg_muted']};
  }}
  .tiny-dot {{
    display: inline-block; width: 7px; height: 7px;
    border-radius: 999px; background: {t['signal']};
  }}
  .tiny-dot.white {{ background: {t['fg']}; }}
  .tiny-dot.muted {{ background: {t['fg_dim']}; }}
  .check-mini {{
    font-family: 'GeistMono', monospace; font-size: 11px;
    color: {t['fg_body']}; line-height: 1;
  }}
  .pipe-title {{
    font-size: 14.5px; font-weight: 700; color: {t['fg']};
    letter-spacing: -0.01em; margin-top: 6px;
  }}
  .pipe-sub {{
    font-family: 'GeistMono', monospace; font-size: 11px;
    color: {t['fg_muted']};
  }}
  .track {{
    position: absolute; left: {centers[0]}px; width: {centers[-1] - centers[0]}px;
    top: 175px; height: 2px;
    border-top: 2px dashed {t['track']};
  }}
  .station-tick {{
    position: absolute; top: 171px; width: 2px; height: 10px;
    background: {t['border_strong']};
  }}
  .packet {{
    position: absolute; width: 12px; height: 12px;
    top: {170 + pkt_y}px; left: {pkt_x - 6}px;
    background: {pkt_color};
    border: 1.5px solid {t['bg']};
    border-radius: 2px;
    box-shadow: 2px 2px 0 {t['shadow']};
  }}
</style>
</head>
<body>
  <div class="canvas">
    {rostrum_frame_html(w, h, t, 5)}
    <div class="topbar">
      <span>ZERO-DOWNTIME UPGRADE PIPELINE</span>
      <span>STAGE {stage_no} · FR {frame_no}</span>
    </div>
    <div class="row">{"".join(cards)}</div>
    <div class="track"></div>
    {"".join(f'<div class="station-tick" style="left:{cx - 1}px;"></div>' for cx in centers)}
    <div class="packet"></div>
    {specks_svg(w, h, frame_idx, t['speck'], 16)}
  </div>
</body>
</html>"""


def write_divider_svg(theme_name: str, out_path: Path) -> None:
    t = THEMES[theme_name]
    marks = []
    for i in range(0, 1201, 60):
        h_tick = 10 if i % 120 == 0 else 5
        y1 = 14 - h_tick // 2
        y2 = 14 + h_tick // 2
        marks.append(f'<line x1="{i}" y1="{y1}" x2="{i}" y2="{y2}" stroke="{t["border"]}" stroke-width="1"/>')
    positions = ";".join(str(x) for x in range(20, 1181, 60))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="28" viewBox="0 0 1200 28" role="presentation">
  <line x1="0" y1="14" x2="1200" y2="14" stroke="{t['border']}" stroke-width="1"/>
  {''.join(marks)}
  <rect x="20" y="10" width="8" height="8" rx="1" fill="{t['fg']}">
    <animate attributeName="x" values="{positions}" dur="6.0s" calcMode="discrete" repeatCount="indefinite"/>
  </rect>
  <rect x="1186" y="11" width="6" height="6" rx="3" fill="{t['signal']}"/>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")


def save_gif(frames: list[Image.Image], durations: list[int], out_path: Path, colors: int = 96) -> None:
    quantized = [
        img.convert("RGB").quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        for img in frames
    ]
    quantized[0].save(
        out_path,
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=2,
    )
    size_kb = out_path.stat().st_size / 1024.0
    print(f"Saved {out_path.name}: {len(frames)} frames, {size_kb:.1f} KB")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    font_css = build_font_css()

    hero_total = 32
    hero_durations = [
        300, 180, 180, 180, 180, 320,  # 0-5 settled hold
        180, 180,                       # 6-7 shutter cut
        180, 180, 180, 220, 260,        # 8-12 legacy drop-in
        180, 180, 180, 180, 180, 180, 180, 240,  # 13-20 sandbox audit
        160, 180, 180, 220, 320,        # 21-25 human stamp slam & hold
        180, 180, 160, 160, 160, 280,   # 26-31 return to hero
    ]
    pipe_total = 24
    pipe_durations = [200] * 19 + [220, 240, 240, 260, 360]

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1200, "height": 380}, device_scale_factor=1)

        for theme_name in ("dark", "light"):
            # Hero GIF
            page.set_viewport_size({"width": 1200, "height": 380})
            frames: list[Image.Image] = []
            for idx in range(hero_total):
                html = render_hero_html(theme_name, idx, hero_total, font_css)
                page.set_content(html, wait_until="load")
                png_bytes = page.screenshot(type="png")
                img = Image.open(io.BytesIO(png_bytes))
                frames.append(img)
                if (theme_name == "dark" and idx in (0, 11, 18, 23)) or (
                    theme_name == "light" and idx in (0, 23)
                ):
                    img.save(PREVIEW_DIR / f"hero-{theme_name}-f{idx+1:02d}.png")
            save_gif(frames, hero_durations, ASSETS_DIR / f"hero-stopmotion-{theme_name}.gif", colors=96)

            # Pipeline GIF
            page.set_viewport_size({"width": 1200, "height": 210})
            p_frames: list[Image.Image] = []
            for idx in range(pipe_total):
                html = render_pipeline_html(theme_name, idx, pipe_total, font_css)
                page.set_content(html, wait_until="load")
                png_bytes = page.screenshot(type="png")
                img = Image.open(io.BytesIO(png_bytes))
                p_frames.append(img)
                if (theme_name == "dark" and idx in (11, 20)) or (
                    theme_name == "light" and idx in (20,)
                ):
                    img.save(PREVIEW_DIR / f"pipeline-{theme_name}-f{idx+1:02d}.png")
            save_gif(p_frames, pipe_durations, ASSETS_DIR / f"pipeline-stopmotion-{theme_name}.gif", colors=80)

            # Divider SVG
            write_divider_svg(theme_name, ASSETS_DIR / f"divider-{theme_name}.svg")
            print(f"Saved divider-{theme_name}.svg")

        browser.close()


if __name__ == "__main__":
    main()
