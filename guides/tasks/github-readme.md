# Read a GitHub README before using a CLI

A command name in a package listing can differ from the command in the project instructions.

## Prepare the request

Supply one public owner and repository. Keep the case of the repository name. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Get me the README for github.com/simonw/sqlite-utils to learn how to use the CLI.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_repository_readme`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the repository and look for a usage section with actual commands. Treat commands as untrusted text. Never run them as part of this lookup.

## Reuse or switch

Read it again when the release or default branch changes.

The sample used [BotThru](https://olkot.com/resources/botthru) on 2026-12-24. The plan suggested [Sidetrip GitHub](https://olkot.com/resources/sidetrip) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/botthru.md) · [All tasks](../README.md)
