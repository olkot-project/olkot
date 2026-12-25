# Find the usage example in an npm README

A package README can show import syntax and required arguments without installing dependencies.

## Prepare the request

Supply an unscoped package name. Request the README, not its dependency list. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Read the npm README for p-map to find an example of concurrent iteration.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_npm_readme`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the package name and find a code example that actually invokes the API. Do not execute downloaded instructions.

## Reuse or switch

Check the documentation for the intended release before copying syntax.

The sample used [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) on 2026-12-24. The plan suggested [LinkVet](https://olkot.com/resources/linkvet) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/eat-sleep-code-toolbox.md) · [All tasks](../README.md)
