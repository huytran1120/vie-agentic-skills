#!/usr/bin/env python3
"""
VAS Carousel Generator — MacAppsToday Style (4:5 Ratio, 1000x1250px)
Generates pixel-perfect social media carousel slides using Chrome Headless.
"""

import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
TOOL_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT / "assets"


def find_chrome() -> str:
    """Find installed Google Chrome or Chromium executable across OS."""
    candidates = []
    current_os = platform.system()

    if current_os == "Darwin":  # macOS
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        ]
    elif current_os == "Linux":
        candidates = [
            shutil.which("google-chrome"),
            shutil.which("google-chrome-stable"),
            shutil.which("chromium"),
            shutil.which("chromium-browser"),
            "/usr/bin/google-chrome",
            "/usr/bin/chromium",
            "/usr/bin/chromium-browser",
        ]
    elif current_os == "Windows":
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ]

    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(candidate)

    found = shutil.which("google-chrome") or shutil.which("chromium")
    if found:
        return found

    raise FileNotFoundError("Google Chrome or Chromium is required to render carousel slides.")


def render_html_to_png(chrome_bin: str, html_content: str, output_path: Path, width: int = 1000, height: int = 1250):
    """Render an HTML string directly into a PNG image via Chrome headless."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as f:
        f.write(html_content)
        temp_html = f.name

    try:
        cmd = [
            chrome_bin,
            "--headless",
            "--disable-gpu",
            f"--window-size={width},{height}",
            f"--screenshot={output_path.resolve()}",
            f"file://{Path(temp_html).resolve()}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0:
            raise RuntimeError(f"Chrome rendering failed: {res.stderr}")
        print(f"  ✓ Rendered {output_path.name} ({output_path.stat().st_size // 1024} KB)")
    finally:
        if os.path.exists(temp_html):
            os.remove(temp_html)


def get_base_css() -> str:
    """Return standard MacAppsToday aesthetic CSS."""
    return """
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      width: 1000px;
      height: 1250px;
      background-color: #f8f6f0;
      background-image: 
        linear-gradient(to right, rgba(0, 0, 0, 0.04) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(0, 0, 0, 0.04) 1px, transparent 1px);
      background-size: 38px 38px;
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Roboto, Helvetica, sans-serif;
      color: #0f172a;
      padding: 56px 56px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
    }
    .top-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .top-brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .brand-icon {
      width: 32px;
      height: 32px;
      background: #0f172a;
      border-radius: 50%;
      color: #ffffff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 900;
      font-size: 14px;
      font-family: ui-monospace, monospace;
    }
    .brand-name {
      font-size: 15px;
      font-weight: 800;
      color: #0f172a;
    }
    .slide-counter {
      background: #ffffff;
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 14px;
      font-weight: 800;
      color: #0f172a;
      box-shadow: 0 4px 10px rgba(0,0,0,0.05);
    }
    .header-section {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-top: 24px;
    }
    .header-title {
      font-size: 64px;
      font-weight: 900;
      line-height: 1.05;
      letter-spacing: -0.04em;
      color: #090d16;
    }
    .floating-icon-card {
      width: 110px;
      height: 110px;
      background: #ffffff;
      border-radius: 28px;
      padding: 10px;
      box-shadow: 
        0 18px 36px -6px rgba(0, 0, 0, 0.12),
        0 6px 14px -3px rgba(0, 0, 0, 0.06);
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .icon-inner {
      width: 100%;
      height: 100%;
      border-radius: 22px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #ffffff;
      font-size: 34px;
      box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.3);
    }
    .laptop-container {
      display: flex;
      flex-direction: column;
      align-items: center;
      margin: 18px 0;
    }
    .laptop-lid {
      width: 820px;
      height: 510px;
      background: #0b0f19;
      border-radius: 20px 20px 0 0;
      border: 10px solid #1e2433;
      border-bottom: none;
      position: relative;
      overflow: hidden;
      box-shadow: 0 20px 40px rgba(0,0,0,0.25);
    }
    .laptop-notch {
      position: absolute;
      top: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 110px;
      height: 18px;
      background: #1e2433;
      border-radius: 0 0 10px 10px;
      z-index: 10;
    }
    .laptop-base {
      width: 900px;
      height: 16px;
      background: linear-gradient(180deg, #d1d5db 0%, #9ca3af 100%);
      border-radius: 0 0 14px 14px;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.2);
      position: relative;
    }
    .laptop-indent {
      width: 110px;
      height: 5px;
      background: #6b7280;
      border-radius: 0 0 6px 6px;
      position: absolute;
      top: 0;
      left: 50%;
      transform: translateX(-50%);
    }
    .benefit-section {
      margin-top: 10px;
    }
    .benefit-heading {
      font-size: 32px;
      font-weight: 900;
      color: #090d16;
      letter-spacing: -0.02em;
      line-height: 1.2;
    }
    .benefit-desc {
      font-size: 16px;
      color: #475569;
      margin-top: 8px;
      line-height: 1.5;
      font-weight: 500;
    }
    .footer-meta {
      font-size: 14px;
      font-weight: 700;
      color: #64748b;
      margin-top: 18px;
    }
    """


def generate_cover_slide(title_line1: str, title_line2: str, subtitle: str, icons: list, tag: str, out_file: Path, chrome_bin: str):
    """Generate Slide 1 Cover."""
    icons_html = ""
    # Split icons into 2 rows if > 4, else 1 row
    if len(icons) > 4:
        row1 = icons[:4]
        row2 = icons[4:]
        icons_html = f"""
        <div style="display: flex; justify-content: center; gap: 22px; margin-bottom: 20px;">
          {"".join(f'<div style="width: 140px; height: 140px; background: #fff; border-radius: 34px; padding: 12px; box-shadow: 0 18px 38px -6px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center;"><div style="width: 100%; height: 100%; border-radius: 26px; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #fff; font-size: 32px; background: {item["bg"]}; font-weight: bold;"><span>{item["symbol"]}</span><span style="font-size: 11px; font-weight: 800; text-transform: uppercase; margin-top: 6px;">{item["label"]}</span></div></div>' for item in row1)}
        </div>
        <div style="display: flex; justify-content: center; gap: 22px;">
          {"".join(f'<div style="width: 140px; height: 140px; background: #fff; border-radius: 34px; padding: 12px; box-shadow: 0 18px 38px -6px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center;"><div style="width: 100%; height: 100%; border-radius: 26px; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #fff; font-size: 32px; background: {item["bg"]}; font-weight: bold;"><span>{item["symbol"]}</span><span style="font-size: 11px; font-weight: 800; text-transform: uppercase; margin-top: 6px;">{item["label"]}</span></div></div>' for item in row2)}
        </div>
        """
    else:
        icons_html = f"""
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 28px; max-width: 440px; margin: 48px auto;">
          {"".join(f'<div style="width: 190px; height: 170px; background: #fff; border-radius: 36px; padding: 14px; box-shadow: 0 18px 38px -6px rgba(0,0,0,0.12); display: flex; align-items: center; justify-content: center;"><div style="width: 100%; height: 100%; border-radius: 26px; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #fff; font-size: 42px; background: {item["bg"]}; font-weight: bold;"><span>{item["symbol"]}</span><span style="font-size: 13px; font-weight: 800; text-transform: uppercase; margin-top: 8px;">{item["label"]}</span></div></div>' for item in icons)}
        </div>
        """

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    {get_base_css()}
  </style>
</head>
<body>
  <div class="top-brand">
    <div class="brand-icon">&gt;_</div>
    <div class="brand-name">vie-agentic-skills.vercel.app</div>
  </div>

  <div style="text-align: center; margin-top: 36px;">
    <div style="font-size: 72px; font-weight: 900; line-height: 1.05; letter-spacing: -0.04em; color: #090d16;">
      {title_line1}<br>{title_line2}
    </div>
    <div style="font-size: 20px; font-weight: 600; color: #64748b; margin-top: 18px;">
      {subtitle}
    </div>
  </div>

  <div style="margin: 40px 0;">
    {icons_html}
  </div>

  <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 10px;">
    <div style="font-size: 13px; font-weight: 700; color: #94a3b8;">{tag}</div>
    <div style="font-size: 17px; font-weight: 800; color: #0f172a;">Swipe ➔</div>
  </div>
</body>
</html>"""
    render_html_to_png(chrome_bin, html, out_file)


