# Read a versioned Maven POM

Inspect declared dependencies and parent references without running a Maven build.

## Prepare the request

Provide the group, artifact and exact version in that order. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Please get the Maven POM for org.apache.commons:commons-pool2:2.12.0.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `extract_page`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the project coordinates. Leave inherited properties and version placeholders unresolved unless the parent definitions were also read.

## Reuse or switch

Read again when a coordinate changes.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
