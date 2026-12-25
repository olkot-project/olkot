# Find recent arXiv papers by topic

Retrieve a small set of recent preprints to seed a literature review.

## Prepare the request

Use one topic and an explicit result count. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Pull three latest arXiv papers on computer vision for a literature review.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `extract_page`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check for distinct arXiv identifiers, relevant titles and submission dates. Separate revisions from new papers. Preprint status does not establish peer review.

## Reuse or switch

Repeat when the review cutoff advances.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
