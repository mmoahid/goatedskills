---
name: x-thread-fetcher
description: Detect Twitter (X) links in user queries and automatically fetch the full thread and associated comments using a Grok sub-agent for accurate, real-time context. Use when the user provides an X-link (twitter.com or x.com) or requests to fetch a Twitter thread. This skill enables a permanent behavior shift for handling X-links.
---

# X Thread Fetcher

This skill implements an automatic trigger for fetching Twitter threads and comments whenever an X-link is detected in the user's message.

## Trigger Conditions
- Scan the user's query for URLs containing 'twitter.com' or 'x.com'.
- If found, and the context suggests discussion, analysis, or need for full content (e.g., not just sharing a link), proceed.
- Do not trigger if the link is incidental or if fetching isn't relevant to the task.

## Workflow
1. **Extract Link**: Identify the primary X-link from the query.
2. **Spawn Sub-Agent**: Use `sessions_spawn` to create a sub-agent:
   - model: "xai/grok-4"
   - task: "Fetch the full Twitter thread and all associated comments for this URL: [EXTRACTED_URL]. Provide the content word-for-word, including usernames, timestamps, text, and any media descriptions. Structure as a markdown thread."
   - mode: "run" (one-shot)
   - thinking: "low" (efficient)
3. **Incorporate Results**: Once the sub-agent announces completion, integrate the fetched content into your response context.
4. **Fallback**: If sub-agent fails (e.g., rate limits), use `browser` tool with action="snapshot" on the URL to capture the thread visually/textually.
5. **Respond**: Use the full context to answer the user's query, referencing the thread as needed.

## Architecture Considerations
- **Sub-Agent for Fetching**: Isolates Grok model usage for Twitter-specific knowledge (Grok has native Twitter integration via xAI).
- **X.com Integration Hook**: Future enhancement could add direct API calls if X API credentials are provided (check TOOLS.md). Currently relies on Grok's capabilities.
- **Repeatability**: This skill is scanned before every reply; it will auto-activate on matching queries without explicit invocation.

## Verification
After fetching, cross-check a sample quote from the thread against public sources if possible.

## Risks
- Grok may have rate limits or incomplete access.
- Privacy: Ensure fetched content isn't sensitive before incorporating.

Always confirm with the user if the fetch seems unnecessary.
