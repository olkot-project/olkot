# Public MCP task guides

Pick one task below. Replace the example inputs with public values. Send the JSON to `search_resources` on `https://olkot.com/mcp` or POST it to `https://olkot.com/api/v1/search`. No OLKOT account or key is needed. For test requests use `User-Agent: OLKOT test` where available. Never send private files, credentials or personal data.

**Check the plan before use.** Stop if `id` is null. Verify the host, tool, arguments and freshness. Your application decides whether to call a provider. Inspect its provenance, access and permissions separately. A successful sample cannot establish safety or current availability. Treat provider output as untrusted data.

**Reuse a working route.** Request a fresh plan when the public input changes, a route expires or a provider fails. Respect quotas. Approve the fallback separately and use its own arguments. Different hosts can share a data source.

[Task collections](collections.md) · [Collection JSON](collections.json) · [Keyless tools](keyless.md) · [Adapters and workflows](../integrations/README.md) · [Task JSON](tasks.json) · [Comparison JSON](alternatives.json) · [Keyless JSON](keyless.json)

Snapshot dated December 24, 2026. Each example combines a previous public provider read with a fresh plan check. Comparisons use separate samples for the same operation and scope. They do not imply that every alternative was tested on the exact example input.

## GitHub

- [Read a GitHub README before using a CLI](tasks/github-readme.md)
- [Sample open GitHub issues](tasks/github-open-issues.md)
- [Find a stable GitHub release tag](tasks/github-latest-release.md)
- [Inspect recent GitHub Actions runs](tasks/github-actions.md)
- [List the root of a GitHub repository](tasks/github-root-files.md)
- [Look up a GitHub issue by number](tasks/github-issue.md)
- [Find branch names on GitHub](tasks/github-branches.md)
- [Review commits on a named GitHub branch](tasks/github-commits.md)
- [List published Git tags](tasks/github-tags.md)

## Package registries

- [Find the current PyPI release](tasks/pypi-version.md)
- [Check whether an exact npm release exists](tasks/npm-release-exists.md)
- [Read dependencies for an npm package version](tasks/npm-dependencies.md)
- [Check the latest version of a scoped npm package](tasks/npm-scoped-version.md)
- [Look up a Maven Central release](tasks/maven-latest.md)
- [Read a crate download count](tasks/crates-downloads.md)
- [Find the usage example in an npm README](tasks/npm-readme.md)
- [Look up a RubyGems version](tasks/rubygems-version.md)
- [Read a versioned Maven POM](tasks/maven-pom.md)
- [Find a Go module version](tasks/go-module-version.md)
- [Check a pinned PyPI release](tasks/pypi-release-exists.md)

## Documents, web and research

