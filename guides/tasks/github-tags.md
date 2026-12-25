# List published Git tags

Tags identify references. They may include experiments and maintenance branches.

## Prepare the request

Supply a public GitHub URL or owner and repository pair. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Which tags does github.com/encode/starlette publish?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `list_repository_tags`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Keep tag names intact. Never sort them as plain text to select the newest stable release. Check release metadata separately for that decision.

## Reuse or switch

Refresh after a new tag is pushed.

The sample used [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/eat-sleep-code-toolbox.md) · [All tasks](../README.md)
