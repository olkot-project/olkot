# Sample open GitHub issues

Use a small issue sample to check whether a symptom has already been reported.

## Prepare the request

Name a public project and request open issues. Ask for a small sample. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Show a few open issues in the GitHub repository rust-lang/rust.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `list_repository_issues`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the repository, state and issue number. Exclude pull requests if the provider mixes them into the issues list.

## Reuse or switch

Recheck state before linking an issue in a triage note.

The sample used [Sidetrip GitHub](https://olkot.com/resources/sidetrip) on 2026-12-24. The plan suggested [GitPicker](https://olkot.com/resources/gitpicker) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/sidetrip.md) · [All tasks](../README.md)
