#!/usr/bin/env python3
"""
Generate 6 Boris Cherny-style Editorial Infographic Carousel images (4:5, 1000x1250px)
for Claude Code & AI Agent Setup.
"""

from pathlib import Path
import subprocess
import tempfile
from generate_carousel import find_chrome, render_html_to_png

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"
CHROME = find_chrome()


def get_boris_base_css() -> str:
    return """
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      width: 1000px;
      height: 1250px;
      background: #fbf8f3;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      color: #1c1917;
      padding: 38px 46px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
    }

    /* Top Brand Bar */
    .top-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid rgba(0, 0, 0, 0.08);
      padding-bottom: 12px;
    }
    .brand-left {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 15px;
      font-weight: 800;
      color: #1c1917;
    }
    .brand-spark {
      color: #e05a36;
      font-size: 20px;
      line-height: 1;
    }
    .brand-right {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: #78716c;
    }

    /* Number & Metadata Header */
    .hero-number-row {
      display: flex;
      align-items: center;
      gap: 28px;
      margin-top: 14px;
    }
    .big-number {
      font-family: Georgia, "Playfair Display", serif;
      font-size: 104px;
      font-weight: 900;
      color: #df5a35;
      line-height: 0.85;
      letter-spacing: -0.04em;
    }
    .pills-column {
      display: flex;
      flex-direction: column;
      gap: 6px;
      flex: 1;
    }
    .meta-pill {
      background: #ffffff;
      border: 1px solid rgba(0, 0, 0, 0.08);
      border-radius: 20px;
      padding: 5px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    .pill-label {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 700;
      color: #1c1917;
    }
    .dot-red { width: 8px; height: 8px; border-radius: 50%; background: #ef4444; }
    .dot-green { width: 8px; height: 8px; border-radius: 50%; background: #16a34a; }
    .dot-blue { width: 8px; height: 8px; border-radius: 50%; background: #2563eb; }
    .dot-purple { width: 8px; height: 8px; border-radius: 50%; background: #9333ea; }
    .dot-orange { width: 8px; height: 8px; border-radius: 50%; background: #ea580c; }
    .pill-val {
      font-family: ui-monospace, monospace;
      font-size: 11px;
      color: #78716c;
    }

    /* Title & Subtitle */
    .title-section {
      margin-top: 14px;
    }
    .main-title {
      font-family: Georgia, "Times New Roman", serif;
      font-size: 38px;
      font-weight: 900;
      color: #1c1917;
      line-height: 1.1;
      letter-spacing: -0.02em;
    }
    .main-subtitle {
      font-size: 18px;
      font-weight: 700;
      color: #df5a35;
      margin-top: 4px;
    }
    .intro-paragraph {
      font-size: 13.5px;
      line-height: 1.5;
      color: #44403c;
      margin-top: 8px;
    }

    /* Diagram / Card Showcase Box */
    .visual-box {
      background: #ffffff;
      border: 1px solid #fed7aa;
      border-radius: 14px;
      padding: 16px 20px;
      margin-top: 14px;
      box-shadow: 0 4px 12px rgba(224, 90, 54, 0.05);
    }
    .box-header {
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #e05a36;
      margin-bottom: 10px;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    /* How It Works Steps */
    .steps-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin-top: 14px;
    }
    .step-card {
      background: #ffffff;
      border: 1px solid rgba(0,0,0,0.08);
      border-radius: 10px;
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .step-num-badge {
      width: 22px;
      height: 22px;
      border-radius: 50%;
      background: #16a34a;
      color: #ffffff;
      font-size: 11px;
      font-weight: 900;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 4px;
    }
    .step-card h4 {
      font-size: 12px;
      font-weight: 800;
      color: #1c1917;
    }
    .step-card p {
      font-size: 11px;
      color: #57534e;
      line-height: 1.4;
    }

    /* Keep In vs Keep Out Comparison */
    .comparison-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-top: 14px;
    }
    .keep-box {
      border-radius: 10px;
      padding: 12px 16px;
      font-size: 11.5px;
      line-height: 1.5;
    }
    .keep-in {
      background: #f0fdf4;
      border: 1px solid #bbf7d0;
      color: #166534;
    }
    .keep-out {
      background: #fef2f2;
      border: 1px solid #fecaca;
      color: #991b1b;
    }
    .keep-title {
      font-weight: 800;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      margin-bottom: 6px;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    /* Terminal Callout Box */
    .prompt-terminal {
      background: #18181b;
      border-radius: 10px;
      padding: 14px 18px;
      color: #f4f4f5;
      margin-top: 14px;
    }
    .prompt-tag {
      font-family: ui-monospace, monospace;
      font-size: 10px;
      font-weight: 800;
      color: #fb923c;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      margin-bottom: 6px;
    }
    .prompt-code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 11.5px;
      line-height: 1.5;
      color: #e4e4e7;
    }

    /* Footer Citation */
    .footer-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-top: 1px solid rgba(0, 0, 0, 0.08);
      padding-top: 12px;
      font-size: 11px;
      color: #78716c;
      margin-top: 12px;
    }
    .footer-bar .counter {
      font-weight: 800;
      color: #df5a35;
    }
    """


