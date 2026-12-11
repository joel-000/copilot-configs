---
name: failure-diagnosis
description: 'Use for reported or encountered hook, pre-commit, CI, IDE, terminal or git-console, test, build, authentication or deployment failures; diagnose actual error output before proposing fixes.'
---

# Failure Diagnosis

1. Read the actual reported output first, using local logs such as `~/.cache/pre-commit/pre-commit.log`, or ask for it. Never guess or substitute your own reproduction for that output. Tie that output to the failing CI run, job and tested commit, or to the failing local revision and any uncommitted changes. Inspect the workflow, relevant called actions or wrapper used at that revision. Treat ambiguous "git console" reports as local IDE or terminal tooling before assuming a remote service.
2. Report authentication failures before investigating other causes. State only diagnoses that explain the reported error; label other findings unrelated or unverified.
3. Before changing code or setup, inspect relevant documentation, test configuration, fixtures and Compose files. Record the repository/worktree working directory, exact command, relevant non-secret configuration and tool versions, and expected versus actual result. Keep environments, dependencies and build outputs in repository-supported locations.
4. Reproduce with the narrowest relevant command through the same wrapper when present (such as `pre-commit`, `uv run` or `make`), preserving dependency resolution and private-index authentication. Diagnose the failing layer. Preserve the documented test path, environments and shared services; never replace or remove them to make a command pass. Change failing tests or expectations only when the approved fix calls for it, not to make a run pass.

   If the command passes on a rerun with no changes since the failing run, report that the failure did not recur; do not treat it as proof of a fix.

5. Before attributing a test failure to a change, compare the same check on the pre-change baseline under equivalent configuration and dependencies. If unavailable, report regression status as unverified.
6. For repeated deployed failures, gather concrete URLs, output and logs (a temporary diagnostic job is acceptable), state the cause, then propose the fix. Never guess-fix.
7. After an approved fix, rerun the failing command and relevant broader checks. Report diagnostic overrides, focused versus full-suite results, and each applicable validation stage's observed outcome, including coverage generation, coverage import, analysis and quality gates. Validation failures do not authorise scope expansion.
