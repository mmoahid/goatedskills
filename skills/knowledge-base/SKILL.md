---
name: knowledge-base
description: Local knowledge base with semantic search. Ingest URLs, files, and text. Query via natural language. Use when user wants to save, search, or manage reference material.
related_skills: [perplexity, context7-docs, memory-systems, web-to-markdown, lastXdays]
---

# Knowledge Base

## Commands
- Ingest: `node {baseDir}/scripts/ingest.js "<url_or_text>" [--tags X] [--title Y] [--type article|note|tweet|pdf]`
- Query: `node {baseDir}/scripts/query.js "<question>" [--limit N] [--threshold 0.3] [--tags X]`
- List: `node {baseDir}/scripts/list.js [--type X] [--tag X] [--recent N]`
- Delete: `node {baseDir}/scripts/delete.js <source_id>`
- Stats: `node {baseDir}/scripts/stats.js`
- Bulk: `node {baseDir}/scripts/bulk-ingest.js <urls_file> [--tags X]`

## Examples
- "Save this article to the knowledge base" → ingest
- "What do I know about RAG systems?" → query
- "Show recent KB entries" → list --recent 10

## Notes
- baseDir = `/home/podhi/.openclaw/skills/knowledge-base`
- Database: `{baseDir}/data/knowledge.db`
- Embeddings via OpenAI text-embedding-3-small (1536-dim)
- Cosine similarity search across all chunks
