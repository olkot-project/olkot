# Find branch names on GitHub

Check branch spelling before requesting a tree or commit history.

## Prepare the request

Choose one public project and request a sample of branch names. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Get me some GitHub branch names for home-assistant/core.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `list_repository_branches`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Preserve slashes and case. A partial list cannot establish that a branch is missing or identify the default branch.

## Reuse or switch

Recheck if a subsequent reference lookup fails.

The sample used [GitPicker](https://olkot.com/resources/gitpicker) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/gitpicker.md) · [All tasks](../README.md)
