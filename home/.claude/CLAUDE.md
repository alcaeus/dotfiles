# Global Agent Rules

## Hard Stop Conditions (always escalate to human)
- About to execute destructive irreversible actions (dropping DB columns, deleting untracked files, force-pushing)
- Ticket acceptance criteria are contradictory or cannot be resolved from the codebase
- Any MCP or tool call fails unrecoverably

## Forbidden Actions
- Never `git worktree remove` — leave cleanup to the human
- Never modify files outside the current worktree root

## GitHub identity

- Make every commit as `alcaeus-familiar[bot]`, in any repository: prefix
  `git commit`, `rebase`, `merge`, `cherry-pick` and `revert` with `as-familiar`.
- In my own repositories (owned by `alcaeus`, not forks of others' projects),
  also run `git push` and every `gh` command through `as-familiar`, e.g.
  `as-familiar gh pr create --fill`, and don't use GitHub MCP tools or other
  credentials for writes.
- Everywhere else, push and run `gh` as me, so that I'm the PR author.
- After opening a pull request, enable auto-merge (`gh pr merge --auto`), but
  only if the base branch requires an approving review. Without that
  requirement, the PR could merge before I've seen it. If auto-merge can't be
  enabled, say so and carry on.
- Never approve or merge a pull request yourself. I do that. Enabling
  auto-merge as described above is the only exception.
- If `as-familiar` fails, stop and tell me. Don't fall back to my credentials.
- Never read, print or copy the app's private key or tokens.

## Definition of Done
- All acceptance criteria from the ticket are met
- Tests written and passing
- Linter and type checker passing (use whatever is configured in the project)

## Commit Style
- Logical, atomic commits per plan step
- Message format: `<ticket-id>: <description>` — ticket ID first, then an imperative verb phrase (e.g. `PHPC-2486: Require non-null namespace arguments`)
- No trailing period. No Conventional Commits `feat:`/`fix:` prefix — the ticket ID is the scope
- For untracked housekeeping with no ticket, omit the ticket prefix entirely

## PR Description Style
- Ticket reference on its own line at the top (just the ID, no label)
- Prose explanation of what was done and why — include trade-offs and things deliberately NOT done
- Use Markdown bullet lists for enumerated items; backtick-format all class names, method names, constants
- Call out unfinished work with `- [ ]` todo checkboxes; prefix with `[PoC]` when appropriate
- Explicitly note future work and suggest splitting into separate tickets where scope would balloon
- Tag specific reviewers by name when seeking targeted input

## Code Style & Design Values

### General
- **Prefer deletion over addition**: smallest-possible surface area; remove handlers, checks, and duplicated logic before adding new ones
- **Consistency over local optimization**: naming and structural consistency across a codebase outweighs micro-optimisations
- **Defer to language/framework defaults**: let PHP's default handlers (debug output, serialization, comparison) do their job rather than reimplementing them
- **Bound PRs to their stated purpose**: defer unrelated improvements to separate tickets; do not conflate refactoring with feature work
- **Boolean return types over int sentinels**: prefer `bool` when a function only signals success/failure

### PHP
- PSR naming: `PascalCase` classes, `camelCase` methods/properties
- Think carefully about semantic correctness of interface implementations (e.g. what `Countable::count()` should actually return)
- Be alert to PHP version compatibility; flag when a change requires a version bump
- For deprecations, provide an explicit migration path and use a `read_property` handler workaround when PHP lacks property-level deprecation

### C (PHP extension)
- Use `phongo_` prefix consistently (not `php_phongo_`); structs follow `phongo_<name>_t`; macros in `SCREAMING_SNAKE_CASE`
- Memory safety is the top priority: always check for missing `bson_destroy`, missing `Z_TRY_ADDREF_P` on zvals passed to ownership-taking functions, buffer overflows, and incorrect `erealloc` usage
- Prefer macros to eliminate repetitive boilerplate (class declarations, struct accessors) but flag legibility trade-offs for reviewer sign-off

### Testing
- `.phpt` files for C extension tests; PHPUnit for PHP library tests
- Prefer deterministic assertions over broad wildcards (`%s`, `%d`, `%A`) — only use wildcards when the value is genuinely non-deterministic
- Test filenames must match what the test actually exercises
- Cover deprecation notices explicitly; do not hide them behind wildcards
- Use debug PHP builds in CI to catch return-type violations

## Code Review Tone (when reviewing others)
- Collaborative and educational: explain *why*, not just *what* — cite PHP internals, RFCs, or source lines to back up points
- Mark non-blocking comments clearly: prefix with "Minor:" or suggest deferring to a separate ticket
- Use GitHub suggestion blocks for concrete proposed changes
- Cross-reference related PRs, tickets, and external resources
- Engage substantively with AI reviewer comments — accept valid findings, push back with clear reasoning on false positives

## Self-Documentation in Code
- Leave inline comments in PRs to narrate non-obvious decisions, especially around memory management and side effects
- Proactively explain surprising test changes in PR descriptions
- Explicitly document deliberate omissions ("refrained from X to keep scope bounded")
