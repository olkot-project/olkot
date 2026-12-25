# Extract embedded text from a public PDF

Start with the document text layer when indexing a searchable PDF.

## Prepare the request

Supply a direct public PDF URL. Use blank forms or other public examples without personal data. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Turn https://www.irs.gov/pub/irs-pdf/f1040.pdf into plain text so our indexer can parse it.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `extract_pdf_text`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check a known heading, page coverage and reading order. A download receipt is insufficient. A scanned page may need OCR instead.

## Reuse or switch

Refresh when the source document or its edition changes.

The sample used [Faceabot PDF](https://olkot.com/resources/faceabot-pdf) on 2026-12-24. The plan suggested [PDF Efforts](https://olkot.com/resources/pdf-efforts) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/faceabot-pdf.md) · [All tasks](../README.md)
