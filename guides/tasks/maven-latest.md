# Look up a Maven Central release

An artifact name alone can match unrelated projects under different group IDs.

## Prepare the request

Provide groupId and artifactId separated by a colon. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Get the latest version of com.google.code.gson:gson on Maven Central for a dependency update.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_maven_versions`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check both identifiers and the release field. A snapshot or a classifier is not interchangeable with a stable release.

## Reuse or switch

Refresh when the dependency review begins.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