def build_slide_1():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>{get_boris_base_css()}</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-left">
      <span class="brand-spark">✻</span> Claude Code setup
    </div>
    <div class="brand-right">BORIS CHERNY SETUP &bull; 01 / 06</div>
  </div>

  <div class="hero-number-row">
    <div class="big-number">01</div>
    <div class="pills-column">
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-red"></span> CLAUDE.md memory</span>
        <span class="pill-val">repo root</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-green"></span> Mistakes section</span>
        <span class="pill-val">1 line each</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-blue"></span> Every session</span>
        <span class="pill-val">read first</span>
      </div>
    </div>
  </div>

  <div class="title-section">
    <div class="main-title">CLAUDE.md + Mistakes</div>
    <div class="main-subtitle">Every correction becomes one line of memory.</div>
    <p class="intro-paragraph">
      Claude Code reads CLAUDE.md at the start of every session. Boris keeps a short Mistakes section in it: each time he corrects Claude, one line goes in, so the same mistake does not come back. Start with an almost empty file and let real corrections grow it.
    </p>
  </div>

  <!-- Diagram Visual -->
  <div class="visual-box">
    <div class="box-header"><span>✻</span> Claude Code &bull; Flow Architecture</div>
    <div style="display: grid; grid-template-columns: 1.1fr 1fr; gap: 16px; font-family: ui-monospace, monospace; font-size: 11px;">
      <div style="background: #fdfaf6; border: 1px solid #fed7aa; border-radius: 8px; padding: 10px;">
        <p style="font-weight: bold; color: #1c1917; margin-bottom: 6px;">[This Session] &bull; You correct Claude:</p>
        <p style="color: #4338ca; background: #e0e7ff; padding: 4px 8px; border-radius: 4px; margin-bottom: 8px;">"No, we use pnpm here, not npm"</p>
        <p style="color: #15803d; font-weight: bold;">Correction &rarr; One line &rarr; Saved</p>
        <p style="color: #78716c; font-size: 10px; margin-top: 4px;">&lt;!&ndash; The same mistake never needs a second correction &ndash;&gt;</p>
      </div>
      <div style="background: #ffffff; border: 1px solid rgba(0,0,0,0.1); border-radius: 8px; padding: 10px; font-size: 10.5px; line-height: 1.45;">
        <p style="color: #78716c;">CLAUDE.md &bull; repo root</p>
        <p style="color: #0f172a;">1 # Project rules</p>
        <p style="color: #0f172a;">2 - tests: pnpm test</p>
        <p style="color: #0f172a; font-weight: bold; margin-top: 4px;">5 ## Mistakes</p>
        <p style="color: #78716c;">6 # 1 line each</p>
        <p style="color: #0f172a;">7 - no default exports</p>
        <p style="background: #fef08a; color: #713f12; padding: 2px 4px; font-weight: bold;">8 &rarr; use pnpm, not npm</p>
      </div>
    </div>
  </div>

  <!-- How It Works -->
  <div class="steps-row">
    <div class="step-card">
      <div class="step-num-badge">1</div>
      <h4>You Correct Claude</h4>
      <p>Correct the agent in normal conversational English during chat.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">2</div>
      <h4>Claude Logs 1 Line</h4>
      <p>Claude writes 1 crisp line under ## Mistakes in CLAUDE.md.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">3</div>
      <h4>Never Repeat Again</h4>
      <p>Next session loads CLAUDE.md on boot: the fix carries over forever.</p>
    </div>
  </div>

  <!-- Keep in vs Keep out -->
  <div class="comparison-grid">
    <div class="keep-box keep-in">
      <div class="keep-title">&check; KEEP IN IT</div>
      <p>&bull; A correction you had to make</p>
      <p>&bull; Build &amp; test commands</p>
      <p>&bull; One line each, written plainly</p>
    </div>
    <div class="keep-box keep-out">
      <div class="keep-title">&cross; KEEP OUT OF IT</div>
      <p>&bull; Whole chat logs or long essays</p>
      <p>&bull; Secrets, API keys, or tokens</p>
      <p>&bull; Generic rules nobody follows</p>
    </div>
  </div>

  <!-- Terminal Prompt Callout -->
  <div class="prompt-terminal">
    <div class="prompt-tag">TRY THIS PROMPT</div>
    <div class="prompt-code">
      CLAUDE.md: create or update it, add a short "Mistakes" section and this rule: every time I correct you, add one line there so it never happens again. Keep each line short.
    </div>
  </div>

  <div class="footer-bar">
    <div>Guide &bull; based on Boris Cherny's Claude Code setup thread &amp; VAS</div>
    <div class="counter">01 / 06</div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-boris-setup-1-claudemd.png")


