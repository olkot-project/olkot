# Find a book title by ISBN

An ISBN can identify an edition more precisely than a title search.

## Prepare the request

Supply the ISBN from the intended edition as text. Keep any leading zeros. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "What title corresponds to ISBN 9780131103627 in Open Library?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `lookup_book_by_isbn`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the identifier and title. A different edition may share the title while having another publisher or format.

## Reuse or switch

Recheck when changing editions.

The sample used [Cyanheads Open Library](https://olkot.com/resources/cyanheads-openlibrary) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/cyanheads-openlibrary.md) · [All tasks](../README.md)
