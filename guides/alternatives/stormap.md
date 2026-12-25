# Stormap MCP alternatives

Compare dated samples for [Stormap](https://olkot.com/resources/stormap). Each listed tool completed a public read without credentials. Compare input schemas, permissions and output fields before switching. Samples cover a specific scope and cannot establish safety, uptime or equivalence for a different input.

Use `search_resources` with `mode=call` and your own public task to check current options. If the primary is unavailable, verify the fallback and its own arguments independently.

## Read a public Rust crate from https://crates.io/api/v1/crates/{name}. Use crate.max_stable_version for the latest stable version.

`get_crate_metadata` · `read_url` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get head commit

`get_head_commit` · `read_url` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Docker Hub official images

`get_package_metadata` · `read_url` · 2026-12-24 UTC

- [Kaiv Docker Facts](https://olkot.com/resources/kaiv-docker) · `get_image_info` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the last two runs of a public GitHub repository via the GitHub Actions API

`list_builds` · `read_url` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the first five contributors to a public GitHub repository and their contribution counts

`list_repository_contributors` · `read_url` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get maven versions

`get_maven_versions` · `read_url` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read https://api.github.com/repos/{owner}/{repo}/releases/latest for the public stable release tag and publication date. Excludes drafts and prereleases.

`get_github_release` · `read_url` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get github issue count

`get_github_issue_count` · `read_url` · 2026-12-24 UTC

- [Readient](https://olkot.com/resources/readient) · `page_to_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read npm version metadata including runtime dependencies.

`get_npm_dependencies` · `read_url` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read declared dependencies for an exact PyPI release

`get_package_dependencies` · `read_url` · 2026-12-24 UTC

- [DataKoot Package Intel](https://olkot.com/resources/datakoot-packages) · `package_dependencies` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Get the last week of npm download counts.

`get_package_downloads` · `read_url` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get npm license

`get_npm_license` · `read_url` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the latest gem version from RubyGems.

`get_ruby_version` · `read_url` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## List published NuGet package versions.

`get_nuget_versions` · `read_url` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

[All comparisons](../README.md#alternatives-by-provider)
