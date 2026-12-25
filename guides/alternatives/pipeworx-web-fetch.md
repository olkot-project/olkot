# Pipeworx Web Fetch MCP alternatives

Compare dated samples for [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch). Each listed tool completed a public read without credentials. Compare input schemas, permissions and output fields before switching. Samples cover a specific scope and cannot establish safety, uptime or equivalence for a different input.

Use `search_resources` with `mode=call` and your own public task to check current options. If the primary is unavailable, verify the fallback and its own arguments independently.

## Read the first five contributors to a public GitHub repository and their contribution counts

`list_repository_contributors` · `fetch_url` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the last two runs of a public GitHub repository via the GitHub Actions API

`list_builds` · `fetch_url` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read a public Rust crate from https://crates.io/api/v1/crates/{name}. Use crate.max_stable_version for the latest stable version.

`get_crate_metadata` · `fetch_url` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read https://api.github.com/repos/{owner}/{repo}/releases/latest for the public stable release tag and publication date. Excludes drafts and prereleases.

`get_github_release` · `fetch_url` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## First public GitHub release in listing order, including prereleases

`get_public_release` · `fetch_url` · 2026-12-24 UTC

- [Sidetrip GitHub](https://olkot.com/resources/sidetrip) · `list_releases` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.

## Related tasks

- [Inspect recent GitHub Actions runs](../tasks/github-actions.md)
- [Read a crate download count](../tasks/crates-downloads.md)

[All comparisons](../README.md#alternatives-by-provider)
