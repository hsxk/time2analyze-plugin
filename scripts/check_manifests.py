#!/usr/bin/env python3
"""Consistency checks for the duplicated manifests and the skills folder.

Run from the plugin root:  python3 scripts/check_manifests.py
Exits non-zero on any problem so CI can gate on it.
"""
import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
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

readme = (root / "README.md").read_text(encoding="utf-8")
m = re.search(r"(\d+) Specialist Japan Skills", readme)
if m and int(m.group(1)) != len(skill_dirs):
    errors.append(f"README says {m.group(1)} skills but skills/ has {len(skill_dirs)}")

if errors:
    print("\n".join(f"ERROR: {e}" for e in errors))
    sys.exit(1)
print(f"OK: manifests consistent, {len(skill_dirs)} skills checked")
