# Citrel Reader MCP alternatives

Compare dated samples for [Citrel Reader](https://olkot.com/resources/citrel-reader). Each listed tool completed a public read without credentials. Compare input schemas, permissions and output fields before switching. Samples cover a specific scope and cannot establish safety, uptime or equivalence for a different input.

Use `search_resources` with `mode=call` and your own public task to check current options. If the primary is unavailable, verify the fallback and its own arguments independently.

## Text of a public webpage

`extract_page` · `read_page` · 2026-12-24 UTC

- [BotThru](https://olkot.com/resources/botthru) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [BrassPerch](https://olkot.com/resources/brassperch) · `url_extract` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the last two runs of a public GitHub repository via the GitHub Actions API

`list_builds` · `read_page` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read https://api.github.com/repos/{owner}/{repo}/releases/latest for the public stable release tag and publication date. Excludes drafts and prereleases.

`get_github_release` · `read_page` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Related tasks

- [Convert public documentation to Markdown](../tasks/webpage-to-markdown.md)
- [Find documentation for an n8n node](../tasks/n8n-node-docs.md)

[All comparisons](../README.md#alternatives-by-provider)
