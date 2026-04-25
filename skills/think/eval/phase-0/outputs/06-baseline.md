# Transformer Self-Attention: From Intuition to Mechanics

## The Core Idea: "Weighted Averaging with Context-Aware Weights"

Before any math, here's what self-attention actually *does*:

> For every word in a sentence, it computes a new representation by taking a weighted average of **all** words in the sentence—including itself. The weights aren't fixed; they're computed dynamically based on "how relevant is word B to understanding word A right now?"

Think of it like being in a meeting where everyone speaks. When you process what Alice just said, you don't listen equally to everyone—you attend more to Bob's prior objection and less to Charlie's unrelated tangent. The "attention weights" are your dynamic focus.

---

## The Three Roles: Query, Key, Value

This is the crucial abstraction. Every word plays **three roles simultaneously**:

| Role | Analogy | Purpose |
|------|---------|---------|
| **Query** | "I'm looking for..." | What *this* word needs to know |
| **Key** | "I contain information about..." | What *other* words offer |
| **Value** | "My actual content is..." | What gets passed along if selected |

For word *i*, the attention mechanism asks: "How much does word *j*'s **Key** match my **Query**?" That match score becomes the weight for word *j*'s **Value**.

---

## The Math, Step by Step

### Setup

You have a sequence of *n* tokens. Each starts as a vector (from an embedding lookup). Stack them into a matrix:

$$X \in \mathbb{R}^{n \times d_{model}}$$

Each row is one token's representation.

### Learned Linear Projections

We learn three weight matrices that project into lower-dimensional spaces (typically $d_k = d_v = d_{model}/h$ for *h* heads, but ignore heads for now):

$$W_Q \in \mathbb{R}^{d_{model} \times d_k}, \quad W_K \in \mathbb{R}^{d_{model} \times d_k}, \quad W_V \in \mathbb{R}^{d_{model} \times d_v}$$

Compute for all tokens at once (the matrix multiplication that makes GPUs happy):

$$Q = XW_Q, \quad K = XW_K, \quad V = XW_V$$

Now $Q, K \in \mathbb{R}^{n \times d_k}$ and $V \in \mathbb{R}^{n \times d_v}$.

### Attention Scores: Dot Product Similarity

For token *i* attending to token *j*, compute raw score as query-key dot product:

$$\text{score}(i,j) = q_i \cdot k_j = q_i k_j^\top$$

In matrix form for the full sequence:

$$\text{Scores} = QK^\top \in \mathbb{R}^{n \times n}$$

Entry $(i,j)$ = how much token *i* should attend to token *j*.

**Why dot product?** It measures directional alignment. If $q_i$ and $k_j$ point the same way, the score is large and positive. Orthogonal? Zero. Opposite? Negative.

### Scaling

Divide by $\sqrt{d_k}$. This prevents the dot products from growing too large in high dimensions (variance scales with dimension), which would push softmax into extreme regions with vanishing gradients:

$$\text{Scaled Scores} = \frac{QK^\top}{\sqrt{d_k}}$$

### Softmax: Scores → Probabilities

Apply softmax row-wise to get normalized attention weights:

$$A = \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right) \in \mathbb{R}^{n \times n}$$

Row *i* of $A$ sums to 1: the distribution of token *i*'s attention across all positions.

### Weighted Sum of Values

The output for each token is the weighted sum of all value vectors, using attention weights:

$$\text{Attention}(Q,K,V) = AV \in \mathbb{R}^{n \times d_v}$$

Row *i*: $\sum_{j=1}^n A_{ij} v_j$ — a convex combination of all value vectors.

---

## The Full Picture as One Equation

$$\text{Attention}(Q,K,V) = \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$

Or with explicit dimensions:

$$\underbrace{\text{softmax}\left(\frac{\overbrace{XW_Q}^{Q}\overbrace{W_K^\top X^\top}^{K^\top}}{\sqrt{d_k}}\right)}_{A \in \mathbb{R}^{n \times n}}\underbrace{XW_V}_{V \in \mathbb{R}^{n \times d_v}}$$

---

## Why This Design Works

| Property | How Attention Achieves It |
|----------|--------------------------|
| **Parallelizable** | No recurrence; one matrix multiply for whole sequence |
| **Long-range dependencies** | Any two positions connect in $O(1)$ layers, not $O(n)$ steps |
| **Interpretable** | Inspect $A_{ij}$ to see "what attended to what" |
| **Permutation-equivariant** (base case) | No position info baked in; add positional encodings to fix |

---

## Multi-Head Attention: The Extension

One attention pattern isn't enough. We run $h$ attention operations in parallel with *different* learned projections, concatenate, and project again:

$$\text{MultiHead}(Q,K,V) = \text{Concat}(\text{head}_1, ..., \text{head}_h)W_O$$

where $\text{head}_i = \text{Attention}(QW_Q^i, KW_K^i, VW_V^i)$

**Intuition:** Different heads learn different relationship types. One tracks syntax (subject→verb), another tracks coreference (pronoun→antecedent), another tracks semantic similarity.

---

## Causal/Masked Attention (for Decoders)

When generating text left-to-right, token *i* must not "see" tokens $> i$. Apply a mask:

$$\text{Mask}_{ij} = \begin{cases} 0 & i \geq j \\ -\infty & i < j \end{cases}$$

Add before softmax: softmax then zeros out future positions. The matrix becomes lower-triangular.

---

## How You'd Explain It Back

> "Self-attention turns each token into three vectors: Query, Key, Value. For every token, we ask: 'how well does my Query match each token's Key?' That gives attention weights via scaled dot-product and softmax. We use those weights to average all the Value vectors. The result is a new representation for each token that incorporates relevant context from the whole sequence, with relevance determined dynamically."

---

## Key Implementation Details

- **No recurrence, no convolutions**: Pure matrix ops, highly parallel
- **Quadratic in sequence length**: $O(n^2)$ attention matrix; the fundamental scaling bottleneck
- **Residual connections + LayerNorm** around attention block: essential for training depth
- **Positional encodings added to $X$**: since attention itself is position-agnostic

The elegance is that a single mechanism—differentiable, parallelizable, learned relevance—replaces the hand-designed inductive biases of recurrence and convolution.