# LinkVet MCP alternatives

Compare dated samples for [LinkVet](https://olkot.com/resources/linkvet). Each listed tool completed a public read without credentials. Compare input schemas, permissions and output fields before switching. Samples cover a specific scope and cannot establish safety, uptime or equivalence for a different input.

Use `search_resources` with `mode=call` and your own public task to check current options. If the primary is unavailable, verify the fallback and its own arguments independently.

## Read the latest Go module version from the public proxy.

`get_go_version` · `read_page` · 2026-12-24 UTC

- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Fetchgate](https://olkot.com/resources/fetchgate) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read the latest stable GitHub release tag

`get_github_release` · `read_page` · 2026-12-24 UTC

- [BotThru](https://olkot.com/resources/botthru) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get repository readme

`get_repository_readme` · `read_page` · 2026-12-24 UTC

- [BotThru](https://olkot.com/resources/botthru) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [InkToMD](https://olkot.com/resources/inktomd) · `convert_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Read an npm package page including its README.

`get_npm_readme` · `read_page` · 2026-12-24 UTC

- [BotThru](https://olkot.com/resources/botthru) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) · `fetch_as_markdown` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## get elevation

`get_elevation` · `read_page` · 2026-12-24 UTC

- [Cyanheads Open-Meteo](https://olkot.com/resources/cyanheads-open-meteo) · `openmeteo_get_elevation` · 2026-12-23 UTC. The sampled tools use different data sources. Other dependencies may overlap.
- [EndText](https://olkot.com/resources/endtext) · `fetch_text` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## check service outage

`check_service_outage` · `read_page` · 2026-12-24 UTC

- [RealUptime](https://olkot.com/resources/realuptime) · `is_service_down` · 2026-12-24 UTC. The sampled tools use different data sources. Other dependencies may overlap.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Daily Tokyo stock prices and volume

`get_japan_stock_bars` · `read_page` · 2026-12-24 UTC

- [Gino US Stocks](https://olkot.com/resources/gino-us) · `get_historical_stock_prices` · 2026-12-23 UTC. Source independence has not been established.
- [ReadM3](https://olkot.com/resources/readm3) · `read_url` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.
- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Five-day US equity chart with daily closing prices

`get_stock_bars` · `read_page` · 2026-12-24 UTC

- [TronBrowser](https://olkot.com/resources/tronbrowser) · `fetch_page` · 2026-12-24 UTC. Both tools rely on the same source. A source outage can affect both.

## Ethereum gas tiers

`get_ethereum_gas_estimates` · `read_page` · 2026-12-24 UTC

- [Gas Fee Predictor](https://olkot.com/resources/gas-fee-predictor) · `get_current_gas` · 2026-12-23 UTC. Source independence has not been established.

## Related tasks

- [Find the usage example in an npm README](../tasks/npm-readme.md)
- [Read elevation at geographic coordinates](../tasks/elevation.md)

[All comparisons](../README.md#alternatives-by-provider)
