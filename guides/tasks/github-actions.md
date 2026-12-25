# Inspect recent GitHub Actions runs

Use the run list to distinguish a queued build from a completed failure.

## Prepare the request

Provide the public repository slug. This read never starts a workflow. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Get the recent GitHub Actions workflow runs for pallets/jinja.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `list_builds`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the workflow and commit. Require a completed status before interpreting the conclusion. A pending run can have a null conclusion.

## Reuse or switch

Refresh when the relevant run finishes or a new commit is pushed.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
