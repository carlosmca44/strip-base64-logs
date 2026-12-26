---
name: strip-base64-logs
description: Strip long base64 payloads (embedded images/files) from log files in key=value or JSON format, replacing each value with a short marker while preserving field names, line counts and JSON validity. Use when log files are huge because of base64 blobs, or when the user asks to clean, strip, or remove base64 content from logs to make them readable or smaller.
---

# Strip Base64 from Log Files

Reusable tool: **do not recreate the cleaner** — run the script included in
this skill (`scripts/strip_base64.py`). Paths inside this skill are relative
to the directory containing this `SKILL.md`.

## Workflow

1. Identify the log file(s) to clean (ask the user if unclear). It is safe
   to run against the original files: the script never modifies them.
2. Run the script (adjust the path to this skill's real directory):

   ```bash
   python3 scripts/strip_base64.py <file.txt> [other_file.txt ...]
   ```

3. For each file, the script writes a cleaned copy next to the original
   (`<name>_no_base64.txt`) and prints a summary: replacements, sizes,
   line counts, and a verification line.
4. Report the summary to the user and point them to the cleaned file.
   The original files are left untouched.

## Options

| Flag | Description | Default |
|------|-------------|---------|
| `--min-length N` | Minimum base64 value length to strip | `100` |
| `--marker TEXT` | Text that replaces each base64 value | `<base64 file>` |
| `--suffix SUFFIX` | Suffix for the cleaned copy's file name | `_no_base64` |

Examples:

```bash
# Clean a single log:
python3 scripts/strip_base64.py app_logs.txt

# Clean multiple logs, raising the threshold to 200 characters:
python3 scripts/strip_base64.py logs/*.txt --min-length 200

# Use a custom marker:
python3 scripts/strip_base64.py app_logs.txt --marker '<b64>'
```

## How it works

- **Detection**: any field whose value is a base64-like string (`A–Z`,
  `a–z`, `0–9`, `+`, `/`, with optional `==` padding) and at least
  `--min-length` characters long. Both `field=value` and JSON
  `"field": "value"` forms are matched (e.g. `image=`, `attachment=`,
  `document=`); field names may contain letters, digits, `_`, `-` and `.`.
- **JSON stays valid**: the opening quote is kept in the replacement, so
  `"field": "/9j/4AAQ..."` becomes `"field": "<base64 file>"` and the
  document still parses as JSON.
- **Replacement**: the value is replaced by the marker; the field name and
  the `=` are preserved.
- **Binary (byte-level) I/O**: the rest of the log is copied byte for byte,
  so the original line endings (CRLF, LF, …) are preserved and the line
  count does not change.
- **Verification**: after writing, the script re-scans the output; `OK`
  means no long base64 fragment remains. If a `WARNING` appears, the output
  still contains undetected base64 and must be reviewed manually.
- **Exit code**: `0` on success; `1` if any given file does not exist.

## Notes

- The 100-character threshold is conservative: normal log values (IDs,
  dates, emails, short tokens) are always shorter. If the logs contain
  legitimate long tokens (e.g. JWTs of several hundred characters), raise
  `--min-length`.
- Do not run the script again on an already-cleaned file (e.g.
  `app_logs_no_base64.txt`): it would produce
  `app_logs_no_base64_no_base64.txt`. Always use the original log.
- Typical result: a ~2–3 MB log with embedded images is reduced to ~40–100 KB.
