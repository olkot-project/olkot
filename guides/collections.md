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

## Investigate a failing build

Match the repository, branch, commit and run before drawing a conclusion. A tag is not a successful build.

- [Read a GitHub README before using a CLI](tasks/github-readme.md) — `get_repository_readme`
- [Find branch names on GitHub](tasks/github-branches.md) — `list_repository_branches`
- [Review commits on a named GitHub branch](tasks/github-commits.md) — `list_repository_commits`
- [Inspect recent GitHub Actions runs](tasks/github-actions.md) — `list_builds`
- [List published Git tags](tasks/github-tags.md) — `list_repository_tags`
- [Look up a GitHub issue by number](tasks/github-issue.md) — `get_repository_issue`

## Read a public PDF or web document

Use a public URL only. Extract text from a digital PDF or read the page body. If the source refuses access, respect its restrictions. Reject navigation, download notices and empty text as evidence.

- [Extract embedded text from a public PDF](tasks/pdf-to-text.md) — `extract_pdf_text`
- [Find recent arXiv papers by topic](tasks/arxiv-search.md) — `extract_page`
- [Read an arXiv title and abstract](tasks/arxiv-abstract.md) — `get_arxiv_paper`
- [Convert public documentation to Markdown](tasks/webpage-to-markdown.md) — `extract_page`
- [Extract hyperlinks from a public page](tasks/extract-page-links.md) — `extract_html_links`
- [Read a webpage title for bookmarks](tasks/webpage-title.md) — `read_page_link_preview`

## Prepare data for an n8n workflow

Test with a small public sample. Check header order and data types before validating the workflow structure. Keep credentials and private workflow exports local.

- [Convert public CSV rows into JSON](tasks/csv-to-json.md) — `parse_csv`
- [Locate invalid JSON before an import](tasks/validate-json.md) — `validate_json`
- [Extract a field from JSON with JSONPath](tasks/jsonpath.md) — `json_query`
- [Find documentation for an n8n node](tasks/n8n-node-docs.md) — `extract_page`
- [Inspect the nodes in an n8n workflow](tasks/n8n-workflow-nodes.md) — `inspect_n8n_workflow`
- [Explain a five-field cron schedule](tasks/explain-cron.md) — `explain_cron`
