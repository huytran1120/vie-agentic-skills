"""Command-line syntax and argument validation."""
import argparse

from .memory import register as register_memory


def build_parser(commands):
    TARGET_CHOICES = [
        "workspace", "antigravity", "claude", "cursor",
        "windsurf", "codex", "cline", "copilot", "gemini",
        "global", "global-agents", "all"
    ]

    parser = argparse.ArgumentParser(
        prog="vas",
        description="Vie Agentic Skill (VAS) - Universal AI Agent Skills Manager (Zero NPX)"
    )
    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")

    # search
    p_search = subparsers.add_parser("search", help="Search skills by keyword")
    p_search.add_argument("query", help="Keyword to search for")
    p_search.add_argument("--limit", type=int, default=20, help="Max results to display (default: 20)")
    p_search.set_defaults(func=commands["search"])

    # list
    p_list = subparsers.add_parser("list", help="List skills with optional filters")
    p_list.add_argument("--category", "-c", help="Filter by category")
    p_list.add_argument("--tag", "-t", help="Filter by tag")
    p_list.add_argument("--limit", "-l", type=int, default=50, help="Max skills to show (default: 50)")
    p_list.set_defaults(func=commands["list"])

    # show / info
    p_show = subparsers.add_parser("show", aliases=["info"], help="Display skill details and preview")
    p_show.add_argument("skill_id", help="Exact skill ID")
    p_show.set_defaults(func=commands["show"])

    # categories
    p_cats = subparsers.add_parser("categories", help="List all skill categories")
    p_cats.set_defaults(func=commands["categories"])

    # tags
    p_tags = subparsers.add_parser("tags", help="List popular skill tags")
    p_tags.add_argument("--limit", type=int, default=50, help="Max tags to display")
    p_tags.set_defaults(func=commands["tags"])

    # install
    p_packs = subparsers.add_parser("packs", help="List starter packs for install --pack")
    p_packs.add_argument("--lang", choices=("en", "vi"), default="en")
    p_packs.set_defaults(func=commands["packs"])

    p_install = subparsers.add_parser("install", help="Install skills for AI agents (Antigravity, Claude, Cursor, Codex, Windsurf, Cline, Copilot)")
    p_install.add_argument("skill_ids", nargs="*", help="Skill ID(s) to install")
    p_install.add_argument("--target", choices=TARGET_CHOICES, default="workspace",
                           help="Target AI agent: workspace, antigravity, claude, cursor, windsurf, codex, cline, copilot, all (default: workspace -> .agents/skills)")
    p_install.add_argument("--mode", choices=["copy", "link"], default="link",
                           help="Installation mode: link (symlink, zero disk space, auto updates) or copy (default: link)")
    p_install.add_argument("--global", dest="is_global", action="store_true",
                           help="Install globally in user's home directory for the selected target")
    p_install.add_argument("--dest", help="Custom destination directory")
    p_install.add_argument("--pack", help="Install a curated starter pack, e.g. frontend-ui")
    p_install.add_argument("--category", "-c", help="Install all skills in this category")
    p_install.add_argument("--tag", "-t", help="Install all skills with this tag")
    p_install.add_argument("--all", action="store_true", help="Install ALL catalog skills")
    p_install.set_defaults(func=commands["install"])

    # uninstall / remove
    p_uninst = subparsers.add_parser("uninstall", aliases=["remove"], help="Uninstall skills from target agent")
    p_uninst.add_argument("skill_ids", nargs="+", help="Skill ID(s) to uninstall")
    p_uninst.add_argument("--target", choices=TARGET_CHOICES, default="workspace")
    p_uninst.add_argument("--global", dest="is_global", action="store_true",
                          help="Uninstall from user's global config directory for the selected target")
    p_uninst.add_argument("--dest", help="Custom destination directory")
    p_uninst.set_defaults(func=commands["uninstall"])

    # status
    p_status = subparsers.add_parser("status", help="Show installed skills for target agent")
    p_status.add_argument("--target", choices=TARGET_CHOICES, default="workspace")
    p_status.add_argument("--global", dest="is_global", action="store_true",
                          help="Inspect user's global directory for the selected target")
    p_status.add_argument("--dest", help="Custom destination directory")
    p_status.set_defaults(func=commands["status"])

    doctor = subparsers.add_parser("doctor", help="Inspect a local project and recommend skills (read-only)")
    doctor.add_argument("path", nargs="?", default=".", help="Project root (default: current directory)")
    doctor.add_argument("--target", default="workspace",
                        choices=[name for name in TARGET_CHOICES if name not in ("all", "global", "global-agents")],
                        help="Workspace target for recommendations (default: workspace)")
    doctor.add_argument("--lang", choices=("en", "vi"), default="en")
    doctor.add_argument("--explain", action="store_true", help="Show evidence and missing skills per pack")
    doctor.add_argument("--json", action="store_true", help="Print the full report as JSON")
    doctor.add_argument("--strict", action="store_true", help="Exit 1 if diagnostics find problems")
    doctor.set_defaults(func=commands["doctor"])

    register_memory(subparsers)

    # init
    p_init = subparsers.add_parser("init", help="Initialize workspace for AI agents")
    p_init.set_defaults(func=commands["init"])

    # sync
    p_sync = subparsers.add_parser("sync", help="Rebuild skills_index.json")
    p_sync.set_defaults(func=commands["sync"])

    # guide
    p_guide = subparsers.add_parser("guide", help="Multi-agent integration guide")
    p_guide.set_defaults(func=commands["antigravity_guide"])
    return parser