def build_slide_2():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>{get_boris_base_css()}</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-left">
      <span class="brand-spark">✻</span> Claude Code setup
    </div>
    <div class="brand-right">BORIS CHERNY SETUP &bull; 02 / 06</div>
  </div>

  <div class="hero-number-row">
    <div class="big-number">02</div>
    <div class="pills-column">
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-orange"></span> Plan Mode First</span>
        <span class="pill-val">read-only mode</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-blue"></span> Think before code</span>
        <span class="pill-val">lock the spec</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-green"></span> Zero guessing</span>
        <span class="pill-val">approval gate</span>
      </div>
    </div>
  </div>

  <div class="title-section">
    <div class="main-title">Plan Mode First</div>
    <div class="main-subtitle">Slow down just enough to get the architecture right.</div>
    <p class="intro-paragraph">
      Before writing a single line of code, switch to Plan Mode. The agent explores existing files, checks dependencies, and formulates an implementation plan without mutating any code until you review and approve.
    </p>
  </div>

  <!-- Diagram Visual -->
  <div class="visual-box">
    <div class="box-header"><span>✻</span> Plan Mode &rarr; Build Mode Separation</div>
    <div style="display: grid; grid-template-columns: 1fr 0.3fr 1fr; gap: 10px; align-items: center; font-family: ui-monospace, monospace; font-size: 11px;">
      <div style="background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 8px; padding: 12px;">
        <span style="background: #3b82f6; color: #fff; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 10px;">PLAN MODE</span>
        <p style="color: #334155; margin-top: 6px; font-weight: bold;">Explore &bull; Read-Only</p>
        <p style="color: #64748b; font-size: 10px;">Blocks edit/write tools. Traces imports, asks clarifying questions, outputs plan.md.</p>
      </div>
      <div style="text-align: center; font-size: 18px; color: #e05a36; font-weight: bold;">&rarr;</div>
      <div style="background: #f0fdf4; border: 1px solid #86efac; border-radius: 8px; padding: 12px;">
        <span style="background: #16a34a; color: #fff; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 10px;">ACT MODE</span>
        <p style="color: #14532d; margin-top: 6px; font-weight: bold;">Execute &bull; In-Line</p>
        <p style="color: #15803d; font-size: 10px;">Follows approved plan task-by-task with granular verification steps.</p>
      </div>
    </div>
  </div>

  <!-- How It Works -->
  <div class="steps-row">
    <div class="step-card">
      <div class="step-num-badge">1</div>
      <h4>Explore In Read-Only</h4>
      <p>Grep and read relevant modules to understand existing patterns.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">2</div>
      <h4>Draft Concrete Plan</h4>
      <p>Break features into 2–5 minute testable tasks with file paths.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">3</div>
      <h4>User Confirmation</h4>
      <p>Never proceed to execution until human partner confirms the spec.</p>
    </div>
  </div>

  <!-- Keep in vs Keep out -->
  <div class="comparison-grid">
    <div class="keep-box keep-in">
      <div class="keep-title">&check; DO IN PLAN MODE</div>
      <p>&bull; Trace imports and existing dependencies</p>
      <p>&bull; Ask 1 clarifying question at a time</p>
      <p>&bull; Explicitly list non-goals and assumptions</p>
    </div>
    <div class="keep-box keep-out">
      <div class="keep-title">&cross; DON'T DO IN PLAN MODE</div>
      <p>&bull; Impulsively edit or write code</p>
      <p>&bull; Make speculative architectural guesses</p>
      <p>&bull; Generate giant unreviewed PR diffs</p>
    </div>
  </div>

  <!-- Terminal Prompt Callout -->
  <div class="prompt-terminal">
    <div class="prompt-tag">TRY THIS PROMPT</div>
    <div class="prompt-code">
      Enter plan mode: explore this repository, understand current abstractions, and propose an implementation plan for [feature] before touching any code.
    </div>
  </div>

  <div class="footer-bar">
    <div>Guide &bull; based on Boris Cherny's Claude Code setup thread &amp; VAS</div>
    <div class="counter">02 / 06</div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-boris-setup-2-planmode.png")


