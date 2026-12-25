# Inspect the nodes in an n8n workflow

A node inventory helps review a small workflow without running it.

## Prepare the request

Use only a synthetic workflow fragment. Remove credentials, webhook URLs, customer data and real identifiers. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Which nodes are in this n8n workflow `{\"nodes\":[{\"name\":\"Delay\",\"type\":\"n8n-nodes-base.wait\",\"parameters\":{}}],\"connections\":{}}`?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `inspect_n8n_workflow`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match every node name and type against the input. A list of nodes does not prove the connections are correct or the workflow is safe to execute.

## Reuse or switch

Recheck after changing the workflow structure.

The sample used [BridgeCore](https://olkot.com/resources/bridgecore) on 2026-12-24. The plan suggested [Benchline](https://olkot.com/resources/benchline) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/bridgecore.md) · [All tasks](../README.md)
