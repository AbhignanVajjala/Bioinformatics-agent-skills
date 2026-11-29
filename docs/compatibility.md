# Agent and platform compatibility

The library uses YAML metadata and skill-local references in the
[Agent Skills format](https://agentskills.io/specification). Repository checks
validate the files and isolated copies of each skill. Discovery, selection and
tool execution depend on the host and its configuration.

| Host | Documented project location | Collection evidence |
|---|---|---|
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | Historical isolated Windows CLI runs completed and recorded some file reads. This layout has no current live discovery or invocation test. |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | Documented format and copy location. Collection behavior untested. |
| [Cursor](https://cursor.com/docs/skills) | `.agents/skills/` or `.cursor/skills/` | Documented format and copy location. Collection behavior untested. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/` or `.gemini/skills/` | Documented format and copy location. Collection behavior untested. |

Only the seven core folders occupy a standard discovery path in the
repository and archives. User, admin or plugin skills can add to the host's
list. Copy optional skills explicitly and check for conflicting names.
[Installation](../INSTALL.md).

On Windows with Node.js 24 and the skills CLI 1.9.1, repository listing found
seven core skills. A tagged source and explicit skill selection copied a
complete core skill to Codex and Claude Code project locations. The optional
and maintainer source paths also installed selected skills, and a Codex
global install worked in an isolated user profile. These checks exercised
the installer and installed files. Host invocation was untested.
[CLI reference](https://github.com/vercel-labs/skills).

The Python toolkit is tested on Windows and Linux with Python 3.12. The pinned
R/Bioconductor job runs on Linux. macOS and arbitrary host/runtime combinations
remain unverified. Native solver and parser availability varies by platform.
[Scientific evidence](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/blob/main/docs/evidence-and-limitations.md).