def build_slide_3():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>{get_boris_base_css()}</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-left">
      <span class="brand-spark">✻</span> Claude Code setup
    </div>
    <div class="brand-right">BORIS CHERNY SETUP &bull; 03 / 06</div>
  </div>

  <div class="hero-number-row">
    <div class="big-number">03</div>
    <div class="pills-column">
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-red"></span> Verification first</span>
        <span class="pill-val">/verify script</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-green"></span> Post-tool hooks</span>
        <span class="pill-val">typecheck &bull; lint</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-blue"></span> Hard evidence</span>
        <span class="pill-val">0 test failures</span>
      </div>
    </div>
  </div>

  <div class="title-section">
    <div class="main-title">Hooks &amp; Verification</div>
    <div class="main-subtitle">Never trust agent claims without fresh test evidence.</div>
    <p class="intro-paragraph">
      An agent declaring "Task Complete!" is not proof that the code works. Boris sets up automated hooks that run linters and typecheckers after edits, plus a fast <code>/verify</code> command that executes unit tests before finishing.
    </p>
  </div>

  <!-- Diagram Visual -->
  <div class="visual-box">
    <div class="box-header"><span>✻</span> Continuous Quality Gate Flow</div>
    <div style="background: #0f172a; border-radius: 8px; padding: 12px; font-family: ui-monospace, monospace; font-size: 11px; color: #f8fafc; line-height: 1.5;">
      <p style="color: #38bdf8;">&gt; git commit &bull; triggered automated /verify hook</p>
      <p style="color: #94a3b8;">[1/3] Running TypeScript typecheck: <span style="color: #10b981; font-weight: bold;">tsc --noEmit &bull; 0 errors</span></p>
      <p style="color: #94a3b8;">[2/3] Running ESLint: <span style="color: #10b981; font-weight: bold;">eslint src/ &bull; 0 warnings</span></p>
      <p style="color: #94a3b8;">[3/3] Running Test Suite: <span style="color: #10b981; font-weight: bold;">pnpm test &bull; 34/34 passed in 1.4s</span></p>
      <p style="color: #10b981; margin-top: 4px; font-weight: bold;">&check; VERIFIED WITH EVIDENCE: Task ready for human sign-off</p>
    </div>
  </div>

  <!-- How It Works -->
  <div class="steps-row">
    <div class="step-card">
      <div class="step-num-badge">1</div>
      <h4>Hook On Edit</h4>
      <p>Trigger linter/formatter on each tool edit automatically.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">2</div>
      <h4>Run /verify</h4>
      <p>Single shell command running unit tests and typecheckers.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">3</div>
      <h4>Evidence First</h4>
      <p>Claim success ONLY when terminal exit code is 0 with 0 errors.</p>
    </div>
  </div>

  <!-- Keep in vs Keep out -->
  <div class="comparison-grid">
    <div class="keep-box keep-in">
      <div class="keep-title">&check; VERIFICATION RULES</div>
      <p>&bull; Run tests and read the actual exit code</p>
      <p>&bull; Check browser console for runtime warnings</p>
      <p>&bull; Inspect git diff before any commit</p>
    </div>
    <div class="keep-box keep-out">
      <div class="keep-title">&cross; RED FLAGS (STOP)</div>
      <p>&bull; Saying "Should work now" without running</p>
      <p>&bull; Assuming linter passing means tests pass</p>
      <p>&bull; Skipping checks because you feel confident</p>
    </div>
  </div>

  <!-- Terminal Prompt Callout -->
  <div class="prompt-terminal">
    <div class="prompt-tag">TRY THIS PROMPT</div>
    <div class="prompt-code">
      Add a rule to CLAUDE.md: "Before declaring any task done, run our test suite via pnpm test and confirm 0 errors. Never say 'Done' without fresh test output."
    </div>
  </div>

  <div class="footer-bar">
    <div>Guide &bull; based on Boris Cherny's Claude Code setup thread &amp; VAS</div>
    <div class="counter">03 / 06</div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-boris-setup-3-verification.png")


