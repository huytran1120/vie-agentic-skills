#!/usr/bin/env python3
"""
Generate 6 MacAppsToday-style 4:5 Carousel images for:
"5 Local AI GitHub Repos Heating Up This Week"
"""

from pathlib import Path
import subprocess
import tempfile

from generate_carousel import find_chrome, get_base_css, render_html_to_png

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"
CHROME = find_chrome()


def build_slide_1_cover():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    {get_base_css()}
    .icons-pentagon {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 22px;
      margin: 40px auto;
    }}
    .repo-row-1 {{
      display: flex;
      justify-content: center;
      gap: 24px;
    }}
    .repo-row-2 {{
      display: flex;
      justify-content: center;
      gap: 24px;
    }}
    .repo-card {{
      width: 150px;
      height: 145px;
      background: #ffffff;
      border-radius: 34px;
      padding: 12px;
      box-shadow: 0 18px 38px -6px rgba(0, 0, 0, 0.12), 0 6px 14px -3px rgba(0, 0, 0, 0.06);
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .repo-inner {{
      width: 100%;
      height: 100%;
      border-radius: 26px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #ffffff;
      font-weight: 800;
      font-size: 36px;
      box-shadow: inset 0 1px 1px rgba(255, 255, 255, 0.3);
    }}
    .repo-lbl {{
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.02em;
      margin-top: 6px;
      text-transform: uppercase;
    }}
  </style>
</head>
<body>
  <div class="top-bar">
    <div class="top-brand">
      <div class="brand-icon">&gt;_</div>
      <div class="brand-name">vie-agentic-skills.vercel.app</div>
    </div>
    <div class="slide-counter">Local AI Trends</div>
  </div>

  <div style="text-align: center; margin-top: 36px;">
    <div style="font-size: 72px; font-weight: 900; line-height: 1.05; letter-spacing: -0.04em; color: #090d16;">
      5 Local AI repos<br>heating up
    </div>
    <div style="font-size: 20px; font-weight: 600; color: #64748b; margin-top: 18px;">
      Bùng nổ mã nguồn mở chạy LLM cục bộ tuần này
    </div>
  </div>

  <div class="icons-pentagon">
    <div class="repo-row-1">
      <div class="repo-card">
        <div class="repo-inner" style="background: linear-gradient(135deg, #6366f1, #4f46e5);">
          <span>⚡</span>
          <span class="repo-lbl">Strata</span>
        </div>
      </div>
      <div class="repo-card">
        <div class="repo-inner" style="background: linear-gradient(135deg, #0284c7, #0369a1);">
          <span></span>
          <span class="repo-lbl">omlx</span>
        </div>
      </div>
      <div class="repo-card">
        <div class="repo-inner" style="background: linear-gradient(135deg, #f97316, #ea580c);">
          <span>🦥</span>
          <span class="repo-lbl">Unsloth</span>
        </div>
      </div>
    </div>
    <div class="repo-row-2">
      <div class="repo-card">
        <div class="repo-inner" style="background: linear-gradient(135deg, #10b981, #047857);">
          <span>🟩</span>
          <span class="repo-lbl">Basalt</span>
        </div>
      </div>
      <div class="repo-card">
        <div class="repo-inner" style="background: linear-gradient(135deg, #e11d48, #be123c);">
          <span>🦙</span>
          <span class="repo-lbl">llama.cpp</span>
        </div>
      </div>
    </div>
  </div>

  <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 10px;">
    <div style="font-size: 13px; font-weight: 700; color: #94a3b8;">GitHub Trending • Local AI Stack</div>
    <div style="font-size: 17px; font-weight: 800; color: #0f172a;">Swipe ➔</div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-localai-1-cover.png")


def build_slide_2_strata():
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
    <div class="slide-counter">1/5</div>
  </div>

  <div class="header-section">
    <div>
      <div class="header-title">Strata</div>
      <div style="font-size: 14px; font-weight: 700; color: #6366f1; margin-top: 4px;">Niko1221/Strata &bull; +2.8K stars this week (57.4K ⭐)</div>
    </div>
    <div class="floating-icon-card">
      <div class="icon-inner" style="background: linear-gradient(135deg, #6366f1, #4f46e5); font-size: 34px;">⚡</div>
    </div>
  </div>

  <div class="laptop-container">
    <div class="laptop-lid">
      <div class="laptop-notch"></div>
      <div style="width: 100%; height: 100%; background: #080c16; padding: 34px 44px; display: flex; flex-direction: column; justify-content: space-between; color: #f8fafc; font-family: ui-monospace, monospace; font-size: 13px;">
        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px;">
          <span style="color: #6366f1; font-weight: bold;">STRATA INFERENCE ENGINE &bull; ONE-CLICK RUNNER</span>
          <span style="background: rgba(99,102,241,0.2); color: #818cf8; padding: 2px 8px; border-radius: 6px; font-weight: bold; font-size: 11px;">WINDOWS / MAC / LINUX</span>
        </div>
        <div style="margin: 20px 0; line-height: 1.6;">
          <p style="color: #38bdf8;">&gt; strata run deepseek-r1:70b --quant q4_k_m</p>
          <p style="color: #94a3b8;">[✓] Detecting hardware: Intel Core Ultra + NVIDIA RTX 4080 (Hybrid Unified)</p>
          <p style="color: #94a3b8;">[✓] Memory mapped: 42.1 GB shared RAM/VRAM partitioned</p>
          <p style="color: #10b981; font-weight: bold;">[+] Inference ready: 48.6 tokens/sec (Stream Mode)</p>
          <br>
          <p style="color: #cbd5e1;">"Big AI models on any consumer hardware. Chat, code, and work with images locally with zero Docker or driver configuration."</p>
        </div>
        <div style="font-size: 11px; color: #64748b;">Supports Intel, AMD, NVIDIA, and Apple Silicon unified memory architectures.</div>
      </div>
    </div>
    <div class="laptop-base">
      <div class="laptop-indent"></div>
    </div>
  </div>

  <div class="benefit-section">
    <div class="benefit-heading">
      Chạy model AI khổng lồ trên mọi phần cứng tiêu dùng
    </div>
    <div class="benefit-desc">
      Cài đặt 1-click cho Windows, Mac và Linux. Tự động tối ưu hóa bộ nhớ phân vùng để chạy các model 70B+ mượt mà trên phần cứng Intel, AMD, NVIDIA và Apple.
    </div>
    <div class="footer-meta">
      github.com/Niko1221/Strata • MIT License
    </div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-localai-2-strata.png")


def build_slide_3_omlx():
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
    <div class="slide-counter">2/5</div>
  </div>

  <div class="header-section">
    <div>
      <div class="header-title">omlx</div>
      <div style="font-size: 14px; font-weight: 700; color: #0284c7; margin-top: 4px;">jundot/omlx &bull; +300+ stars this week (25.1K ⭐)</div>
    </div>
    <div class="floating-icon-card">
      <div class="icon-inner" style="background: linear-gradient(135deg, #0284c7, #0369a1); font-size: 34px;"></div>
    </div>
  </div>

  <div class="laptop-container">
    <div class="laptop-lid">
      <div class="laptop-notch"></div>
      <div style="width: 100%; height: 100%; background: #080d16; padding: 34px 44px; display: flex; flex-direction: column; justify-content: space-between; color: #f8fafc; font-family: ui-monospace, monospace; font-size: 13px;">
        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px;">
          <span style="color: #38bdf8; font-weight: bold;">APPLE SILICON MLX SERVER &bull; MENU BAR DAEMON</span>
          <span style="background: rgba(56,189,248,0.2); color: #38bdf8; padding: 2px 8px; border-radius: 6px; font-weight: bold; font-size: 11px;">M1 / M2 / M3 / M4</span>
        </div>
        <div style="margin: 20px 0; line-height: 1.6;">
          <p style="color: #38bdf8;">&gt; omlx serve --model mlx-community/Llama-3.3-70B --continuous-batching</p>
          <p style="color: #94a3b8;">[✓] Apple MLX Metal backend engaged &bull; Unified Memory active</p>
          <p style="color: #94a3b8;">[✓] SSD KV-Cache enabled: Instant context swapping for long chats</p>
          <p style="color: #10b981; font-weight: bold;">[+] OpenAI-compatible endpoint: http://127.0.0.1:8000/v1</p>
          <br>
          <p style="color: #cbd5e1;">"High-throughput LLM inference server tailored specifically for Apple Silicon with continuous batching and smart memory management directly from the macOS menu bar."</p>
        </div>
        <div style="font-size: 11px; color: #64748b;">Direct integration with Cursor, Claude Code, OpenCode and local agent harnesses.</div>
      </div>
    </div>
    <div class="laptop-base">
      <div class="laptop-indent"></div>
    </div>
  </div>

  <div class="benefit-section">
    <div class="benefit-heading">
      Máy chủ MLX siêu tốc cho Apple Silicon trên thanh Menu Bar
    </div>
    <div class="benefit-desc">
      Tối ưu hóa riêng cho chip M1-M4 với Continuous Batching và bộ đệm SSD KV-Cache. Cung cấp endpoint chuẩn OpenAI để cắm thẳng vào Cursor hay Claude Code.
    </div>
    <div class="footer-meta">
      github.com/jundot/omlx • Apache-2.0 License
    </div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-localai-3-omlx.png")


def build_slide_4_unsloth():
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
    <div class="slide-counter">3/5</div>
  </div>

  <div class="header-section">
    <div>
      <div class="header-title">Unsloth</div>
      <div style="font-size: 14px; font-weight: 700; color: #f97316; margin-top: 4px;">unslothai/unsloth &bull; +480+ stars this week (35K+ ⭐)</div>
    </div>
    <div class="floating-icon-card">
      <div class="icon-inner" style="background: linear-gradient(135deg, #f97316, #ea580c); font-size: 34px;">🦥</div>
    </div>
  </div>

  <div class="laptop-container">
    <div class="laptop-lid">
      <div class="laptop-notch"></div>
      <div style="width: 100%; height: 100%; background: #080c16; padding: 34px 44px; display: flex; flex-direction: column; justify-content: space-between; color: #f8fafc; font-family: ui-monospace, monospace; font-size: 13px;">
        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px;">
          <span style="color: #f97316; font-weight: bold;">UNSLOTH AI &bull; FAST LLM FINE-TUNING &amp; QLORA</span>
          <span style="background: rgba(249,115,22,0.2); color: #fb923c; padding: 2px 8px; border-radius: 6px; font-weight: bold; font-size: 11px;">5X FASTER &bull; -80% VRAM</span>
        </div>
        <div style="margin: 20px 0; line-height: 1.6;">
          <p style="color: #f97316;">&gt; python -m unsloth.train --model Llama-3.3-70B --qlora</p>
          <p style="color: #94a3b8;">[✓] Hand-crafted Triton GPU kernels replacing PyTorch autograd</p>
          <p style="color: #ef4444; text-decoration: line-through;">Peak VRAM standard: 48.0 GB (OOM Error)</p>
          <p style="color: #10b981; font-weight: bold;">[✓] Peak VRAM with Unsloth: 14.2 GB (Fits single consumer GPU!)</p>
          <br>
          <p style="color: #cbd5e1;">"Finetune Llama 3.3, Mistral, Gemma 2, and Qwen 5x faster with 80% less memory. Export trained weights directly to GGUF, vLLM, or Ollama in seconds."</p>
        </div>
        <div style="font-size: 11px; color: #64748b;">Đã có sẵn skill `fine-tuning-unsloth` trong kho Vie Agentic Skill (VAS).</div>
      </div>
    </div>
    <div class="laptop-base">
      <div class="laptop-indent"></div>
    </div>
  </div>

  <div class="benefit-section">
    <div class="benefit-heading">
      Tăng tốc huấn luyện LLM 5 lần, tiết kiệm 80% VRAM
    </div>
    <div class="benefit-desc">
      Tối ưu hóa kernel Triton ở cấp độ phần cứng để huấn luyện và tinh chỉnh các mô hình ngôn ngữ lớn trên GPU tiêu dùng phổ thông mà không bị tràn bộ nhớ VRAM.
    </div>
    <div class="footer-meta">
      github.com/unslothai/unsloth • Apache-2.0 License
    </div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-localai-4-unsloth.png")


def build_slide_5_basalt():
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
    <div class="slide-counter">4/5</div>
  </div>

  <div class="header-section">
    <div>
      <div class="header-title">Basalt</div>
      <div style="font-size: 14px; font-weight: 700; color: #10b981; margin-top: 4px;">jesdga95/basalt &bull; +300+ stars this week (4.4K ⭐)</div>
    </div>
    <div class="floating-icon-card">
      <div class="icon-inner" style="background: linear-gradient(135deg, #10b981, #047857); font-size: 34px;">🟩</div>
    </div>
  </div>

  <div class="laptop-container">
    <div class="laptop-lid">
      <div class="laptop-notch"></div>
      <div style="width: 100%; height: 100%; background: #080c16; padding: 34px 44px; display: flex; flex-direction: column; justify-content: space-between; color: #f8fafc; font-family: ui-monospace, monospace; font-size: 13px;">
        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px;">
          <span style="color: #10b981; font-weight: bold;">NVIDIA BLACKWELL LOCAL INFERENCE ENGINE</span>
          <span style="background: rgba(16,185,129,0.2); color: #34d399; padding: 2px 8px; border-radius: 6px; font-weight: bold; font-size: 11px;">FP4 / FP8 PRECISION</span>
        </div>
        <div style="margin: 20px 0; line-height: 1.6;">
          <p style="color: #10b981;">&gt; basalt-serve --model DeepSeek-V3 --precision fp4 --gpu blackwell</p>
          <p style="color: #94a3b8;">[✓] Detecting 5th Gen Tensor Cores &bull; NVLink 900 GB/s bandwidth</p>
          <p style="color: #94a3b8;">[✓] Native 4-bit floating point (FP4) tensor acceleration active</p>
          <p style="color: #38bdf8; font-weight: bold;">[+] Benchmark throughput: 184 tokens/sec (Batched Requests)</p>
          <br>
          <p style="color: #cbd5e1;">"High-performance local inference engine written in modern C++ and CUDA, purpose-built to extract maximum throughput from next-generation NVIDIA Blackwell GPUs."</p>
        </div>
        <div style="font-size: 11px; color: #64748b;">Optimized for high-density local agent clusters and enterprise server deployment.</div>
      </div>
    </div>
    <div class="laptop-base">
      <div class="laptop-indent"></div>
    </div>
  </div>

  <div class="benefit-section">
    <div class="benefit-heading">
      Động cơ suy luận siêu tốc tối ưu riêng cho NVIDIA Blackwell
    </div>
    <div class="benefit-desc">
      Tận dụng Tensor Core thế hệ 5 và định dạng số thực 4-bit (FP4) nguyên bản trên kiến trúc GPU mới nhất của NVIDIA, đẩy tốc độ sinh token lên mức kỷ lục.
    </div>
    <div class="footer-meta">
      github.com/jesdga95/basalt • MIT License
    </div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-localai-5-basalt.png")


def build_slide_6_llamacpp():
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
    <div class="slide-counter">5/5</div>
  </div>

  <div class="header-section">
    <div>
      <div class="header-title">llama.cpp</div>
      <div style="font-size: 14px; font-weight: 700; color: #e11d48; margin-top: 4px;">ggml-org/llama.cpp &bull; The Legendary Foundation (75K+ ⭐)</div>
    </div>
    <div class="floating-icon-card">
      <div class="icon-inner" style="background: linear-gradient(135deg, #e11d48, #be123c); font-size: 34px;">🦙</div>
    </div>
  </div>

  <div class="laptop-container">
    <div class="laptop-lid">
      <div class="laptop-notch"></div>
      <div style="width: 100%; height: 100%; background: #080c16; padding: 34px 44px; display: flex; flex-direction: column; justify-content: space-between; color: #f8fafc; font-family: ui-monospace, monospace; font-size: 13px;">
        <div style="display: flex; justify-content: space-between; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px;">
          <span style="color: #fb7185; font-weight: bold;">LLM INFERENCE IN C/C++ &bull; ZERO RUNTIME DEPENDENCIES</span>
          <span style="background: rgba(225,29,72,0.2); color: #fda4af; padding: 2px 8px; border-radius: 6px; font-weight: bold; font-size: 11px;">THE STANDARD FOR GGUF</span>
        </div>
        <div style="margin: 20px 0; line-height: 1.6;">
          <p style="color: #fb7185;">&gt; ./llama-cli -m models/qwen2.5-coder-32b.Q4_K_M.gguf -p "Refactor API" -ngl 99</p>
          <p style="color: #94a3b8;">[✓] Offloading 99 layers to GPU &bull; SIMD vectorization active (AVX-512 / NEON)</p>
          <p style="color: #10b981; font-weight: bold;">[+] Token generation: 82.4 t/s &bull; System RAM footprint: 18.2 GB</p>
          <br>
          <p style="color: #cbd5e1;">"The foundational C/C++ engine that powers the entire local AI movement. Pure C/C++ with no Python runtime overhead, driving Ollama, LM Studio, and local agent tools."</p>
        </div>
        <div style="font-size: 11px; color: #64748b;">Nền tảng của định dạng GGUF và phong trào AI cục bộ trên toàn cầu.</div>
      </div>
    </div>
    <div class="laptop-base">
      <div class="laptop-indent"></div>
    </div>
  </div>

  <div class="benefit-section">
    <div class="benefit-heading">
      Tượng đài C/C++ cung cấp sức mạnh cho toàn bộ Local AI
    </div>
    <div class="benefit-desc">
      Động cơ C/C++ thuần túy không tốn runtime Python, hỗ trợ ép phần cứng tối đa qua AVX-512, Apple Metal và CUDA. Nền móng đứng sau Ollama, LM Studio và toàn bộ hệ sinh thái GGUF.
    </div>
    <div class="footer-meta">
      github.com/ggml-org/llama.cpp • MIT License
    </div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-localai-6-llamacpp.png")


def main():
    print(f"Rendering 6 slides for '5 Local AI GitHub Repos' using Chrome: {CHROME}")
    build_slide_1_cover()
    build_slide_2_strata()
    build_slide_3_omlx()
    build_slide_4_unsloth()
    build_slide_5_basalt()
    build_slide_6_llamacpp()
    print("✓ All 6 slides successfully generated in assets/!")


if __name__ == "__main__":
    main()
