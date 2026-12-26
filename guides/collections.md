# Task collections

Choose a task by outcome. Each link includes an example, the inputs to replace and a result check. Use only the steps you need.

[Machine-readable index](collections.json) · [All task guides](README.md) · [Provider comparisons](alternatives.json)

Use a working integration first. When you need a different route, send the selected guide’s search object with your own public inputs to OLKOT. Inspect permissions, evidence and fallback dependencies before any call. A plan is a proposal. Validate the actual result.

## Check a package before upgrading

Identify a candidate version, check the exact release, then inspect the matching dependencies. A latest version cannot establish release history.

- [Find the current PyPI release](tasks/pypi-version.md) — `get_pypi_version`
- [Check a pinned PyPI release](tasks/pypi-release-exists.md) — `check_pypi_version`
- [Check whether an exact npm release exists](tasks/npm-release-exists.md) — `check_npm_version`
- [Read dependencies for an npm package version](tasks/npm-dependencies.md) — `get_npm_dependencies`
- [Check the latest version of a scoped npm package](tasks/npm-scoped-version.md) — `get_scoped_npm_version`
- [Find the usage example in an npm README](tasks/npm-readme.md) — `get_npm_readme`

Manual n8n examples for review only

- [Review a batch of pinned Python packages](../integrations/n8n-release-review-v2.json)
- [Recover a pinned npm dependency audit](../integrations/recovery/npm-dependencies.json)

## Investigate a failing build

Match the repository, branch, commit and run before drawing a conclusion. A tag is not a successful build.

- [Read a GitHub README before using a CLI](tasks/github-readme.md) — `get_repository_readme`
- [Find branch names on GitHub](tasks/github-branches.md) — `list_repository_branches`
- [Review commits on a named GitHub branch](tasks/github-commits.md) — `list_repository_commits`
- [Inspect recent GitHub Actions runs](tasks/github-actions.md) — `list_builds`
- [List published Git tags](tasks/github-tags.md) — `list_repository_tags`
- [Look up a GitHub issue by number](tasks/github-issue.md) — `get_repository_issue`

Manual n8n examples for review only

- [Troubleshoot a missing CI workflow reader](../integrations/recovery/github-actions.json)

## Read a public PDF or web document

Use a public URL only. Extract text from a digital PDF or read the page body. If the source refuses access, respect its restrictions. Reject navigation, download notices and empty text as evidence.

- [Extract embedded text from a public PDF](tasks/pdf-to-text.md) — `extract_pdf_text`
- [Find recent arXiv papers by topic](tasks/arxiv-search.md) — `extract_page`
- [Read an arXiv title and abstract](tasks/arxiv-abstract.md) — `get_arxiv_paper`
- [Convert public documentation to Markdown](tasks/webpage-to-markdown.md) — `extract_page`
- [Extract hyperlinks from a public page](tasks/extract-page-links.md) — `extract_html_links`
- [Read a webpage title for bookmarks](tasks/webpage-title.md) — `read_page_link_preview`

Manual n8n examples for review only

- [Recover a public PDF extraction when a reader times out](../integrations/recovery/pdf-to-text.json)
- [Replace a failed page reader for a documentation import](../integrations/recovery/webpage-to-markdown.json)

## Prepare data for an n8n workflow

Test with a small public sample. Check header order and data types before validating the workflow structure. Keep credentials and private workflow exports local.

- [Convert public CSV rows into JSON](tasks/csv-to-json.md) — `parse_csv`
- [Locate invalid JSON before an import](tasks/validate-json.md) — `validate_json`
- [Extract a field from JSON with JSONPath](tasks/jsonpath.md) — `json_query`
- [Find documentation for an n8n node](tasks/n8n-node-docs.md) — `extract_page`
- [Inspect the nodes in an n8n workflow](tasks/n8n-workflow-nodes.md) — `inspect_n8n_workflow`
- [Explain a five-field cron schedule](tasks/explain-cron.md) — `explain_cron`

Manual n8n examples for review only

- [Double-check a monthly automation schedule](../integrations/recovery/explain-cron.json)
- [Replace a failed JSONPath reader for a job queue](../integrations/recovery/jsonpath.json)

## Diagnose an inaccessible web page

Check crawl rules, response headers and redirects before requesting a screenshot. A rendered error page is still an error. Never try to override access rules.

- [Read a site's robots.txt rules](tasks/robots-txt.md) — `read_robots_txt`
- [Read page status and response headers](tasks/http-headers.md) — `inspect_http_headers`
- [Inspect a public URL redirect chain](tasks/redirect-chain.md) — `read_redirect_chain`
- [Capture a public webpage at an exact viewport](tasks/website-screenshot.md) — `get_viewport_screenshot`

## Plan a dependency update across ecosystems

Match coordinates to the intended registry and inspect the selected release. Download counts measure activity and cannot confirm compatibility.

- [Look up a Maven Central release](tasks/maven-latest.md) — `get_maven_versions`
- [Read a versioned Maven POM](tasks/maven-pom.md) — `extract_page`
- [Find a Go module version](tasks/go-module-version.md) — `get_go_version`
- [Look up a RubyGems version](tasks/rubygems-version.md) — `get_ruby_version`
- [Read a crate download count](tasks/crates-downloads.md) — `get_crate_metadata`

## Monitor a public project for changes

Compare the release tag and root files with your saved baseline. Check the date on each issue and feed item before including it in an update.

- [Find a stable GitHub release tag](tasks/github-latest-release.md) — `get_github_release`
- [List the root of a GitHub repository](tasks/github-root-files.md) — `extract_page`
- [Sample open GitHub issues](tasks/github-open-issues.md) — `list_repository_issues`
- [Read the latest headlines from an Atom feed](tasks/atom-headlines.md) — `read_tech_feed`

## Schedule a report for another time zone

Confirm the country, local date and scheduler zone. Apply the holiday calendar for that jurisdiction. A cron expression alone cannot encode a holiday policy.

- [Find a country's capital and currency](tasks/country-profile.md) — `lookup_country`
- [Read local time in a named time zone](tasks/local-time.md) — `get_local_time`
- [List national holidays by country and year](tasks/national-holidays.md) — `list_holidays`
- [Prepare a daily cron expression](tasks/daily-cron.md) — `generate_cron_expression`

Manual n8n examples for review only

- [Switch time sources before scheduling a notification](../integrations/recovery/local-time.json)

## Check a public reference or location

Use ISBN for books and a named article for background. Verify the place and coordinate order before interpreting a result for elevation.

- [Find a book title by ISBN](tasks/isbn-lookup.md) — `lookup_book_by_isbn`
- [Retrieve an English Wikipedia summary](tasks/wikipedia-summary.md) — `extract_page`
- [Find coordinates for a city and country](tasks/city-coordinates.md) — `extract_page`
- [Read elevation at geographic coordinates](tasks/elevation.md) — `get_elevation`

## Prepare a dated multi-currency summary

Match the base and quote currencies and preserve the observation date. Count rows per category before formatting the output. Use only synthetic or public rows.

- [Read a current exchange rate](tasks/exchange-rate.md) — `get_exchange_rate`
- [Look up a dated currency exchange rate](tasks/historical-exchange-rate.md) — `get_dated_exchange_rate`
- [Count CSV rows by category](tasks/csv-group-count.md) — `group_csv_rows`
- [Build a Markdown table from CSV](tasks/csv-to-markdown.md) — `csv_to_markdown`
- [Format JSON for a configuration review](tasks/format-json.md) — `format_json`

Manual n8n examples for review only

- [Find a backup for a build timing table](../integrations/recovery/csv-to-markdown.json)
