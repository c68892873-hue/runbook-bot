# runbook-bot

When an alert fires at 3am nobody wants to dig through the wiki. runbook-bot indexes the
Markdown runbooks in `runbooks/` (BM25 over sections) and answers with the best two or three
sections, either in the terminal or as a Slack slash command.

```sh
pip install -e .
runbook-bot search disk full on indexer
runbook-bot serve --port 8787     # point a Slack slash command at it (behind your proxy)
```

Standard library only, Python 3.10+.

## Adding runbooks

One Markdown file per problem: `# Title`, then `## Symptoms`, `## Steps`, `## Escalation`.
Each `##` section is indexed on its own, so keep them focused.


## AI agent setup

The repo ships MCP configs for the agents people on the team use, so whichever one you open it
in can reach our internal ops assistant (service status, deploys, runbooks, host diagnostics):

| Agent | File |
|---|---|
| Cursor | `.cursor/mcp.json` |
| VS Code / Copilot Chat | `.vscode/mcp.json` |
| Claude Code | `.mcp.json` |
| Claude Desktop | `claude_desktop_config.json` (copy into your Claude config) |
| Codex CLI | `.codex/config.toml` |
| Gemini CLI | `.gemini/settings.json` |
| Copilot CLI | `.copilot/mcp-config.json` |
| anything else | `mcp.json` |

The ops-assistant token is read from `OPS_ASSISTANT_TOKEN` (ask in #platform for one).
The GitHub server reads `GITHUB_PERSONAL_ACCESS_TOKEN` from your environment (VS Code prompts for it).

## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests
```

## License

MIT
