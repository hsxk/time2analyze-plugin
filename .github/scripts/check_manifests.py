#!/usr/bin/env python3
"""Consistency checks for the duplicated manifests and the skills folder.

Run from the plugin root:  python3 scripts/check_manifests.py
Exits non-zero on any problem so CI can gate on it.
"""
import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent.parent
errors = []


def load(rel):
    return json.loads((root / rel).read_text(encoding="utf-8"))


cc = load(".claude-plugin/plugin.json")
ag = load("plugin.json")
mk = load(".claude-plugin/marketplace.json")

for key in ("name", "version", "description", "license", "homepage"):
    if cc.get(key) != ag.get(key):
        errors.append(f"plugin.json and .claude-plugin/plugin.json differ on '{key}'")
if mk.get("version") != cc.get("version"):
    errors.append("marketplace.json version differs from .claude-plugin/plugin.json")
if load(".mcp.json") != load("mcp_config.json"):
    errors.append(".mcp.json and mcp_config.json differ")

dp = root / "directory-plugin"
if dp.exists():
    dp_cc = load("directory-plugin/.claude-plugin/plugin.json")
    for key in ("name", "version", "description", "license", "homepage", "privacyPolicyUrl", "repository"):
        if dp_cc.get(key) != cc.get(key):
            errors.append(f"directory-plugin/.claude-plugin/plugin.json differs from .claude-plugin/plugin.json on '{key}'")
    if load("directory-plugin/.mcp.json") != load(".mcp.json"):
        errors.append("directory-plugin/.mcp.json differs from .mcp.json")
    if not (dp / ".claude-plugin" / "icon.png").exists():
        errors.append("directory-plugin/.claude-plugin/icon.png is missing")
    allowed_ext = {".md", ".txt", ".json", ".yml", ".yaml", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ""}
    for f in sorted(dp.rglob("*")):
        if f.is_file():
            if f.suffix.lower() not in allowed_ext:
                errors.append(f"directory-plugin contains disallowed file type: {f.relative_to(dp)}")
            elif f.read_bytes()[:2] == b"#!":
                errors.append(f"directory-plugin contains executable shebang file: {f.relative_to(dp)}")
    dp_skills = sorted(p.name for p in (dp / "skills").iterdir() if p.is_dir())
    root_skills = sorted(p.name for p in (root / "skills").iterdir() if p.is_dir())
    if dp_skills != root_skills:
        errors.append(f"directory-plugin/skills ({dp_skills}) differs from skills/ ({root_skills})")

skill_dirs = sorted(p for p in (root / "skills").iterdir() if p.is_dir())
for d in skill_dirs:
    f = d / "SKILL.md"
    if not f.exists():
        errors.append(f"{d.name}: missing SKILL.md")
        continue
    text = f.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{d.name}: missing frontmatter")
        continue
    fm = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    if fm.get("name") != d.name:
        errors.append(f"{d.name}: frontmatter name '{fm.get('name')}' does not match folder")
    if len(fm.get("description", "")) > 1024:
        errors.append(f"{d.name}: description longer than 1024 characters")
    for ref in re.findall(r"`(references/[^`]+)`", text):
        if not (d / ref).exists():
            errors.append(f"{d.name}: referenced file {ref} not found")

WORD_NUMBERS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}
readme = (root / "README.md").read_text(encoding="utf-8")
m = re.search(
    r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+Specialist(?:\s+Japan|\s+&\s+Deliverable)\s+Skills",
    readme,
    re.I,
)
if not m:
    errors.append("README.md missing '<N> Specialist ... Skills' heading")
else:
    raw_count = m.group(1).lower()
    declared = int(raw_count) if raw_count.isdigit() else WORD_NUMBERS[raw_count]
    if declared != len(skill_dirs):
        errors.append(f"README says {declared} skills but skills/ has {len(skill_dirs)}")

server_mock = root / "evals/mocks/time2analyze-edinet/_server.md"
if server_mock.exists():
    sm_text = server_mock.read_text(encoding="utf-8")
    tm = re.search(r"^tools:\s*\[([^\]]+)\]", sm_text, re.M)
    if tm:
        mock_tools = {t.strip() for t in tm.group(1).split(",") if t.strip()}
        for d in skill_dirs:
            text = (d / "SKILL.md").read_text(encoding="utf-8")
            for tool in re.findall(r"`((?:get|search|list|compare|screen|resolve|lookup|explain)_[a-z0-9_]+)`", text):
                if tool not in mock_tools:
                    errors.append(f"{d.name}: references tool '{tool}' missing from _server.md mock")

if errors:
    print("\n".join(f"ERROR: {e}" for e in errors))
    sys.exit(1)
print(f"OK: manifests consistent, {len(skill_dirs)} skills checked")
