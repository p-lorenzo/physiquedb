# Gemini CLI Project Instructions

This project uses **ECC (Everything Claude Code)**, a performance optimization system for AI agents.

## Specialized Instructions
ECC-specific workflows, standards, and security checklists are located in:
- [.gemini/GEMINI.md](.gemini/GEMINI.md) - Core ECC instructions for Gemini CLI.
- [.gemini/AGENTS.md](.gemini/AGENTS.md) - Specialized agent rules and orchestration.

## Available Resources
- **Agents:** Over 60 specialized agents in `.gemini/agents/`.
- **Skills:** Workflow definitions and domain knowledge in `.gemini/skills/`.
- **Rules:** Language-specific coding standards in `.gemini/rules/`.
- **Commands:** Legacy slash-command patterns in `.gemini/commands/`.

## Core Principles
1. **Plan Before Execute** - Use the `planner` agent for complex tasks.
2. **Test-Driven Development** - Write tests before implementation (use `tdd-guide`).
3. **Security First** - Review changes with `security-reviewer` before committing.
4. **Agent Orchestration** - Delegate tasks to the most relevant specialized agent.

---
*For more information on ECC, see [https://github.com/affaan-m/ecc](https://github.com/affaan-m/ecc).*
