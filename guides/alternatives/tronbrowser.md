# TronBrowser MCP alternatives

Compare dated samples for [TronBrowser](https://olkot.com/resources/tronbrowser). Each listed tool completed a public read without credentials. Compare input schemas, permissions and output fields before switching. Samples cover a specific scope and cannot establish safety, uptime or equivalence for a different input.

Use `search_resources` with `mode=call` and your own public task to check current options. If the primary is unavailable, verify the fallback and its own arguments independently.

## Read a public Rust crate from https://crates.io/api/v1/crates/{name}. Use crate.max_stable_version for the latest stable version.

`get_crate_metadata` · `fetch_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the latest Go module version from the public proxy.

`get_go_version` · `fetch_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get head commit

`get_head_commit` · `fetch_page` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Docker Hub official images

`get_package_metadata` · `fetch_page` · 2026-12-24 UTC

- [Kaiv Docker Facts](https://olkot.com/resources/kaiv-docker) · `get_image_info` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the last two runs of a public GitHub repository via the GitHub Actions API

`list_builds` · `fetch_page` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the first five contributors to a public GitHub repository and their contribution counts

`list_repository_contributors` · `fetch_page` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Hydrafetch](https://olkot.com/resources/hydrafetch) · `scrape` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get maven versions

`get_maven_versions` · `fetch_page` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read https://api.github.com/repos/{owner}/{repo}/releases/latest for the public stable release tag and publication date. Excludes drafts and prereleases.

`get_github_release` · `fetch_page` · 2026-12-24 UTC

- [Citrel Reader](https://olkot.com/resources/citrel-reader) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) · `fetch_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get github issue count

`get_github_issue_count` · `fetch_page` · 2026-12-24 UTC

- [Readient](https://olkot.com/resources/readient) · `page_to_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Stormap](https://olkot.com/resources/stormap) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## list repository commits

`list_repository_commits` · `fetch_page` · 2026-12-24 UTC

- [GitPicker](https://olkot.com/resources/gitpicker) · `get_commits` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read recent release tags from a public GitHub tags page.

`list_repository_tags` · `fetch_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Check Docker Hub tag platforms

`get_container_image_tag_platforms` · `fetch_page` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Pipeworx Docker Hub](https://olkot.com/resources/pipeworx-dockerhub) · `get_tag_details` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.

## Read npm version metadata including runtime dependencies.

`get_npm_dependencies` · `fetch_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read declared dependencies for an exact PyPI release

`get_package_dependencies` · `fetch_page` · 2026-12-24 UTC

- [DataKoot Package Intel](https://olkot.com/resources/datakoot-packages) · `package_dependencies` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Get the last week of npm download counts.

`get_package_downloads` · `fetch_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get npm license

`get_npm_license` · `fetch_page` · 2026-12-24 UTC

- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the latest gem version from RubyGems.

`get_ruby_version` · `fetch_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## List published NuGet package versions.

`get_nuget_versions` · `fetch_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [GitMCP](https://olkot.com/resources/gitmcp) · `fetch_generic_url_content` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get inflation series

`get_inflation_series` · `fetch_page` · 2026-12-24 UTC

- [Datakoot Economy Intel](https://olkot.com/resources/datakoot-macro) · `country_indicator` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get crypto quote cad

`get_crypto_quote_cad` · `fetch_page` · 2026-12-24 UTC

- [CoinPaprika](https://olkot.com/resources/coinpaprika) · `getTickersById` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## lookup book by isbn

`lookup_book_by_isbn` · `fetch_page` · 2026-12-24 UTC

- [Cyanheads Open Library](https://olkot.com/resources/cyanheads-openlibrary) · `openlibrary_search_books` · 2026-12-23 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## US point forecast for a coordinate pair

`weather_forecast` · `fetch_page` · 2026-12-24 UTC

- [Cyanheads NWS Weather](https://olkot.com/resources/cyanheads-nws) · `nws_get_forecast` · 2026-12-23 UTC. The sampled tools use different data sources. Other dependencies may overlap.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Daily Tokyo stock prices and volume

`get_japan_stock_bars` · `fetch_page` · 2026-12-24 UTC

- [Gino US Stocks](https://olkot.com/resources/gino-us) · `get_historical_stock_prices` · 2026-12-23 UTC. Source independence has not been established.
- [LinkVet](https://olkot.com/resources/linkvet) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Five-day US equity chart with daily closing prices

`get_stock_bars` · `fetch_page` · 2026-12-24 UTC

- [LinkVet](https://olkot.com/resources/linkvet) · `read_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

[All comparisons](../README.md#alternatives-by-provider)
