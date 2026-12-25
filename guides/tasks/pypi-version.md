# Find the current PyPI release

A release lookup helps check a proposed dependency upgrade before a build.

## Prepare the request

Use a PyPI distribution name, which can differ from its Python import name. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "What is the newest version of openpyxl on PyPI for our spreadsheet worker?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_pypi_version`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the normalized project name and version. Verify the supported Python range separately before proposing an update.

## Reuse or switch

Refresh before changing a lockfile.

The sample used [CLIrank](https://olkot.com/resources/clirank) on 2026-12-24. The plan suggested [OpenCurrent Packages](https://olkot.com/resources/opencurrent-packages) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/clirank.md) · [All tasks](../README.md)
