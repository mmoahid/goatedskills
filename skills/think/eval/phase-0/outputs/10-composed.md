I'll execute this pipeline step by step, passing context forward.

---

## STEP 1: five-whys — Root-cause iteration

**Starting symptom:** `UNABLE_TO_VERIFY_LEAF_SIGNATURE` / "unable to verify the first certificate"

| Why? | Answer |
|------|--------|
| 1. Why does the handshake fail? | The client cannot build a complete trust chain from the server certificate to a trusted root |
| 2. Why can't it build the chain? | The server sent only its leaf certificate, missing intermediate CA certificates |
| 3. Why does missing intermediates break it? | Node.js (OpenSSL) has no way to discover/download missing intermediate certs automatically in the default path |
| 4. Why doesn't Node.js have the intermediates? | The server's `cert` config only included `server.crt`, not the `ca-bundle` / chain file |
| 5. Why is this the most common failure mode? | Developers test in browsers (which AIA-fetch or cache intermediates) and assume Node.js behaves identically |

**Root cause layer reached:** Trust-store / certificate presentation layer — the server misconfigures its sent chain, and Node.js's OpenSSL-based validator strictly requires a complete path.

---

## STEP 2: feynman — Simple step-by-step explanation

*(Building from Step 1's finding that the chain is incomplete)*

Imagine you're at a border crossing proving your identity:

1. **The "hello" (ClientHello/ServerHello):** Your Node.js app and the server agree on encryption. Like two people agreeing to speak in a secret code.

2. **The server shows its badge (Certificate message):** The server sends its certificate — its "passport." But a passport alone isn't enough; you need to know which government issued it, and whether you trust that government.

3. **The chain of trust:** A real passport has a chain: your photo ID → state that issued it → federal government you trust. The server's certificate needs the same: **leaf cert → intermediate CA → root CA** (that lives in your computer's trust store).

4. **Where it breaks:** The server only hands you the "leaf" — the bottom document. You ask "who issued this?" and get silence. Node.js looks in its bag of trusted roots (Mozilla's CA list, baked into Node/OpenSSL), but can't bridge the gap. **The "first certificate" it can't verify is the leaf — because there's no parent to validate it against.**

5. **The rejection:** OpenSSL returns `X509_V_ERR_UNABLE_TO_VERIFY_LEAF_SIGNATURE`. Node.js turns this into the error you see. The TCP connection closes.

---

## STEP 3: ecc-blueprint — Actionable triage checklist

*(Decomposing from Steps 1-2 into debug plan)*

### □ VERIFY: What did the server actually send?
```bash
openssl s_client -connect host:443 -showcerts </dev/null
# Count certificates in output. 1 cert = chain broken. 2+ = investigate further.
```

### □ ISOLATE: Does the chain validate externally?
```bash
openssl verify -CAfile /dev/null -untrusted chain.pem server.crt
# Or use SSL Labs scan to see what browsers receive vs. what OpenSSL sees
```

### □ TRIAGE: Which of the 3 root causes?

| Check | If YES → Root Cause |
|-------|---------------------|
| `openssl s_client` shows only 1 cert; browser works | **RC1: Server missing intermediate chain** — fix server config to send `fullchain.pem` |
| `NODE_EXTRA_CA_CERTS` or `ca:` option recently added; still fails | **RC2: Custom CA file missing intermediates** — include complete chain in custom CA bundle |
| Proxy/VPN/enterprise middlebox present; different cert in `s_client` vs. browser | **RC3: TLS interception / corporate proxy** — add proxy's CA to Node.js trust store, or bypass for target |

### □ VALIDATE FIX:
```bash
node -e "require('https').get('https://target', r => console.log('OK'))"
```

---

## FINAL SYNTHESIZED ANSWER

When Node.js throws **"unable to verify the first certificate,"** here's what's actually happening from network bytes to failure:

### The Journey

| Stage | What Happens | Where It Breaks |
|-------|-------------|-----------------|
| **TCP** | SYN, SYN-ACK, ACK — connection opens | ✓ Fine |
| **TLS Handshake** | ClientHello → ServerHello → Certificate | Server sends **only leaf cert** |
| **Chain Building** | OpenSSL walks: leaf → issuer → ... → trusted root | **Dead end** — no intermediate to link leaf to root |
| **Signature Verify** | Each link's signature checked with parent's public key | Can't verify leaf's signature — no parent cert loaded |
| **Result** | `X509_V_ERR_UNABLE_TO_VERIFY_LEAF_SIGNATURE` → JS error | Connection aborted |

### The 3 Most Common Root Causes

1. **Server misconfiguration (80% of cases):** The server sends only its leaf certificate, not the full chain. Browsers hide this via AIA fetching and cached intermediates. Node.js does not. **Fix:** Configure server with `fullchain.pem` (leaf + intermediates concatenated).

2. **Incomplete custom CA bundle:** Using `NODE_EXTRA_CA_CERTS` or the `ca:` option with only a root or leaf, missing intermediates. **Fix:** Include the complete chain in your custom CA file, ordered leaf→intermediate→root.

3. **TLS interception / corporate proxy:** A middlebox presents a different certificate chain that Node.js doesn't trust (unlike browser which uses the OS trust store with enterprise CAs). **Fix:** Add the proxy's CA certificate to Node's trust store via `NODE_EXTRA_CA_CERTS`, or configure proxy exemptions.

### The Key Insight

Node.js uses OpenSSL with **strict path building** and **no AIA chasing**. Browsers are lenient; Node.js is not. The error name is slightly misleading — it's not that the first certificate is "bad," it's that Node.js **cannot verify it** because the chain to a trusted anchor is incomplete.