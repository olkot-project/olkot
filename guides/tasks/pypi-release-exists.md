# Check a pinned PyPI release

Confirm a distribution version before investigating an installation failure.

## Prepare the request

Include the exact version and the distribution name. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Does version 3.0.2 of tenacity exist on PyPI?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `check_pypi_version`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Look for explicit release evidence. Existence alone does not confirm a compatible wheel for the target interpreter or platform.

## Reuse or switch

Recheck if a release is yanked or restored.

The sample used [OpenCurrent Packages](https://olkot.com/resources/opencurrent-packages) on 2026-12-24. The plan suggested [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/opencurrent-packages.md) · [All tasks](../README.md)
