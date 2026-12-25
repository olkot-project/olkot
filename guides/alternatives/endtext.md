# EndText MCP alternatives

Compare dated samples for [EndText](https://olkot.com/resources/endtext). Each listed tool completed a public read without credentials. Compare input schemas, permissions and output fields before switching. Samples cover a specific scope and cannot establish safety, uptime or equivalence for a different input.

Use `search_resources` with `mode=call` and your own public task to check current options. If the primary is unavailable, verify the fallback and its own arguments independently.

## Text of a public webpage

`extract_page` · `fetch_text` · 2026-12-24 UTC

- [BotThru](https://olkot.com/resources/botthru) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [BrassPerch](https://olkot.com/resources/brassperch) · `url_extract` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read a public Rust crate from https://crates.io/api/v1/crates/{name}. Use crate.max_stable_version for the latest stable version.

`get_crate_metadata` · `fetch_text` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read https://api.github.com/repos/{owner}/{repo}/releases/latest for the public stable release tag and publication date. Excludes drafts and prereleases.

`get_github_release` · `fetch_text` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get head commit

`get_head_commit` · `fetch_text` · 2026-12-24 UTC

- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get maven versions

`get_maven_versions` · `fetch_text` · 2026-12-24 UTC

- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get merged pulls

`get_merged_pulls` · `fetch_text` · 2026-12-24 UTC

- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get npm license

`get_npm_license` · `fetch_text` · 2026-12-24 UTC

- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read declared dependencies for an exact PyPI release

`get_package_dependencies` · `fetch_text` · 2026-12-24 UTC

- [DataKoot Package Intel](https://olkot.com/resources/datakoot-packages) · `package_dependencies` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the last two runs of a public GitHub repository via the GitHub Actions API

`list_builds` · `fetch_text` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the first five contributors to a public GitHub repository and their contribution counts

`list_repository_contributors` · `fetch_text` · 2026-12-24 UTC

- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the latest Go module version from the public proxy.

`get_go_version` · `fetch_text` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [LinkVet](https://olkot.com/resources/linkvet) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the public GitHub issue page by owner, repository and number

`get_repository_issue` · `fetch_text` · 2026-12-24 UTC

- [AgentSearch Screenshots](https://olkot.com/resources/agentsearch) · `agentsearch_extract` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.

## list repository branches

`list_repository_branches` · `fetch_text` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitPicker](https://olkot.com/resources/gitpicker) · `list_branches` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Check Docker Hub tag platforms

`get_container_image_tag_platforms` · `fetch_text` · 2026-12-24 UTC

- [Pipeworx Docker Hub](https://olkot.com/resources/pipeworx-dockerhub) · `get_tag_details` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get elevation

`get_elevation` · `fetch_text` · 2026-12-24 UTC

- [Cyanheads Open-Meteo](https://olkot.com/resources/cyanheads-open-meteo) · `openmeteo_get_elevation` · 2026-12-23 UTC. The sampled tools use different data sources. Other dependencies may overlap.
- [LinkVet](https://olkot.com/resources/linkvet) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get inflation series

`get_inflation_series` · `fetch_text` · 2026-12-24 UTC

- [Datakoot Economy Intel](https://olkot.com/resources/datakoot-macro) · `country_indicator` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get crypto quote cad

`get_crypto_quote_cad` · `fetch_text` · 2026-12-24 UTC

- [CoinPaprika](https://olkot.com/resources/coinpaprika) · `getTickersById` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## US point forecast for a coordinate pair

`weather_forecast` · `fetch_text` · 2026-12-24 UTC

- [Cyanheads NWS Weather](https://olkot.com/resources/cyanheads-nws) · `nws_get_forecast` · 2026-12-23 UTC. The sampled tools use different data sources. Other dependencies may overlap.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Related tasks

- [Inspect recent GitHub Actions runs](../tasks/github-actions.md)
- [List the root of a GitHub repository](../tasks/github-root-files.md)
- [Look up a GitHub issue by number](../tasks/github-issue.md)
- [Look up a Maven Central release](../tasks/maven-latest.md)
- [Read a crate download count](../tasks/crates-downloads.md)
- [Read a versioned Maven POM](../tasks/maven-pom.md)
- [Find coordinates for a city and country](../tasks/city-coordinates.md)
- [Retrieve an English Wikipedia summary](../tasks/wikipedia-summary.md)
- [Find recent arXiv papers by topic](../tasks/arxiv-search.md)

[All comparisons](../README.md#alternatives-by-provider)
