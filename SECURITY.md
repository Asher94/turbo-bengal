# Security Policy

## Credentials and Secrets

- Never commit API keys, SSH keys, tokens, or passwords to this repository.
- All secrets must be loaded from environment variables. See `.env.example` for required variables.
- The `.gitignore` blocks `.env`, `*.key`, `*.pem`, and `credentials.json` as a safety net, but do not rely on this alone. Review staged files before committing.

## Contributor Privacy

- Use your GitHub no-reply email for commits: `<username>@users.noreply.github.com`
- Do not include real names, email addresses, or other personal information in code, comments, or documentation unless you explicitly choose to.
- Configure this per-repo if needed: `git config user.email "<username>@users.noreply.github.com"`

## Evidence and Case Data

- Never commit forensic evidence, disk images, memory dumps, or case data.
- The `.gitignore` blocks common forensic file extensions (`.dd`, `.raw`, `.E01`, `.vmem`, `.mem`, `.dmp`, `.hve`).
- Sample data for testing should be hosted externally (cloud storage or the shared SIFT instance), not in the repo.

## MCP Server Security

- The MCP server exposes only typed, read-only forensic tool functions.
- No generic shell execution, no write access to evidence directories, no network utilities.
- All tool inputs are validated before execution.
- Tool output is parsed and structured before returning to the agent, preventing raw data from leaking into the context window.

## Reporting Issues

If you discover a security issue in this project, open a GitHub issue or contact the team directly.
