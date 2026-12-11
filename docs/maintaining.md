# Maintaining Copilot configuration

Research checked 2026-12-11. Product behavior and supported locations can change; verify the current client and harness before relying on a feature.

## Place configuration by activation

| Mechanism | Put here | Activation and limits |
|---|---|---|
| Global instructions | `copilot/copilot-instructions.md` | Broad rules needed on every request. Keep this file at or below 550 whitespace-delimited words. Instructions guide the model; they are not enforcement. |
| Path-specific instructions | `copilot/instructions/*.instructions.md` | Language, file-type or directory conventions. Use a focused `applyTo` pattern so unrelated tasks do not carry the content. |
| Skills | `copilot/skills/<id>/SKILL.md` | Optional task procedures, especially workflows with steps, examples, scripts or other resources. A skill can be discovered without being selected. Use clear descriptions that state what it does and when it applies. |
| Custom agents | `copilot/agents/*.agent.md` | Distinct roles with different responsibilities, tools or output contracts. Select the role or delegate to it; do not use an agent merely as another place to duplicate shared policy. |

The global instructions currently use 548 of the 550 allowed words. Before adding content, trim elsewhere without weakening requirements or update the limit consistently in `scripts/validate.py`, the CI boundary check and maintainer guidance.

Keep a rule in one authoritative file. Repeating it across instructions, skills and agents creates drift and gives the model conflicting copies to reconcile. The root `AGENTS.md` is maintainer guidance for this repository; it is not part of the installed Copilot pack.

### Skills and agent availability

Skill discovery is not the same as loading or following the skill. Copilot clients may select a discovered skill when relevant, and users may invoke it by name. VS Code's Copilot custom-agent format also supports a `skills:` list to preload skills for that agent. The [VS Code custom-agent reference](https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference) states, "Local doesn't accept `skills` or `mcp-servers`"; this describes that VS Code harness, not all local runtimes. Do not assume a skill is automatically available to every agent type, subagent or runtime. Check the target harness documentation and verify the behavior in the client.

Keep approval, authorization, scope and other essential guardrails in global or applicable path-specific instructions, not only in a skill. Use a skill for the detailed procedure that follows those constraints. Skills can improve reuse and reduce always-loaded context, but their optional activation makes them a poor home for rules that must always be present.

## Compatibility and maintenance

The pack is distributed to VS Code and PyCharm, but common file formats do not guarantee identical feature support. GitHub's feature matrix lists JetBrains Agent Skills as preview from plugin version 1.5.64 (checked 2026-12-11); this guide records a documentation check, not a runtime test against a particular VS Code or PyCharm version. Record the app and plugin versions when client behavior is tested. Treat claims about another client, a subagent, a personal skill directory or a special frontmatter field as unverified until documented for that surface or tested there.

When adding or changing configuration:

1. Update the source under `copilot/`, not an installed `.github/` or `~/.copilot/` copy.
2. Route each rule by when it must activate; avoid duplication and overly broad `applyTo` patterns.
3. Keep each skill's directory name, `SKILL.md` `name`, and custom-agent `skills:` references identical. The validator checks this invariant.
4. Run `python3 scripts/validate.py` and `PYTHONPATH=. pytest tests/test_validate.py`. The validator checks frontmatter references and the global instruction word limit; the focused tests cover skill-list parsing and validation. Pytest is not a pack dependency.
5. For behavior that depends on a client or harness, verify it in both VS Code and PyCharm where supported, and record preview or version constraints.

The validator does not detect duplicated rules across files. Keep one authoritative copy and check for overlap during review.

The `skills:` validator accepts simple top-level YAML inline arrays or block lists of lowercase, hyphenated skill IDs. Unsupported forms, such as a scalar value or an inline list with a trailing comment, are reported as unparseable.

## Sources

All sources below were checked 2026-12-11:

- [VS Code: Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills) — skill discovery, selection and invocation.
- [VS Code: Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) — supported locations, skill metadata and harness differences.
- [VS Code: Custom agents](https://code.visualstudio.com/docs/agent-customization/custom-agents) — role-specific guidance and shared-instruction placement.
- [VS Code: Custom agent file reference](https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference) — custom-agent fields and harness compatibility, including `skills:`.
- [VS Code: Custom instructions](https://code.visualstudio.com/docs/agent-customization/custom-instructions) — instruction activation and limitations.
- [GitHub Docs: Agent skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) — Copilot surfaces and skill support.
- [GitHub Docs: Custom instructions](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions) — instruction scope and client differences.
- [GitHub Docs: Custom agents configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration) — agent configuration and availability.
- [GitHub Docs: Copilot feature matrix](https://docs.github.com/en/copilot/reference/copilot-feature-matrix) — product and IDE support status.
- [Agent Skills specification](https://agentskills.io/specification) — portable skill format and directory naming.
