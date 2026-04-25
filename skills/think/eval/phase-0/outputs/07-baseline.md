## 1. URL Parsing & HSTS Check

Chrome parses the URL, checks its **HSTS preload list** (GitHub is on it), and upgrades to HTTPS before any network call. It also checks the cache for a fresh entry.

**What could go wrong:** Corrupted HSTS list or malware intercepting at this layer could force HTTP downgrade (strip TLS).

---

## 2. DNS Resolution

Chrome checks **DNS cache** → OS cache → configured resolver (often ISP or 8.8.8.8/1.1.1.1). The resolver recursively queries root → `.com` TLD → GitHub's authoritative nameservers for the A/AAAA record.

**What could go wrong:** DNS hijacking, stale cache (NXDOMAIN or wrong IP), resolver failure, or high latency on recursive queries.

---

## 3. TCP Three-Way Handshake

Chrome sends **SYN** to GitHub's IP (port 443); server replies **SYN-ACK**; client sends **ACK**. Sequence numbers are synchronized, connection established.

**What could go wrong:** SYN flood (server drops it), firewall blocking outbound 443, NAT table full, or asymmetric routing causing ACK loss.

---

## 4. TLS Handshake

Client and server negotiate version (TLS 1.2/1.3), cipher suite, and exchange keys. Client sends **ClientHello**; server responds with certificate + **ServerHello**; key exchange follows; **Finished** messages verify. For TLS 1.3 this completes in 1-RTT (0-RTT if resuming).

**What could go wrong:** Certificate expired/invalid (ERR_CERT_AUTHORITY_INVALID), cipher mismatch, SNI blocking, or middlebox breaking TLS 1.3. OCSP/CRL checks can add latency or fail closed.

---

## 5. HTTP Request & Server Processing

Chrome sends `GET / HTTP/2` with headers (Host, User-Agent, cookies, Accept-Encoding). GitHub's edge (Fastly/CDN) routes to origin; load balancers distribute to app servers; backend queries databases/cache; assembles HTML response.

**What could go wrong:** 502/503 (upstream down), 429 (rate limited), cookie corruption causing auth loop, or slow query making TTFB >2s.

---

## 6. Response & Streaming Download

Server responds with `200 OK`, headers (`content-type: text/html`, `cache-control`, `set-cookie`), and body streamed in frames. Chrome reads the first bytes to determine encoding.

**What could go wrong:** Truncated response (network drop), wrong `Content-Type` (download instead of render), or gzip/brotli decompression failure.

---

## 7. Parsing & DOM Construction

HTML tokenizer parses bytes → tokens → **DOM tree**. Encountering `<link>`, `<script>`, `<img>` triggers **preloader scanner** to speculatively fetch critical subresources. CSS fetched in parallel begins **CSSOM** construction.

**What could go wrong:** Malformed HTML triggers quirks mode; huge inline script blocks parsing (without `async/defer`); or missing charset declaration causes mojibake.

---

## 8. Render Tree & Layout

DOM + CSSOM merge into **render tree** (only visible elements). **Layout** (reflow) calculates exact geometry: box dimensions, positions, text wrapping. For complex pages this can be expensive.

**What could go wrong:** CSS `display: none` on root hides everything; layout thrashing from JavaScript reading then writing styles; or deeply nested flexbox/grid causing exponential slowdown.

---

## 9. Paint & Composite

Layers are painted into bitmaps (GPU textures if accelerated). **Compositing** flattens layers in correct z-order. Chrome's **Skia** rasterizes; **Viz** service composites final frame to screen.

**What could go wrong:** GPU process crash (falls back to software, slow), memory exhaustion on too many layers, or forced synchronous layout invalidating paint.

---

## 10. JavaScript Execution & Hydration

Scripts execute (V8 engine), potentially mutating DOM, fetching more data (XHR/fetch), attaching event listeners. For SPAs like parts of GitHub, this "hydrates" interactivity.

**What could go wrong:** JS error halts execution, infinite `setState` loop, memory leak in closure, or third-party script blocking main thread (long tasks >50ms).