# Look up a RubyGems version

Check the current gem release before comparing it with a Gemfile lock entry.

## Prepare the request

Supply one published gem name. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "What's the latest version of the sidekiq gem on RubyGems?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_ruby_version`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the name, version and platform. A platform-specific build should not replace another platform silently.

## Reuse or switch

Refresh before comparing with a newly generated lockfile.

The sample used [Fetchgate](https://olkot.com/resources/fetchgate) on 2026-12-24. The plan suggested [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/fetchgate.md) · [All tasks](../README.md)
