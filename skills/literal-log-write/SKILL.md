---
name: literal-log-write
description: "Use whenever you append a line to any log, CHANGELOG, HISTORY, or claims file from a shell, especially one holding a dollar amount: write it literally (quoted heredoc or single quotes) and read it back."
---
# Literal log write

Why: shell expands `$` inside double quotes, so money in a log line gets silently corrupted. For example, an unquoted dollar value like `<AMOUNT>` written with a `$` prefix inside double quotes gets expanded as a positional shell variable and silently corrupted. A wrong dollar figure in a log is a wrong fact for every bot that reads it.

Do:
1. Write any log, CHANGELOG, HISTORY, or claim line that holds `$`, a backtick, or `!` with a quoted heredoc or single quotes, never with `echo "..."`:
   ```
   cat >> FILE <<'EOF'
   2026-11-26 04:58 CT | ... | <AMOUNT> ...
   EOF
   ```
   or `printf '%s\n' 'line with <AMOUNT>' >> FILE`. Prefer a file-write tool over shell when you have one.
2. Never paste a whole shell command into the log; log only the line itself.
3. Read back the last line (`tail -n 1 FILE`) and check every dollar amount and number matches what you meant. If not, append a correction line; never rewrite history.

Don't: build a log line from a double-quoted string, or trust a write you did not read back.
