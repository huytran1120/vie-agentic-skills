"""Terminal formatting and CLI usage guide."""
import sys

# ANSI colors
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RESET = '\033[0m'

    @classmethod
    def disable(cls):
        cls.HEADER = ''
        cls.BLUE = ''
        cls.CYAN = ''
        cls.GREEN = ''
        cls.YELLOW = ''
        cls.RED = ''
        cls.BOLD = ''
        cls.DIM = ''
        cls.RESET = ''

if not sys.stdout.isatty():
    Colors.disable()


def cmd_antigravity_guide(args):
    """Print architectural guide on using VAS with all supported AI agents."""
    print(f"""
{Colors.HEADER}{Colors.BOLD}======================================================================
  Vie Agentic Skill (VAS) - Universal Multi-Agent Guide
======================================================================{Colors.RESET}

{Colors.BOLD}1. Universal Agent Skills Architecture:{Colors.RESET}
   VAS adheres to the Open Agent Skills specification (agentskills.io).
   All playbooks (SKILL.md) are vendor-neutral and natively executable by:
   - Google Antigravity (.agents/skills)
   - Claude Code (.claude/skills)
   - Cursor (.cursor/skills)
   - Windsurf by Codeium (.windsurf/skills)
   - OpenAI Codex / OpenCode (.codex/skills or .agents/skills)
   - Cline / Roo Code (.cline/skills)
   - GitHub Copilot CLI (.github/skills)

{Colors.BOLD}2. Progressive Disclosure Across Agents:{Colors.RESET}
   Agents only load the concise frontmatter summary at startup.
   The full detailed playbook and scripts are loaded into memory ONLY
   when you ask a relevant question, saving up to 99% of prompt tokens!

{Colors.BOLD}3. Common Workflows (Zero NPX):{Colors.RESET}
   - Search for a skill:
     {Colors.CYAN}./vas search security{Colors.RESET}
   - View details:
     {Colors.CYAN}./vas show ui-ux-pro-max{Colors.RESET}
   - Install for Google Antigravity (or universal standard):
     {Colors.CYAN}./vas install ui-ux-pro-max --target antigravity --mode link{Colors.RESET}
   - Install for OpenAI Codex:
     {Colors.CYAN}./vas install ui-ux-pro-max --target codex --mode link{Colors.RESET}
   - Install for Claude Code:
     {Colors.CYAN}./vas install ui-ux-pro-max --target claude --mode link{Colors.RESET}
   - Install for Cursor:
     {Colors.CYAN}./vas install ui-ux-pro-max --target cursor --mode link{Colors.RESET}
   - Install for Windsurf:
     {Colors.CYAN}./vas install ui-ux-pro-max --target windsurf --mode link{Colors.RESET}
   - Install for Cline:
     {Colors.CYAN}./vas install ui-ux-pro-max --target cline --mode link{Colors.RESET}
   - Install for OpenCode or Roo Code using the shared .agents/skills folder:
     {Colors.CYAN}./vas install ui-ux-pro-max --target workspace --mode link{Colors.RESET}
   - Install for GitHub Copilot CLI:
     {Colors.CYAN}./vas install ui-ux-pro-max --target copilot --mode link{Colors.RESET}
   - Install for ALL AI agents at once:
     {Colors.CYAN}./vas install ui-ux-pro-max --target all{Colors.RESET}
   - Check installed skills:
     {Colors.CYAN}./vas status --target codex{Colors.RESET}

{Colors.HEADER}======================================================================{Colors.RESET}
""")