def build_slide_4():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>{get_boris_base_css()}</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-left">
      <span class="brand-spark">✻</span> Claude Code setup
    </div>
    <div class="brand-right">BORIS CHERNY SETUP &bull; 04 / 06</div>
  </div>

  <div class="hero-number-row">
    <div class="big-number">04</div>
    <div class="pills-column">
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-purple"></span> Subagent workers</span>
        <span class="pill-val">depth-1 isolated</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-blue"></span> Git worktrees</span>
        <span class="pill-val">clean branches</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-green"></span> Two-stage review</span>
        <span class="pill-val">spec + quality</span>
      </div>
    </div>
  </div>

  <div class="title-section">
    <div class="main-title">Subagents &amp; Worktrees</div>
    <div class="main-subtitle">Parallel execution without dirtying the main branch.</div>
    <p class="intro-paragraph">
      Large features overwhelm single context windows. Boris delegates subtasks to parallel subagents working in dedicated Git worktrees. Each worker focuses on one module, returns a concise diff, and passes two-stage code review.
    </p>
  </div>

  <!-- Diagram Visual -->
  <div class="visual-box">
    <div class="box-header"><span>✻</span> Subagent &bull; Worktree Architecture</div>
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-family: ui-monospace, monospace; font-size: 11px;">
      <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 10px;">
        <span style="color: #6366f1; font-weight: bold;">WORKTREE A: .git/worktrees/auth</span>
        <p style="color: #334155; margin-top: 4px;">Worker Agent &bull; Task 1</p>
        <p style="color: #64748b; font-size: 10px;">Implements JWT token validation. Runs local test suite. Outputs clean 30-line diff.</p>
      </div>
      <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 10px;">
        <span style="color: #0284c7; font-weight: bold;">WORKTREE B: .git/worktrees/ui</span>
        <p style="color: #334155; margin-top: 4px;">Worker Agent &bull; Task 2</p>
        <p style="color: #64748b; font-size: 10px;">Builds login dialog with 44pt touch targets. Runs Playwright visual screenshot.</p>
      </div>
    </div>
    <div style="font-size: 10.5px; color: #166534; font-weight: bold; margin-top: 8px; text-align: center;">
      Main Coordinator Agent &larr; Reviews both diffs &rarr; Merges into main branch
    </div>
  </div>

  <!-- How It Works -->
  <div class="steps-row">
    <div class="step-card">
      <div class="step-num-badge">1</div>
      <h4>Spawn Worktree</h4>
      <p>Create isolated branch directory via git worktree add.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">2</div>
      <h4>Delegate Task</h4>
      <p>Subagent executes single modular task with local tests.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">3</div>
      <h4>Two-Stage Review</h4>
      <p>Parent verifies Spec Compliance first, then Code Quality.</p>
    </div>
  </div>

  <!-- Keep in vs Keep out -->
  <div class="comparison-grid">
    <div class="keep-box keep-in">
      <div class="keep-title">&check; SUBAGENT BEST PRACTICES</div>
      <p>&bull; Clear file and task boundaries</p>
      <p>&bull; Depth-1 workers (subagents do not nest)</p>
      <p>&bull; Discard subagent noise; keep only diff</p>
    </div>
    <div class="keep-box keep-out">
      <div class="keep-title">&cross; AVOID</div>
      <p>&bull; Two subagents editing the same file</p>
      <p>&bull; Dumping 40k search tokens into main chat</p>
      <p>&bull; Merging without running review checklist</p>
    </div>
  </div>

  <!-- Terminal Prompt Callout -->
  <div class="prompt-terminal">
    <div class="prompt-tag">TRY THIS PROMPT</div>
    <div class="prompt-code">
      Dispatch a subagent in an isolated git worktree to implement [task]. Have it run tests locally and report a summary diff for review before merging.
    </div>
  </div>

  <div class="footer-bar">
    <div>Guide &bull; based on Boris Cherny's Claude Code setup thread &amp; VAS</div>
    <div class="counter">04 / 06</div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-boris-setup-4-subagents.png")


