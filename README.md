# strip-base64-logs

Agent skill that strips long base64 payloads (embedded images and files) from log files using a reusable Python script.

Any field in `key=value` or JSON `"key": "value"` form whose value is at least 100 characters long (configurable) is treated as encoded binary content and replaced by a short literal marker (default: `<base64 file>`), preserving the field name (cleaned JSON stays valid). The original files are **never modified**: the cleaned copy is written next to each file with a `_no_base64` suffix.

Skill name: `strip-base64-logs`. Works with any compatible agent — OpenCode, Claude Code, Codex, Cursor, Windsurf and [70+ more](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) — through the [skills CLI](https://github.com/vercel-labs/skills) / [skills.sh](https://skills.sh).

## Install

Requires Node.js >= 22.20.

```
# Into the current project (interactive)
npx skills add carlosmca44/strip-base64-logs

# User-wide (available in all projects)
npx skills add carlosmca44/strip-base64-logs -g

# Target one agent and one skill, without prompts
npx skills add carlosmca44/strip-base64-logs --skill strip-base64-logs -a claude-code -y
```

Preview the skills in this repo without installing:

```
npx skills add carlosmca44/strip-base64-logs --list
```

## Use

Once installed, ask your agent naturally:

> «limpia el base64 de estos logs» · «clean the base64 out of these logs» · «these log files are huge because of embedded images, strip them»

The agent discovers and loads the `strip-base64-logs` skill, then runs the script.

### Direct use (without an agent)

```
# From a cloned copy of this repo:
python3 skills/strip-base64-logs/scripts/strip_base64.py app_logs.txt

# After installing with the skills CLI (shared copy):
python3 .agents/skills/strip-base64-logs/scripts/strip_base64.py app_logs.txt
```

The script accepts one or more files; it can be run from any directory using absolute or relative paths.

## Script options

| Flag | Description | Default |
| --- | --- | --- |
| `--min-length N` | Minimum base64 value length to strip | `100` |
| `--marker TEXT` | Text that replaces each base64 value | `<base64 file>` |
| `--suffix SUFFIX` | Suffix for the cleaned copy's file name | `_no_base64` |

Per file, the script prints a summary: number of replacements, sizes and line counts (input → output), and a verification line (`OK` = no long base64 content left). Exit code `1` if any given file does not exist.

## Repo layout

```
strip-base64-logs/
├── README.md
└── skills/
    └── strip-base64-logs/
        ├── SKILL.md                    # skill definition for the agent
        └── scripts/
            └── strip_base64.py         # cleaning tool
```

## Requirements

- Python 3 (standard library only, no external dependencies).
- Node.js >= 22.20 for `npx skills`.
