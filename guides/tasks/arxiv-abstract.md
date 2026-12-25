# Read an arXiv title and abstract

An identifier lookup avoids confusing a paper with a similarly named result.

## Prepare the request

Supply the arXiv identifier. Keep the revision suffix when requesting a particular revision. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Show the title and abstract for arXiv paper 2210.03629.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_arxiv_paper`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the paper ID and revision before quoting metadata. Require the original abstract.

## Reuse or switch

Recheck when a new revision matters.

The sample used [MCPGrid arXiv](https://olkot.com/resources/mcpgrid-arxiv) on 2026-12-24. The plan suggested [Cyanheads arXiv](https://olkot.com/resources/cyanheads-arxiv) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/mcpgrid-arxiv.md) · [All tasks](../README.md)
