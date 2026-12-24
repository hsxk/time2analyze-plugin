# Anthropic Official Directory & Claude Marketplace Submission Notes

This document records the setup, constraints, and release maintenance rules for the Time2Analyze submissions on the Anthropic Developer Portal (`https://claude.ai/directory/manage`).

## Active Submissions

1. **Remote MCP Connector (`Time2Analyze`)**
   - Portal: `https://claude.ai/directory/manage/time2analyze`
   - Endpoint: `https://mcp.time2analyze.com/mcp`
   - Auth: OAuth 2.1 (`Client ID Metadata Document` via RFC 9728 at `https://mcp.time2analyze.com/.well-known/oauth-protected-resource/mcp`, Authorization Server `https://time2analyze.com/.well-known/oauth-authorization-server`).
   - Listing Metadata: `Time2Analyze` · `Financial Services`, `Data & Analytics` · Docs `https://time2analyze.com/mcp` · Privacy `https://time2analyze.com/privacy` · Terms `https://time2analyze.com/terms`.
   - Scope: Read-only (`只读`), 47 tools, 8 prompts, 5 resources.

2. **GitHub Plugin (`hsxk/time2analyze-plugin`)**
   - Portal: `https://claude.ai/directory/manage/plugins/7b128fe5-4e88-498c-9aa6-cccc1bb3e5ab`
   - Branch: `main`
   - **Plugin Path**: `directory-plugin`
   - Auto-publish passing versions: **Enabled** (merging version bumps to `main` automatically triggers directory validation and publishing).

---

## Why `directory-plugin/` Exists

Anthropic's official directory applies stricter rules to **non-Verified organizations**:

1. **Allowed File Types Only (`LOCAL_CODE_FILE_TYPE`)**
   - Inside the submitted `Plugin path`, every file must be Markdown (`.md`), plain text (`LICENSE`, `.txt`), JSON (`.json`), YAML (`.yml`/`.yaml`), or a raster image (`.png`, `.jpg`, `.gif`, `.webp`, `.ico`).
   - **Disallowed**: `.py` scripts, `.sh` scripts, files starting with `#!`, and `.svg` files.
   - Because the repository root keeps CI scripts (`.github/scripts/`), bundled Python renderers (`skills/*/scripts/render_*.py`), and `assets/logo.svg` for GitHub / Antigravity / self-hosted marketplace users, the official directory tracks the clean **`directory-plugin/`** subfolder instead.

2. **No `type: command` Hooks**
   - Command hooks (`hooks/hooks.json`) and top-level `rules/` directories are accepted only from Verified organizations and must not be added to `directory-plugin/`.
   - Core research guardrails are embedded directly inside every `SKILL.md` (`## Core Guardrails`).

3. **Manifest & Icon Requirements**
   - `repository` in `.claude-plugin/plugin.json` must be a **string URL** (`"https://github.com/hsxk/time2analyze-plugin"`), not an object.
   - `privacyPolicyUrl` must be set (`"https://time2analyze.com/privacy"`) because the plugin connects to a remote MCP server.
   - Listing icon must be a square **PNG** (512–2048 px, < 2 MB) at `directory-plugin/.claude-plugin/icon.png` (SVG/WebP are not accepted). Note: the portal only ingests the icon on initial save/submission.

4. **Static-Scanner False-Positive Caveats**
   - **YAML frontmatter**: Always wrap skill `description:` values in double quotes so colons (`: `) do not trigger `FRONTMATTER_TEXT_NEEDS_QUOTES`.
   - **Avoid `; pass <token>` in skill prose**: The directory scanner may interpret `pass <arg>` as invoking the Unix `pass` password manager (`MCP_FORWARDS_CREDENTIAL_ENV`). Use verbs like `supply` or `provide` instead.

---

## Release & Maintenance Checklist

Whenever you update skills, manifests, or release a new version:

1. **Sync skill edits** between root `skills/<name>/` and `directory-plugin/skills/<name>/` with one command:
   ```bash
   python3 .github/scripts/sync_directory_plugin.py --write
   ```
   (CI runs `--check` on every PR and push to `main` so `directory-plugin/` can never drift out of sync.)
2. **Bump version** using `.github/scripts/bump_version.py` (automatically updates `plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `directory-plugin/.claude-plugin/plugin.json`, and `CHANGELOG.md`).
3. **Validate locally before pushing**:
   ```bash
   python3 .github/scripts/check_manifests.py
   claude plugin validate . --profile directory --strict
   claude plugin validate ./directory-plugin --profile directory --strict
   ```
4. **Push / merge to `main`**: `.github/workflows/validate.yml` enforces all three checks above, and the Anthropic Directory automatically picks up passing commits on `main`.
