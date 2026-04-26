## Verification of Accuracy Claim

### Basic Calculation

| Metric | Value |
|--------|-------|
| TP | 1,820 |
| FP | 210 |
| FN | 180 |
| TN | 590 |
| **Total** | **2,800** |

**Accuracy** = (TP + TN) / Total = (1,820 + 590) / 2,800 = **2,410 / 2,800 = 86.1%**

## Finding: The Claim Is **Incorrect**

The reported 94% accuracy **overstates performance by nearly 8 percentage points**. The correct accuracy is **86.1%**.

---

## Deeper Concerns

### 1. **Severe Class Imbalance**
- **Positive class**: 2,000 instances (71.4%)
- **Negative class**: 800 instances (28.6%)

The model could achieve 71.4% accuracy by predicting positive for everything. The modest gain to 86.1% suggests limited real discriminative power.

### 2. **Asymmetric Error Costs**
| Metric | Value | Interpretation |
|--------|-------|----------------|
| Sensitivity (Recall) | 1,820 / 2,000 = **91.0%** | Finds most positives |
| Specificity | 590 / 800 = **73.8%** | Struggles with negatives |
| Precision | 1,820 / 2,030 = **89.7%** | Moderate false alarm rate |
| NPV | 590 / 770 = **76.6%** | Concerning miss rate |

**Critical issue**: The model **misses 23.4% of negative cases** (180/770 predicted negatives are actually positive). If this is medical diagnosis, fraud detection, or safety-critical: **dangerous**.

### 3. **Possible Explanation for the 94% Figure**
- **Training accuracy** reported instead of test/validation?
- Cherry-picked subset or different dataset?
- Arithmetic error (e.g., (TP+TN)/(TP+TN+FP) ignoring FN)?
- Willful misrepresentation?

### 4. **Recommended Alternative Metrics**
Given imbalance, accuracy is misleading. Report instead:
- **Balanced accuracy**: (0.910 + 0.738) / 2 = **82.4%**
- **F1-score**: 2 × (0.897 × 0.910) / (0.897 + 0.910) = **0.903**
- **MCC**: ~0.66 (moderate correlation)

---

## Summary

| Issue | Severity |
|-------|----------|
| Accuracy claim is factually wrong | 🔴 **Critical** |
| Class imbalance hidden by headline metric | 🔴 **Critical** |
| Poor specificity / high false negative rate among predicted negatives | 🟡 **High** if negatives matter |
| Possible data leakage or reporting malpractice | 🟡 **Investigate** |

**Recommendation**: Reject the report pending audit. Demand stratified metrics, confidence intervals, and clarification of the 94% provenance.