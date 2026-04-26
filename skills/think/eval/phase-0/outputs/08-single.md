I'll apply the Feynman thinking pattern: explain simply, identify gaps, refine.

---

## Step 1: Explain in Simple Terms

Let me start with a plain analogy. Imagine you have a notebook (the vector `v`) with three pages numbered 1, 2, 3. You tell a friend "hey, go look at page 1" — that's `let r = &v[0]`. Your friend now has a *reference* to that page.

Then you try to *add a page* to the notebook with `v.push(4)`. Here's the problem: notebooks can run out of space. If the notebook is full, Rust might need to move the *entire notebook* to a bigger desk to make room. When the notebook moves, page 1 is now in a different physical location.

Your friend is still standing at the old desk, reading... what? Maybe garbage, maybe someone else's paper. That's **undefined behavior** — and Rust promises to prevent this.

So the borrow checker says: "Nope. You can't modify the notebook while someone is reading from it."

---

## Step 2: Identify Gaps

Let me poke at what I might be missing or oversimplifying:

| Gap | Question |
|-----|----------|
| Is reallocation the *only* issue? | What if the vector *doesn't* reallocate? Could this be safe in practice? |
| What's the formal rule? | I'm using a story, but what's the actual Rust invariant? |
| Why `&v[0]` specifically? | Does this apply to all references, or just indexing? |

**Addressing the reallocation gap:** Even if the vector *happens* to have spare capacity, Rust cannot prove at compile time that `push` won't reallocate. The borrow checker is conservative — it rejects programs it cannot *guarantee* are safe. No runtime checks, no "probably fine."

**Addressing the formal rule gap:** I need to be more precise. The story captures the intuition but not the actual mechanism.

---

## Step 3: Refine

Here's the sharper explanation:

**The invariant: At any moment, for any given data, you may have EITHER any number of immutable references (`&T`) OR exactly one mutable reference (`&mut T`), but never both simultaneously.**

This is Rust's **aliasing XOR mutability** rule (often written as "aliasing XOR mutation").

Let me trace through the code with this rule:

```
let mut v = vec![1,2,3];  // We have mutable access to v
let r = &v[0];            // We create an immutable borrow of data inside v
                          // Rule in effect: v is "frozen" for reads via r
v.push(4);                // ERROR: push requires &mut self — mutable access to v
                          // But r still exists! We have aliasing (r) AND mutation (push)
println!("{}", r);        // This use of r extends its lifetime
```

The borrow checker sees: `r` is used later (at `println!`), so its lifetime must extend there. `v.push(4)` needs `&mut v`. These overlap. **Violation.**

**The deeper invariant the compiler protects:** Memory cannot be accessed through one path while being modified through another. This prevents:
- Use-after-free (if reallocation occurs)
- Iterator invalidation (a famous C++ bug class)
- Data races in concurrent contexts (this rule extends to threads)

---

## Final Answer

Rust's borrow checker rejects this code to enforce **aliasing XOR mutability**: you cannot simultaneously hold an immutable reference to data (`r = &v[0]`) while mutating that same data through another path (`v.push(4)`). 

The specific invariant is that **mutable access must be exclusive**. `Vec::push` requires `&mut self` because it may reallocate the underlying buffer, potentially moving all elements to new memory. The reference `r` points into that buffer; if the buffer moves, `r` becomes dangling. Rather than check at runtime (costly, failure modes unclear), Rust proves at compile time that no such overlap can occur. This eliminates iterator invalidation, use-after-free, and data races by construction.