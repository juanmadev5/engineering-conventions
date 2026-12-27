#!/usr/bin/env python3
"""Compose, diff, sync, and verify engineering-conventions rules in a target project.

Standard library only (Python 3.9+). Works identically with any AI coding agent or CLI.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
RESOURCES_DIR = SKILL_DIR / "resources"
REPO_ROOT = SKILL_DIR.parent.parent.parent
MANIFEST_PATH = RESOURCES_DIR / "stacks.json"
ORIGIN_REL = Path("docs/conventions/base/.conventions-origin.json")
BASE_REL = Path("docs/conventions/base")

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
TODO_RE = re.compile(r"<TODO:[^>]+>")
# Part of AGENTS.md that belongs to the conventions; everything outside it belongs to the project
AGENTS_BLOCK_RE = re.compile(r"<!-- conventions:begin.*?<!-- conventions:end -->", re.S)
LEGACY_AGENTS_MSG = (
    "AGENTS.md has no conventions block, so its rules were NOT updated. Add a line "
    "'<!-- conventions:begin -->' above '## Always-on rules' and a line '<!-- conventions:end -->' "
    "below the 'Before doing X, read Y' table, then run 'sync' again."
)


def load_manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def git_output(args: list[str], cwd: Path = REPO_ROOT) -> str | None:
    try:
        res = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
        )
        return res.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def resolve_files(manifest: dict, stacks: list[str], rest_api: bool) -> list[str]:
    unknown = [s for s in stacks if s not in manifest["stacks"]]
    if unknown:
        valid = ", ".join(sorted(manifest["stacks"].keys()))
        sys.exit(f"Unknown stack(s): {', '.join(unknown)}. Valid stacks: {valid}")

    categories = []
    for stack in stacks:
        cat = manifest["stacks"][stack]["category"]
        if cat not in categories:
            categories.append(cat)

    needs_ui = any(manifest["categories"][cat]["ui"] for cat in categories)

    files: list[str] = []
    files.extend(manifest["global"]["always"])
    if needs_ui:
        files.extend(manifest["global"]["ui"])

    for cat in categories:
        cat_cfg = manifest["categories"][cat]
        files.extend(cat_cfg.get("shared", []))
        if rest_api and "restApi" in cat_cfg:
            files.extend(cat_cfg["restApi"])

    for stack in stacks:
        files.extend(manifest["stacks"][stack]["files"])

    # Deduplicate preserving order
    seen: set[str] = set()
    ordered: list[str] = []
    for item in files:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def format_link(path_from_base: str, label: str | None = None) -> str:
    if path_from_base == "../project.md":
        rel = "docs/conventions/project.md"
        label = label or "project.md"
    else:
        rel = f"docs/conventions/base/{path_from_base}"
        label = label or Path(path_from_base).name
    return f"[{label}]({rel})"


def render_agents_md(manifest: dict, stacks: list[str], rest_api: bool) -> str:
    template = (RESOURCES_DIR / "AGENTS.md.template").read_text(encoding="utf-8")

    categories: list[str] = []
    for stack in stacks:
        cat = manifest["stacks"][stack]["category"]
        if cat not in categories:
            categories.append(cat)

    # Checks section: links only, so the commands live in one place and `sync` keeps them current
    check_lines: list[str] = []
    for stack in stacks:
        cfg = manifest["stacks"][stack]
        main_link = format_link(f"{cfg['path']}/{cfg['main']}#static-analysis", "static analysis")
        test_link = format_link(f"{cfg['path']}/testing.md#stack", "tests")
        check_lines.append(f"- **{stack}**: {main_link} and {test_link}")
    checks_section = "\n".join(check_lines)

    # Triggers table
    trigger_rows: list[str] = []

    def add_trigger(task: str, targets: list[str]) -> None:
        links = ", ".join(format_link(t) for t in targets)
        trigger_rows.append(f"| {task} | {links} |")

    for trig in manifest["global"]["triggers"]:
        add_trigger(trig["task"], trig["read"])

    for cat in categories:
        cat_cfg = manifest["categories"][cat]
        for trig in cat_cfg.get("triggers", []):
            add_trigger(trig["task"], trig["read"])
        if rest_api:
            for trig in cat_cfg.get("restApiTriggers", []):
                add_trigger(trig["task"], trig["read"])

    for stack in stacks:
        cfg = manifest["stacks"][stack]
        p = cfg["path"]
        add_trigger(f"Placing files or writing {stack} code (folder tree, file names, tooling)", [f"{p}/{cfg['main']}"])
        add_trigger(f"Writing {stack} tests", [f"{p}/testing.md"])
        add_trigger(f"Error handling & logging ({stack})", [f"{p}/error-handling.md"])
        add_trigger(f"Code review checks ({stack})", [f"{p}/code-review.md"])
        add_trigger(f"Official docs lookup ({stack})", [f"{p}/sources.md"])

    rendered = template.replace("{{STACKS_LIST}}", ", ".join(f"`{s}`" for s in stacks))
    rendered = rendered.replace("{{CHECKS_SECTION}}", checks_section)
    rendered = rendered.replace("{{TRIGGERS_TABLE}}", "\n".join(trigger_rows))
    return rendered


def render_project_md(manifest: dict, stacks: list[str], rest_api: bool) -> str:
    template = (RESOURCES_DIR / "project.md.template").read_text(encoding="utf-8")

    categories: list[str] = []
    for stack in stacks:
        cat = manifest["stacks"][stack]["category"]
        if cat not in categories:
            categories.append(cat)

    # Questions section
    q_lines: list[str] = []
    seen_q: set[str] = set()
    for stack in stacks:
        for q in manifest["stacks"][stack].get("questions", []):
            if q not in seen_q:
                seen_q.add(q)
                q_lines.append(f"- **{q}** → `<TODO: answer>`")
    if "backend" in categories:
        q_lines.append(f"- **Exposes REST API**: `{'yes' if rest_api else 'no'}`")
    if not q_lines:
        q_lines.append("- None pending.")

    # Mechanical checks section
    checks: list[str] = []
    checks.extend(manifest["global"].get("mechanicalChecks", []))
    for cat in categories:
        checks.extend(manifest["categories"][cat].get("mechanicalChecks", []))
    for stack in stacks:
        checks.extend(manifest["stacks"][stack].get("mechanicalChecks", []))

    check_lines = [f"- [ ] {c}" for c in checks]

    rendered = template.replace("{{QUESTIONS_SECTION}}", "\n".join(q_lines))
    rendered = rendered.replace("{{MECHANICAL_CHECKS_SECTION}}", "\n".join(check_lines))
    return rendered


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy_base_files(target: Path, files: list[str], stacks: list[str], rest_api: bool) -> str:
    base_dir = target / BASE_REL
    if base_dir.exists():
        shutil.rmtree(base_dir)
    base_dir.mkdir(parents=True, exist_ok=True)

    file_hashes: dict[str, str] = {}
    for rel in files:
        src = REPO_ROOT / rel
        if not src.is_file():
            sys.exit(f"Source file missing in engineering-conventions: {rel}")
        dst = base_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        file_hashes[rel] = sha256_file(dst)

    commit = git_output(["rev-parse", "HEAD"]) or "unknown"
    origin = {
        "commit": commit,
        "stacks": stacks,
        "restApi": rest_api,
        "files": file_hashes,
    }
    origin_path = target / ORIGIN_REL
    origin_path.write_text(json.dumps(origin, indent=2) + "\n", encoding="utf-8")
    return commit


def agents_block(text: str) -> str | None:
    match = AGENTS_BLOCK_RE.search(text)
    return match.group(0) if match else None


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sync_agents_block(target: Path, manifest: dict, stacks: list[str], rest_api: bool) -> bool:
    """Regenerate the conventions block of AGENTS.md, keeping everything outside it.

    Returns False when the file has no block to update.
    """
    path = target / "AGENTS.md"
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    if agents_block(text) is None:
        return False
    new_block = agents_block(render_agents_md(manifest, stacks, rest_api))
    updated = AGENTS_BLOCK_RE.sub(lambda _: new_block, text, count=1)
    if updated != text:
        path.write_text(updated, encoding="utf-8")

    origin_path = target / ORIGIN_REL
    origin = json.loads(origin_path.read_text(encoding="utf-8"))
    origin["agentsBlock"] = text_sha256(new_block)
    origin_path.write_text(json.dumps(origin, indent=2) + "\n", encoding="utf-8")
    return True


def cmd_compose(args: argparse.Namespace) -> None:
    manifest = load_manifest()
    stacks = [s.strip() for s in args.stacks.split(",") if s.strip()]
    if not stacks:
        sys.exit("At least one stack must be specified with --stacks.")
    rest_api = not args.no_rest_api
    target = Path(args.target).resolve()
    target.mkdir(parents=True, exist_ok=True)

    files = resolve_files(manifest, stacks, rest_api)
    commit = copy_base_files(target, files, stacks, rest_api)

    created: list[str] = []
    skipped: list[str] = []

    outputs = {
        target / "AGENTS.md": render_agents_md(manifest, stacks, rest_api),
        target / "CONTRIBUTING.md": (RESOURCES_DIR / "CONTRIBUTING.md.template").read_text(encoding="utf-8"),
        target / "docs/conventions/project.md": render_project_md(manifest, stacks, rest_api),
    }

    for path, content in outputs.items():
        if path.exists() and not args.force_templates:
            skipped.append(path.relative_to(target).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            created.append(path.relative_to(target).as_posix())
    has_block = sync_agents_block(target, manifest, stacks, rest_api)

    print(f"Composed {len(files)} base notes into {target / BASE_REL} (source commit {commit[:7]}).")
    if created:
        print("Generated templates:", ", ".join(created))
    if skipped:
        print("Kept existing files (pass --force-templates to overwrite):", ", ".join(skipped))
    if not has_block:
        print(f"WARN: {LEGACY_AGENTS_MSG}")


def load_origin(target: Path) -> dict:
    origin_path = target / ORIGIN_REL
    if not origin_path.is_file():
        sys.exit(f"No conventions origin file found at {origin_path}. Run 'compose' first.")
    return json.loads(origin_path.read_text(encoding="utf-8"))


def cmd_diff(args: argparse.Namespace) -> None:
    manifest = load_manifest()
    target = Path(args.target).resolve()
    origin = load_origin(target)

    old_commit = origin["commit"]
    stacks = origin["stacks"]
    rest_api = origin.get("restApi", True)
    old_files_raw = origin.get("files", {})
    old_files = set(old_files_raw.keys() if isinstance(old_files_raw, dict) else old_files_raw)
    new_files = set(resolve_files(manifest, stacks, rest_api))

    head = git_output(["rev-parse", "HEAD"]) or "unknown"
    print(f"Target:  {target}")
    print(f"Stacks:  {', '.join(stacks)} (restApi={rest_api})")
    print(f"Origin:  {old_commit[:7]} -> HEAD {head[:7]}")

    added = sorted(new_files - old_files)
    removed = sorted(old_files - new_files)
    if added:
        print("\nNew notes for these stacks:")
        for f in added:
            print(f"  + {f}")
    if removed:
        print("\nRemoved notes for these stacks:")
        for f in removed:
            print(f"  - {f}")

    if old_commit == head and not added and not removed:
        print("\nUp to date with engineering-conventions HEAD.")
        return

    relevant = sorted(old_files | new_files)
    log_out = git_output(["log", "--oneline", f"{old_commit}..HEAD", "--", *relevant])
    if log_out:
        print("\nCommits affecting this project's notes:")
        print(log_out)
    else:
        print("\nNo upstream commits changed this project's notes.")

    diff_cmd = ["diff", "--stat" if not args.patch else "--patch", f"{old_commit}..HEAD", "--", *relevant]
    diff_out = git_output(diff_cmd)
    if diff_out:
        print("\nDiff:")
        print(diff_out)


def cmd_sync(args: argparse.Namespace) -> None:
    manifest = load_manifest()
    target = Path(args.target).resolve()
    origin = load_origin(target)

    stacks = origin["stacks"]
    rest_api = origin.get("restApi", True)
    old_files_raw = origin.get("files", {})
    old_files = set(old_files_raw.keys() if isinstance(old_files_raw, dict) else old_files_raw)
    new_files = resolve_files(manifest, stacks, rest_api)

    commit = copy_base_files(target, new_files, stacks, rest_api)
    print(f"Synced {len(new_files)} base notes in {target / BASE_REL} to commit {commit[:7]}.")
    if sync_agents_block(target, manifest, stacks, rest_api):
        print("Updated the conventions block of AGENTS.md; the rest of the file was kept.")
    else:
        print(f"WARN: {LEGACY_AGENTS_MSG}")
    print("Preserved CONTRIBUTING.md and docs/conventions/project.md.")

    added = sorted(set(new_files) - old_files)
    removed = sorted(old_files - set(new_files))
    if added or removed:
        print("Note list changed:")
        for f in added:
            print(f"  + {f}")
        for f in removed:
            print(f"  - {f}")


def gfm_slugify(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)
    return s.replace(" ", "-")


def cmd_verify(args: argparse.Namespace) -> None:
    target = Path(args.target).resolve()
    origin = load_origin(target)
    errors: list[str] = []
    warnings: list[str] = []

    base_dir = target / BASE_REL
    expected_raw = origin.get("files", {})
    expected_hashes: dict[str, str | None] = (
        expected_raw if isinstance(expected_raw, dict) else {f: None for f in expected_raw}
    )
    rest_api = origin.get("restApi", True)

    # 1. Check expected base files exist and match recorded SHA-256
    for rel, expected_sha in expected_hashes.items():
        p = base_dir / rel
        if not p.is_file():
            errors.append(f"Missing base file: {p.relative_to(target)}")
            continue
        if expected_sha and sha256_file(p) != expected_sha:
            errors.append(
                f"Base file edited locally (record deviations in AGENTS.md instead): {p.relative_to(target)}"
            )

    # Check the conventions block of AGENTS.md, and that no CLAUDE.md hides the file from Claude Code
    agents_path = target / "AGENTS.md"
    if agents_path.is_file():
        block = agents_block(agents_path.read_text(encoding="utf-8"))
        expected_block = origin.get("agentsBlock")
        if block is None and expected_block:
            errors.append("The conventions block of AGENTS.md was removed.")
        elif block is None:
            warnings.append(LEGACY_AGENTS_MSG)
        elif expected_block and text_sha256(block) != expected_block:
            errors.append("The conventions block of AGENTS.md was edited by hand; run 'sync' to restore it.")
    claude_files = [target / ".claude/CLAUDE.md"]
    for folder in (target, *target.parents):
        claude_files += [folder / "CLAUDE.md", folder / "CLAUDE.local.md"]
    present = [p for p in claude_files if p.is_file()]
    if present and not any("@AGENTS.md" in p.read_text(encoding="utf-8", errors="replace") for p in present):
        names = ", ".join(str(p) for p in present)
        warnings.append(f"Claude Code reads {names} instead of AGENTS.md. Delete it or add a line '@AGENTS.md' to it.")

    # 2. Collect all markdown files in AGENTS.md, CONTRIBUTING.md, docs/conventions/
    md_files: list[Path] = []
    for top in ("AGENTS.md", "CONTRIBUTING.md"):
        p = target / top
        if p.is_file():
            md_files.append(p)
        else:
            errors.append(f"Missing required root file: {top}")

    conv_dir = target / "docs/conventions"
    if conv_dir.is_dir():
        md_files.extend(sorted(conv_dir.rglob("*.md")))
    else:
        errors.append("Missing docs/conventions/ directory.")

    # Build heading map
    headings: dict[Path, set[str]] = {}
    for f in md_files:
        hs: set[str] = set()
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^#{1,6}\s+(.+)$", line)
            if m:
                hs.add(gfm_slugify(m.group(1)))
        headings[f.resolve()] = hs

    # 3. Validate all relative links stay inside target and resolve cleanly
    for f in md_files:
        text = f.read_text(encoding="utf-8")
        clean = re.sub(r"```.*?```", "", text, flags=re.S)
        for m in LINK_RE.finditer(clean):
            raw = m.group(1)
            if raw.startswith(("http://", "https://", "mailto:")):
                continue
            if raw.startswith("#"):
                if raw[1:] not in headings[f.resolve()]:
                    errors.append(f"Broken self-anchor in {f.relative_to(target)}: {raw}")
                continue
            path_part, _, anchor = raw.partition("#")
            dest = (f.parent / path_part).resolve()
            try:
                dest.relative_to(target)
            except ValueError:
                errors.append(f"Link escapes project root in {f.relative_to(target)}: {raw}")
                continue
            if not dest.exists():
                if not rest_api and dest.name == "rest-api-design.md" and str(f.relative_to(target)).startswith("docs/conventions/base/"):
                    continue
                errors.append(f"Broken link in {f.relative_to(target)}: {raw}")
                continue
            if anchor and dest.is_file() and dest in headings:
                if anchor not in headings[dest]:
                    errors.append(f"Broken anchor in {f.relative_to(target)}: {raw}")

    # 4. Check unresolved TODO placeholders in AGENTS.md and project.md
    for rel in ("AGENTS.md", "docs/conventions/project.md"):
        p = target / rel
        if p.is_file():
            todos = TODO_RE.findall(p.read_text(encoding="utf-8"))
            if todos:
                msg = f"Unresolved placeholders in {rel}: {', '.join(todos)}"
                if args.allow_todo:
                    warnings.append(msg)
                else:
                    errors.append(msg)

    for w in warnings:
        print(f"WARN: {w}")

    if errors:
        print("Verification failed:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    print(f"Verified {len(md_files)} convention files in {target}: all links, anchors, and base integrity checks passed.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compose, diff, sync, and verify engineering-conventions rules in a project."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_compose = sub.add_parser("compose", help="Copy base rules and generate project templates.")
    p_compose.add_argument("--target", required=True, help="Path to the target project root.")
    p_compose.add_argument(
        "--stacks",
        required=True,
        help="Comma-separated stack names (e.g. react,aspnet-core).",
    )
    p_compose.add_argument(
        "--no-rest-api",
        action="store_true",
        help="Omit 03-backend/rest-api-design.md for backend projects without a REST API.",
    )
    p_compose.add_argument(
        "--force-templates",
        action="store_true",
        help="Overwrite existing AGENTS.md, CONTRIBUTING.md, and docs/conventions/project.md.",
    )
    p_compose.set_defaults(func=cmd_compose)

    p_diff = sub.add_parser("diff", help="Show upstream rule changes since the target project's origin commit.")
    p_diff.add_argument("--target", required=True, help="Path to the target project root.")
    p_diff.add_argument("--patch", action="store_true", help="Show full git diff patch instead of --stat.")
    p_diff.set_defaults(func=cmd_diff)

    p_sync = sub.add_parser("sync", help="Update docs/conventions/base/ and the conventions block of AGENTS.md to HEAD.")
    p_sync.add_argument("--target", required=True, help="Path to the target project root.")
    p_sync.set_defaults(func=cmd_sync)

    p_verify = sub.add_parser("verify", help="Verify links, base file integrity, and resolved placeholders.")
    p_verify.add_argument("--target", required=True, help="Path to the target project root.")
    p_verify.add_argument(
        "--allow-todo",
        action="store_true",
        help="Warn instead of failing when <TODO: ...> placeholders remain.",
    )
    p_verify.set_defaults(func=cmd_verify)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
