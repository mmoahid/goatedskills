This is a classic Rust borrow checker error. Let me break down what's happening and the deep invariant at play.

## The Error

```rust
let mut v = vec![1, 2, 3];
let r = &v[0];      // immutable borrow starts here
v.push(4);          // ERROR: cannot borrow `v` as mutable
println!("{}", r);  // immutable borrow used here
```

The compiler rejects this with something like:
> *cannot borrow `v` as mutable because it is also borrowed as immutable*

## The Core Invariant: **No Aliasing + Mutation**

Rust's borrow checker enforces a fundamental memory safety rule:

> **At any point in a program, for any given data, you may have:**
> - **Any number of immutable references (`&T`)**, OR
> - **Exactly one mutable reference (`&mut T`)**
>
> **Never both simultaneously.**

This is often called **"aliasing XOR mutation"** (where "aliasing" means having multiple ways to access data).

## Why This Specific Code Violates It

| Step | Operation | Borrows Active |
|------|-----------|--------------|
| 1 | `let mut v = vec![1,2,3];` | — |
| 2 | `let r = &v[0];` | `&v` (immutable, via indexing) |
| 3 | `v.push(4);` | wants `&mut v` — **CONFLICT** |
| 4 | `println!("{}", r);` | `r` still needed |

The `push` requires `&mut self` because it may:
- Reallocate the vector's buffer (if capacity is exceeded)
- Move all existing elements to new memory locations

## The Deeper Danger: Use-After-Free / Dangling Pointer

Here's what could go wrong *without* the check:

```
Memory before push:  [1][2][3]  ← r points here
                     ^
                     r = &v[0]

After push (reallocation):  [1][2][3][4]  ← new heap allocation
                            ^
                            old memory FREED — r now DANGLING!
```

If `r` were used after `push`, it would read **freed memory** — classic undefined behavior in C/C++.

Even *without* reallocation, `push` could theoretically invalidate references in other container designs. Rust's rule is **conservative and general**.

## The Invariant Generalized

```
┌─────────────────────────────────────────┐
│  &T  +  &T  +  &T  +  ...   ✓ OK       │
│  &mut T                      ✓ OK       │
│  &T  +  &mut T               ✗ FORBIDDEN │
│  &mut T + &mut T             ✗ FORBIDDEN │
└─────────────────────────────────────────┘
```

This enables the compiler to assume:
- **Immutable references always point to valid, unchanging data** for their entire lifetime
- **Mutable references have exclusive access** — no other thread or code path can observe intermediate states

## Fixing the Code

**Option 1: Separate the scopes**
```rust
let mut v = vec![1, 2, 3];
{
    let r = &v[0];
    println!("{}", r);  // use it before mutating
} // immutable borrow ends
v.push(4);
```

**Option 2: Copy the value** (for `Copy` types like `i32`)
```rust
let mut v = vec![1, 2, 3];
let val = v[0];  // copies the value, no borrow
v.push(4);
println!("{}", val);
```

**Option 3: Clone if needed** (for non-`Copy` types)
```rust
let r = v[0].clone();
```

## Why This Matters Beyond Vectors

This invariant is **not** about vectors specifically. It's a **universal contract** that enables:

| Benefit | Mechanism |
|--------|-----------|
| **Data race prevention** | No `&mut` aliasing across threads |
| **Iterator invalidation safety** | `vec.iter()` holds `&vec`; `vec.push()` blocked |
| **Compiler optimizations** | `&T` guarantees no writes through other paths; can cache in register |
| **No dangling pointers** | `&mut` operations that reallocate can't coexist with live references |

The "cost": you must sometimes restructure code to respect scope boundaries. The gain: **memory safety without garbage collection**, provable at compile time.