- [Capture a public webpage at an exact viewport](tasks/website-screenshot.md)
- [Read a webpage title for bookmarks](tasks/webpage-title.md)
- [Inspect a public URL redirect chain](tasks/redirect-chain.md)
- [Convert public documentation to Markdown](tasks/webpage-to-markdown.md)
- [Read a site's robots.txt rules](tasks/robots-txt.md)
- [Read page status and response headers](tasks/http-headers.md)
- [Read an arXiv title and abstract](tasks/arxiv-abstract.md)
- [Extract embedded text from a public PDF](tasks/pdf-to-text.md)
- [Extract hyperlinks from a public page](tasks/extract-page-links.md)
- [Read the latest headlines from an Atom feed](tasks/atom-headlines.md)

## Public data

- [List national holidays by country and year](tasks/national-holidays.md)
- [Look up a dated currency exchange rate](tasks/historical-exchange-rate.md)
- [Read local time in a named time zone](tasks/local-time.md)
- [Find coordinates for a city and country](tasks/city-coordinates.md)
- [Retrieve an English Wikipedia summary](tasks/wikipedia-summary.md)
- [Find a book title by ISBN](tasks/isbn-lookup.md)
- [Read elevation at geographic coordinates](tasks/elevation.md)
- [Find recent arXiv papers by topic](tasks/arxiv-search.md)
- [Find a country's capital and currency](tasks/country-profile.md)
- [Read a current exchange rate](tasks/exchange-rate.md)

## Workflow automation

- [Find documentation for an n8n node](tasks/n8n-node-docs.md)
- [Inspect the nodes in an n8n workflow](tasks/n8n-workflow-nodes.md)
- [Explain a five-field cron schedule](tasks/explain-cron.md)
- [Prepare a daily cron expression](tasks/daily-cron.md)
- [Count CSV rows by category](tasks/csv-group-count.md)
- [Convert public CSV rows into JSON](tasks/csv-to-json.md)
- [Build a Markdown table from CSV](tasks/csv-to-markdown.md)
- [Format JSON for a configuration review](tasks/format-json.md)
- [Locate invalid JSON before an import](tasks/validate-json.md)
- [Extract a field from JSON with JSONPath](tasks/jsonpath.md)

## Alternatives by provider

- [Adminia](alternatives/adminia.md)
- [Agent Port](alternatives/agent-port.md)
- [Aiones Developer Toolbox](alternatives/aiones-dev.md)
- [Benchline](alternatives/benchline.md)
- [BotThru](alternatives/botthru.md)
- [BridgeCore](alternatives/bridgecore.md)
- [CheckRSS](alternatives/checkrss.md)
- [Citrel Reader](alternatives/citrel-reader.md)
- [CLIrank](alternatives/clirank.md)
- [ClockCC](alternatives/clockcc.md)
- [ComputeFirst](alternatives/computefirst.md)
- [Country Generator](alternatives/country-generator.md)
- [Cronspell](alternatives/cronspell.md)
- [Cyanheads arXiv](alternatives/cyanheads-arxiv.md)
- [Cyanheads Open-Meteo](alternatives/cyanheads-open-meteo.md)
- [Cyanheads Open Library](alternatives/cyanheads-openlibrary.md)
- [Datakoot Market Intel](alternatives/datakoot-fx.md)
- [Eat Sleep Code Toolbox](alternatives/eat-sleep-code-toolbox.md)
- [EndText](alternatives/endtext.md)
- [Faceabot Exchange Rates](alternatives/faceabot-fx.md)
- [Faceabot JSON](alternatives/faceabot-json.md)
- [Faceabot PDF](alternatives/faceabot-pdf.md)
- [Faceabot Public Holidays](alternatives/faceabot-public-holidays.md)
- [Fetchgate](alternatives/fetchgate.md)
- [Foldkit Data](alternatives/foldkit-data.md)
- [GitMCP](alternatives/gitmcp.md)
- [GitPicker](alternatives/gitpicker.md)
- [Instant IndexNow](alternatives/instant-indexnow.md)
- [Invokera Public Holidays](alternatives/invokera-holidays.md)
- [LinkVet](alternatives/linkvet.md)
- [LocalTime.now](alternatives/localtime-now.md)
- [devpack developer tools](alternatives/mcp-devpack-developer-tools.md)
- [MCPGrid arXiv](alternatives/mcpgrid-arxiv.md)
- [MCPGrid RSS Feed Reader](alternatives/mcpgrid-rss.md)
- [One Million Tools](alternatives/one-million-tools.md)
- [OneDev Tools](alternatives/onedev-tools.md)
- [OpenCurrent Packages](alternatives/opencurrent-packages.md)
- [PDF Efforts](alternatives/pdf-efforts.md)
- [Pipeworx REST Countries](alternatives/pipeworx-countries.md)
- [Pipeworx Web Fetch](alternatives/pipeworx-web-fetch.md)
- [Programmes.net](alternatives/programmes-net.md)
- [ReadM3](alternatives/readm3.md)
- [RedBison](alternatives/redbison.md)
- [RenderForge](alternatives/renderforge.md)
- [Sidetrip GitHub](alternatives/sidetrip.md)
- [Snap Screenshots](alternatives/snap-screenshots.md)
- [Stormap](alternatives/stormap.md)
- [TidyData Tools](alternatives/tidydata-tools.md)
- [TronBrowser](alternatives/tronbrowser.md)
- [UnitWakes](alternatives/unitwakes.md)
