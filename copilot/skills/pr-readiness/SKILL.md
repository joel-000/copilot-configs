---
name: pr-readiness
description: Use when assessing whether a change is ready for review or preparing a reviewer-facing pull request package.
---

# PR Readiness

Assess the current `git status`, including untracked files, and the current diff against the approved slice and acceptance criteria. Reuse current gate verdicts under `../../instructions/agent-topology.instructions.md`; request re-review only when the delta is material to that gate.

Do not stage, commit, push, open, update, or merge a pull request. Commit creation belongs to `git-commit`.

## Readiness checks

- Confirm scope, acceptance criteria, implementation, tests, applicable validation and documentation evidence, and quality/security gate evidence.
- Before PR push or opening, require full repository test-suite evidence: the exact command, passing result and tested revision matching the final revision, including any uncommitted changes. Missing or stale evidence prevents **ready** unless explicitly waived by the user.
- Identify required fixes, risks, unavailable checks, and explicit waivers.
- Require documentation evidence only when documentation is applicable or affected. Never report **ready** while acceptance, applicable validation, applicable documentation evidence, or applicable gate evidence is missing.
- Report diagnostic overrides explicitly, distinguish focused from full-suite results, and state each applicable validation stage's observed outcome, including coverage generation, coverage import, analysis and quality gates. Keep this operational detail in the readiness assessment; the PR draft's Testing section remains behavioural evidence, not routine check logs.

## Output

Return two clearly separate parts: a **PR draft** and a **readiness assessment**. State the readiness verdict explicitly.

### PR draft

Write as the user, who publishes the PR under their own name, for a reviewer who has the diff but not the conversation. Use no agent voice or conversation references (such as "user-requested" or "previously"), commit hashes or order, file inventories, or restatement of the diff. State each fact once. Include the user's opinions, feelings or attestations (for example, "I have tested…") only when the user supplied them.

- **Title:** Prefix the actual ticket key when one exists; never invent a key. Use the ticket name only when it accurately describes the change; otherwise follow the key with a concise change summary. Without a ticket, use a concise, specific summary.
- **What:** The behaviour change and its scope; give any incidental change one plain line.
- **Why:** The problem or motivation.
- **How:** Only consequential choices or trade-offs the diff does not make obvious; omit otherwise.
- **Testing:** Behavioural evidence that applies to the final diff, stated as results. Say when evidence came from mocks or isolated services. Omit routine syntax, lint and whitespace checks. Never imply broader coverage than the evidence supports. Include documentation evidence only when documentation is applicable or affected.
- **Anything Else:** Limitations, assumptions or compatibility constraints the reviewer must know; omit when empty.

Use the independent Readability Review Agent's implementation review with the diff for context and the actual PR draft as a separate review target. Require a draft-specific verdict applying the guidance above for author voice, relevance, clarity and brevity; a diff verdict does not count. Resolve blocking draft findings and have material draft revisions re-reviewed. Show the full final draft only after it passes; if review is unavailable or cannot be completed, report the blocker in the readiness assessment and withhold the draft.

### Readiness assessment

Address the user, outside the PR draft, in a few lines: the verdict first, with any blocker or caveat beside it; then only required fixes, material risks not already stated in the PR draft, unavailable checks or other missing or stale evidence, waivers, and gate verdicts with notes that need action. Put reviewer-relevant risks in the PR draft. Do not repeat the PR draft, list commits or changed files, or create reviewer checklists.