def build_slide_5():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>{get_boris_base_css()}</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-left">
      <span class="brand-spark">✻</span> Claude Code setup
    </div>
    <div class="brand-right">BORIS CHERNY SETUP &bull; 05 / 06</div>
  </div>

  <div class="hero-number-row">
    <div class="big-number">05</div>
    <div class="pills-column">
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-red"></span> Context Compaction</span>
        <span class="pill-val">/compact command</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-green"></span> Prune noisy rules</span>
        <span class="pill-val">clean memory</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-blue"></span> Prevent drift</span>
        <span class="pill-val">keep focus high</span>
      </div>
    </div>
  </div>

  <div class="title-section">
    <div class="main-title">Compact &amp; Prune</div>
    <div class="main-subtitle">Keep the context window lean to prevent reasoning drift.</div>
    <p class="intro-paragraph">
      Long coding sessions accumulate giant test outputs and resolved chats. Boris regularly triggers compaction to summarize older turns into high-signal takeaways while keeping CLAUDE.md rules sharp, avoiding "context bloat".
    </p>
  </div>

  <!-- Diagram Visual -->
  <div class="visual-box">
    <div class="box-header"><span>✻</span> Context Window Compaction Mechanics</div>
    <div style="background: #fdfaf6; border: 1px solid #fed7aa; border-radius: 8px; padding: 12px; font-family: ui-monospace, monospace; font-size: 11px; line-height: 1.5;">
      <div style="display: flex; justify-content: space-between; border-bottom: 1px dashed #fdba74; padding-bottom: 6px; margin-bottom: 6px;">
        <span style="color: #ea580c; font-weight: bold;">[Turns 1 &ndash; 38] Older History (160k tokens)</span>
        <span style="background: #ffedd5; color: #c2410c; padding: 2px 6px; border-radius: 4px; font-weight: bold;">&rarr; Summarized to 1.5k</span>
      </div>
      <p style="color: #78716c;">Key takeaways: Auth module refactored to Argon2; Database migrated to v2 schema.</p>
      <div style="display: flex; justify-content: space-between; margin-top: 8px; padding-top: 6px; border-top: 1px dashed #fdba74;">
        <span style="color: #16a34a; font-weight: bold;">[Turns 39 &ndash; 41] Active Working Context (20k tokens)</span>
        <span style="color: #15803d; font-weight: bold;">Kept Verbatim &check;</span>
      </div>
      <p style="color: #1c1917;">Current active file: src/services/auth.ts (editing line 84)</p>
    </div>
  </div>

  <!-- How It Works -->
  <div class="steps-row">
    <div class="step-card">
      <div class="step-num-badge">1</div>
      <h4>Budget Awareness</h4>
      <p>Watch session tokens. Compact when approaching context ceiling.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">2</div>
      <h4>Trigger /compact</h4>
      <p>LLM distills turns into structured architectural decisions.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">3</div>
      <h4>Prune CLAUDE.md</h4>
      <p>Remove obsolete rules that the team no longer follows.</p>
    </div>
  </div>

  <!-- Keep in vs Keep out -->
  <div class="comparison-grid">
    <div class="keep-box keep-in">
      <div class="keep-title">&check; HIGH SIGNAL CONTEXT</div>
      <p>&bull; Architectural decision log</p>
      <p>&bull; Active component file paths</p>
      <p>&bull; Relevant recent test failures</p>
    </div>
    <div class="keep-box keep-out">
      <div class="keep-title">&cross; PURGE DURING COMPACT</div>
      <p>&bull; 10,000 lines of passing pytest logs</p>
      <p>&bull; Resolved debates about old approaches</p>
      <p>&bull; Redundant copies of whole files</p>
    </div>
  </div>

  <!-- Terminal Prompt Callout -->
  <div class="prompt-terminal">
    <div class="prompt-tag">TRY THIS PROMPT</div>
    <div class="prompt-code">
      /compact: summarize our investigation so far, keep active file paths in working memory, and discard verbose tool outputs.
    </div>
  </div>

  <div class="footer-bar">
    <div>Guide &bull; based on Boris Cherny's Claude Code setup thread &amp; VAS</div>
    <div class="counter">05 / 06</div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-boris-setup-5-compaction.png")


