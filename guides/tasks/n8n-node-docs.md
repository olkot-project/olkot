# Find documentation for an n8n node

Read the node manual before mapping workflow parameters.

## Prepare the request

Supply the exact public node name. Keep workflow secrets and connection data out of the query. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Where can I find the manual for the n8n Wait node?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `extract_page`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Confirm the n8n documentation host, node name and relevant parameter section. Check the installed node version separately.

## Reuse or switch

Refresh after updating n8n or changing node versions.

The sample used [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) on 2026-12-24. The plan suggested [Citrel Reader](https://olkot.com/resources/citrel-reader) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/eat-sleep-code-toolbox.md) · [All tasks](../README.md)
