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


## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests
```

## License

MIT
