# Find a stable GitHub release tag

A tag list can include prereleases or tags without a published release.

## Prepare the request

Specify the public repository and request the latest stable release tag. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "I need the tag of the latest stable release for GitHub project gohugoio/hugo for our build.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_github_release`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Read the release tag verbatim, including any v prefix. Reject drafts and prereleases. A missing release cannot be replaced with a commit.

## Reuse or switch

Refresh before preparing a release comparison.

The sample used [ReadM3](https://olkot.com/resources/readm3) on 2026-12-24. The plan suggested [BotThru](https://olkot.com/resources/botthru) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/readm3.md) · [All tasks](../README.md)