def build_slide_6():
    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>{get_boris_base_css()}</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-left">
      <span class="brand-spark">✻</span> Claude Code setup
    </div>
    <div class="brand-right">BORIS CHERNY SETUP &bull; 06 / 06</div>
  </div>

  <div class="hero-number-row">
    <div class="big-number">06</div>
    <div class="pills-column">
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-green"></span> Progressive disclosure</span>
        <span class="pill-val">30-token YAML headers</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-orange"></span> Zero-NPX / Local</span>
        <span class="pill-val">no remote lag</span>
      </div>
      <div class="meta-pill">
        <span class="pill-label"><span class="dot-blue"></span> VAS Catalog</span>
        <span class="pill-val">5,778+ skills</span>
      </div>
    </div>
  </div>

  <div class="title-section">
    <div class="main-title">Skills &amp; Progressive Disclosure</div>
    <div class="main-subtitle">Load runbooks dynamically instead of bloating prompts.</div>
    <p class="intro-paragraph">
      Do not dump hundreds of guidelines into CLAUDE.md. Use modular <code>SKILL.md</code> playbooks from Vie Agentic Skill (VAS). The agent loads only lightweight 30-token YAML frontmatters at startup, resolving full instructions on-demand.
    </p>
  </div>

  <!-- Diagram Visual -->
  <div class="visual-box">
    <div class="box-header"><span>✻</span> On-Demand Progressive Disclosure Pipeline</div>
    <div style="background: #ffffff; border: 1px solid rgba(0,0,0,0.1); border-radius: 8px; padding: 12px; font-family: ui-monospace, monospace; font-size: 11px; line-height: 1.5;">
      <p style="color: #78716c;">[Turn 1 Startup] Only scans lightweight frontmatter index (30 tokens):</p>
      <p style="color: #0f172a; margin-left: 10px;">&bull; superpowers &bull; apple-design &bull; docker-expert &bull; systematic-debugging</p>
      <div style="background: #eff6ff; border-left: 3px solid #3b82f6; padding: 6px 10px; margin: 8px 0; border-radius: 0 6px 6px 0;">
        <span style="color: #1e40af; font-weight: bold;">User says: "Refactor Dockerfile for production"</span>
        <p style="color: #2563eb; font-size: 10.5px;">&rarr; Dynamically fetches skills/docker-expert/SKILL.md (1,200 tokens)</p>
      </div>
      <p style="color: #166534; font-weight: bold;">&check; Zero Context Window Bloat &bull; Full domain mastery on demand</p>
    </div>
  </div>

  <!-- How It Works -->
  <div class="steps-row">
    <div class="step-card">
      <div class="step-num-badge">1</div>
      <h4>Modular Files</h4>
      <p>Each skill is a self-contained folder with runbook and examples.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">2</div>
      <h4>Zero-NPX Link</h4>
      <p>Symlink skills directly into .claude/skills via ./vas install.</p>
    </div>
    <div class="step-card">
      <div class="step-num-badge">3</div>
      <h4>On-Demand Trigger</h4>
      <p>Agent loads full instructions only when matching task occurs.</p>
    </div>
  </div>

  <!-- Keep in vs Keep out -->
  <div class="comparison-grid">
    <div class="keep-box keep-in">
      <div class="keep-title">&check; SKILL BEST PRACTICES</div>
      <p>&bull; Clear trigger conditions in description</p>
      <p>&bull; Specific checklists &amp; red flag tables</p>
      <p>&bull; Tested with real agentic benchmarks</p>
    </div>
    <div class="keep-box keep-out">
      <div class="keep-title">&cross; AVOID</div>
      <p>&bull; Pasting 500-line guidelines into CLAUDE.md</p>
      <p>&bull; Forcing agent to read entire catalog at once</p>
      <p>&bull; Relying on external npx runtime shims</p>
    </div>
  </div>

  <!-- Terminal Prompt Callout -->
  <div class="prompt-terminal">
    <div class="prompt-tag">TRY THIS COMMAND</div>
    <div class="prompt-code">
      ./vas install superpowers using-superpowers systematic-debugging --target claude --mode link
    </div>
  </div>

  <div class="footer-bar">
    <div>Guide &bull; based on Boris Cherny's Claude Code setup thread &amp; VAS</div>
    <div class="counter">06 / 06</div>
  </div>
</body>
</html>"""
    render_html_to_png(CHROME, html, ASSETS_DIR / "carousel-boris-setup-6-skills.png")


def main():
    print(f"Rendering 6 Boris Cherny-style Editorial Infographic Carousel slides using Chrome: {CHROME}")
    build_slide_1()
    build_slide_2()
    build_slide_3()
    build_slide_4()
    build_slide_5()
    build_slide_6()
    print("✓ All 6 Boris Cherny setup slides successfully generated in assets/!")


if __name__ == "__main__":
    main()
