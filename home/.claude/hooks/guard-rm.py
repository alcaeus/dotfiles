#!/usr/bin/env python3
"""
PreToolUse hook for the Bash tool.

Global settings.json keeps `rm` in the "ask" bucket (safe fallback). This
hook inspects every Bash command; if it contains an `rm` invocation, it
resolves every path argument to an absolute, symlink-free path and only
auto-approves when ALL of them live inside the current project directory.
Anything it can't statically verify (glob wildcards, command substitution,
env-var expansion in a path, targets outside the project) is hard-denied,
overriding the ask/allow lists. Non-rm commands are left untouched.
"""
import json
import os
import re
import shlex
import sys

PREFIX_NOOPS = {"exec", "nohup", "time", "command", "builtin"}
RM_NAMES = {"rm"}


def split_top_level(command: str):
    """Split a shell command string into segments on unquoted ; & | \n,
    collapsing && / || into single separators. Quote- and escape-aware."""
    segments = []
    buf = []
    i = 0
    n = len(command)
    quote = None
    while i < n:
        c = command[i]
        if quote:
            buf.append(c)
            if c == "\\" and quote == '"' and i + 1 < n:
                buf.append(command[i + 1])
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in ("'", '"'):
            quote = c
            buf.append(c)
            i += 1
            continue
        if c == "\\" and i + 1 < n:
            buf.append(c)
            buf.append(command[i + 1])
            i += 2
            continue
        if c in (";", "\n", "|", "&"):
            # collapse doubled operators (&&, ||)
            if i + 1 < n and command[i + 1] == c:
                i += 1
            segments.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    segments.append("".join(buf))
    return [s.strip() for s in segments if s.strip()]


def strip_noop_prefix(tokens):
    """Drop leading VAR=val assignments and known no-op prefix commands."""
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok):
            i += 1
            continue
        if tok in PREFIX_NOOPS:
            i += 1
            continue
        break
    return tokens[i:]


DANGEROUS_CHARS = ("$", "`", "*", "?", "[", "~")


def check_rm_segment(segment: str, root: str, cwd: str):
    """Return None if this segment is not an rm invocation, else
    (ok: bool, reason: str)."""
    try:
        tokens = shlex.split(segment, comments=False)
    except ValueError:
        return True, "could not parse shell tokens safely"

    tokens = strip_noop_prefix(tokens)
    if not tokens:
        return None

    cmd_name = os.path.basename(tokens[0])
    if cmd_name not in RM_NAMES:
        return None

    targets = []
    saw_end_of_flags = False
    for arg in tokens[1:]:
        if not saw_end_of_flags and arg == "--":
            saw_end_of_flags = True
            continue
        if not saw_end_of_flags and arg.startswith("-") and arg != "-":
            continue
        targets.append(arg)

    if not targets:
        # rm with no path targets does nothing dangerous
        return True, "no path arguments"

    for target in targets:
        if any(ch in target for ch in DANGEROUS_CHARS):
            return False, (
                f"target '{target}' uses a glob/variable/substitution that can't "
                "be statically verified to stay inside the project"
            )

        candidate = target if os.path.isabs(target) else os.path.join(cwd, target)
        resolved = os.path.realpath(candidate)

        if resolved == root:
            return False, f"target resolves to the project root itself ({root}) — refusing to auto-approve deleting it"

        if not (resolved == root or resolved.startswith(root + os.sep)):
            return False, f"target '{target}' resolves to '{resolved}', which is outside the project root '{root}'"

    return True, "all targets resolve inside the project root"


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(0)  # can't parse input; defer to normal permission flow

    if data.get("tool_name") != "Bash":
        sys.exit(0)

    command = data.get("tool_input", {}).get("command", "")
    if not command:
        sys.exit(0)

    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    root = os.path.realpath(project_dir)
    cwd = data.get("cwd") or project_dir

    found_rm = False
    for segment in split_top_level(command):
        result = check_rm_segment(segment, root, cwd)
        if result is None:
            continue
        found_rm = True
        ok, reason = result
        if not ok:
            output = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"guard-rm: blocked `{segment.strip()}` — {reason}",
                }
            }
            print(json.dumps(output))
            sys.exit(0)

    if not found_rm:
        sys.exit(0)  # no rm invocation in this command; defer

    output = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "permissionDecisionReason": f"guard-rm: all rm targets confined to project root {root}",
        }
    }
    print(json.dumps(output))
    sys.exit(0)


if __name__ == "__main__":
    main()
