## Audit: Liability Cap Comparison

### Summary of Changes

| Element | v1 (Original) | v2 (Current) | Direction |
|--------|---------------|--------------|-----------|
| **Cap base** | 12 months fees | 6 months fees | ⬇️ **Worse for Provider** |
| **Exceptions** | None | Indemnification + Confidentiality breach | ⬆️ **Worse for Provider** |

---

### Detailed Analysis

#### 1. **Cap Reduction: 12 → 6 Months**

| Impact | Assessment |
|--------|------------|
| **Financial exposure** | Cap effectively halved |
| **Practical effect** | For stable contracts, minimal; for ramping/growing accounts, disproportionately punitive |
| **Negotiation posture** | Suggests Provider accepted weaker terms or undervalued risk |

**Risk scenario**: Client pays $100K/year, suffers $75K damages in month 18. v1: full $100K recoverable; v2: only $50K capped—Provider exposed to $25K excess.

#### 2. **New Exceptions: Two Carve-Outs**

These are **unilateral concessions** that gut the cap's protective function in high-frequency, high-severity claim categories:

| Exception | Why It Matters |
|-----------|---------------|
| **Indemnification** | Third-party IP infringement, privacy violations, regulatory claims—often catastrophic and outside Provider's control |
| **Breach of confidentiality** | Easy to allege, hard to disprove; statutory damages possible (e.g., GDPR, state privacy laws) |

**Structural problem**: These exceptions swallow the rule. The cap now protects only against **direct damages for non-confidentiality contract breaches**—a narrow slice of realistic exposure.

---

### What v2 Actually Protects Against

```
Protected:  Delayed deliverables, minor SLA misses, 
            ordinary negligence in performance
            
Unprotected: IP lawsuits, data breaches, regulatory fines, 
             reputational harm from leaked data
```

---

### Critical Gaps in v2

| Issue | Explanation |
|-------|-------------|
| **No mutual symmetry** | If this is one-way Provider liability, Client retains uncapped recourse |
| **No deductible/floor** | First dollar exposure on excepted claims |
| **No insurance backstop requirement** | No obligation for Client to maintain coverage |
| **No consequential damages exclusion preserved** | Exception language doesn't reaffirm lost profits exclusion |
| **"Indemnification" scope undefined** | Broad vs. narrow? Includes defense costs? |

---

### Redline Recommendations

```diff
+ Provider's aggregate liability shall not exceed fees paid in the 
+ 12 months preceding the claim. 

+ Notwithstanding the foregoing, this cap shall not apply to: 
+ (a) Provider's indemnification obligations under Section [X], 
+     solely to the extent of third-party claims; and 
+ (b) Provider's gross negligence, willful misconduct, or 
+     violation of applicable privacy laws.

+ In no event shall Provider be liable for consequential, 
+ incidental, or punitive damages.
```

**Minimum viable compromise** if 6 months is non-negotiable:
- Add **sub-caps** to exceptions (e.g., 2x annual fees for indemnification)
- Require **claim notice and control rights** before indemnity triggers
- Exclude **statutory damages** from confidentiality exception

---

### Verdict

| Criterion | Rating |
|-----------|--------|
| vs. v1 | **Materially weaker** |
| Market standard | Below median for B2B SaaS |
| Acceptable without negotiation? | No |

The clause reflects either **(a)** Provider desperation, **(b)** unilateral Client template adoption, or **(c)** failure to model loss scenarios against actual claims history.