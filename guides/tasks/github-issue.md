# Look up a GitHub issue by number

Issue numbers are unique within a repository. The same number can exist in thousands of projects.

## Prepare the request

Include the owner, repository and numeric issue number. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Read the title of issue #123 in GitHub rust-lang/rust.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_repository_issue`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the number, project and title. If the URL resolves to a pull request, preserve that distinction in the answer.

## Reuse or switch

Recheck before using its title in release notes.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [GitMCP](https://olkot.com/resources/gitmcp) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