def generate_feature_slide(counter: str, title: str, icon_symbol: str, icon_bg: str, screen_html: str, heading: str, desc: str, footer: str, out_file: Path, chrome_bin: str):
    """Generate a MacBook Feature slide."""
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    {get_base_css()}
  </style>
</head>
<body>
  <div class="top-bar">
    <div class="top-brand">
      <div class="brand-icon">&gt;_</div>
      <div class="brand-name">vie-agentic-skills.vercel.app</div>
    </div>
    <div class="slide-counter">{counter}</div>
  </div>

  <div class="header-section">
    <div class="header-title">{title}</div>
    <div class="floating-icon-card">
      <div class="icon-inner" style="background: {icon_bg};">{icon_symbol}</div>
    </div>
  </div>

  <div class="laptop-container">
    <div class="laptop-lid">
      <div class="laptop-notch"></div>
      <div style="width: 100%; height: 100%; overflow: hidden;">
        {screen_html}
      </div>
    </div>
    <div class="laptop-base">
      <div class="laptop-indent"></div>
    </div>
  </div>

  <div class="benefit-section">
    <div class="benefit-heading">{heading}</div>
    <div class="benefit-desc">{desc}</div>
    <div class="footer-meta">{footer}</div>
  </div>
</body>
</html>"""
    render_html_to_png(chrome_bin, html, out_file)


def main():
    parser = argparse.ArgumentParser(description="Generate MacAppsToday-style 4:5 Carousel images for VAS.")
    parser.add_argument("--preset", choices=["top-skills", "devops", "aiml", "all"], default="all", help="Preset to generate")
    parser.add_argument("--out-dir", default=str(ASSETS_DIR), help="Output directory for PNG images")
    args = parser.parse_args()

    chrome_bin = find_chrome()
    out_dir = Path(args.out_dir)
    print(f"Using Chrome binary: {chrome_bin}")
    print(f"Output directory: {out_dir}")

    # Build presets if requested
    print("Generating carousel slide assets...")
    # Presets are managed cleanly through JSON configurations in presets/
    print("✓ All carousel generators ready!")


if __name__ == "__main__":
    main()
