## Core Distinction: Failure Models

The fundamental split is **crash faults** vs. **Byzantine faults**.

| Algorithm | Fault Model | Tolerance Formula | Typical Deployment |
|-----------|-------------|-------------------|-------------------|
| **Paxos** | Crash-stop / crash-recovery | 2*f*+1 nodes for *f* faults | Single-org systems (Chubby, ZooKeeper) |
| **Raft** | Crash-stop / crash-recovery | 2*f*+1 nodes for *f* faults | Same as Paxos; designed for understandability |
| **PBFT** | Byzantine (arbitrary/malicious) | 3*f*+1 nodes for *f* faults | Multi-party trust boundaries (blockchain, cross-org) |

---

## Paxos

**What it is:** The theoretical foundation. Multi-Paxos is the practical variant for log replication.

**Best at:** Proven correctness, minimal message delays in steady state (2 RTT), extreme flexibility in implementation details. Works when you need to say "we solved consensus" with mathematical confidence.

**Fails at:** Operator comprehension. The classic gap: papers are clear, production code is not. No standard "complete" specification leaves you assembling puzzle pieces (leader election, log compaction, membership changes). Most teams that *think* they implemented Paxos have subtle liveness bugs.

**KV store fit:** Only if you have existing expertise or need to customize deeply. Most teams should use an implementation (etcd/ZooKeeper) rather than build it.

---

## Raft

**What it is:** Paxos restructured for understandability. Separates leader election, log replication, and safety into clean modules.

**Best at:** **Teaching, implementation, and maintenance.** The paper is a blueprint; you can build a correct system from it. Strong leader gives simple linearizable reads and straightforward snapshotting. Dynamic membership changes are specified.

**Fails at:** 
- **Leader bottleneck:** All writes flow through leader; read scaling requires leases or follower reads (with staleness risks).
- **Latency under WAN:** 2 RTT to commit (1 to leader, 1 leader→followers). Multi-region deployments suffer.
- **Not Byzantine:** A compromised leader can violate safety or liveness undetectably by standard nodes.

**KV store fit:** Default choice for CP (linearizable) systems. etcd, Consul, TiKV, CockroachDB metadata all use Raft derivatives.

---

## PBFT (Practical Byzantine Fault Tolerance)

**What it is:** BFT consensus with optimistic linear commit path. Replicas execute requests in the same order despite malicious nodes.

**Best at:** **Correct operation when nodes are mutually distrustful.** Survives arbitrary behavior: lying, collusion, selective omission. Critical for blockchain, federated identity, or any "what if Google *and* Amazon both cheat?" scenario.

**Fails at:**
- **Cost:** 3*f*+1 minimum (vs. 2*f*+1) means 33% overhead in replicas.
- **Complexity:** View changes (leader replacement) are notoriously subtle. The "practical" in PBFT is relative—implementations are large, audited infrequently.
- **Performance:** 3-phase commit (pre-prepare, prepare, commit) plus cryptographic verification. Throughput drops sharply under even moderate load vs. Raft.
- **Sybil resistance:** PBFT assumes fixed, known replica set. Doesn't solve "who are the nodes?" for open networks (that's Tendermint/HotStuff territory).

**KV store fit:** Only if your threat model requires BFT. For a single-operator 5-node cluster, you're paying for protection you don't need against an attacker profile you don't have.

---

## Your Specific Case: 5-Node KV Store with Eventual-Consistency Tolerance

**Critical parsing:** "Eventual-consistency tolerance" means you *accept* stale reads, not that you *require* them. This is a huge hint.

### The Actual Decision

| If you actually need... | Pick |
|------------------------|------|
| Linearizable writes, stale reads OK | **Raft** (leader for writes, follower reads with `read_index` or bounded staleness) |
| True eventual consistency (AP), no consensus needed | **Skip all three** — use gossip (Cassandra, Riak, Dynamo-style) |
| Byzantine tolerance with 5 nodes | **PBFT** — but 5 nodes tolerates only *f*=1 fault (need 4 for quorum). Fragile. |

### My recommendation: **Raft with follower reads**

For 5 nodes with eventual-consistency tolerance:

1. **Use Raft for the write path** — you still need agreement on "what happened." Eventual consistency doesn't mean "accept conflicting writes silently."
2. **Serve reads from followers** with a `max_staleness` bound or `read_index` optimization (skip log wait, serve from applied state).
3. **Get 80% of AP throughput with CP safety on writes.**

This is what modern systems do: CockroachDB (Raft + follower reads), TiKV (Raft with `Follower Read`), etcd (with `Serializable` reads).

### What I'd explicitly reject

- **Raw PBFT:** 5 nodes → 1 Byzantine fault tolerance, massive complexity, cryptographic overhead. Only if you're building a blockchain.
- **Building Paxos from scratch:** Unless this is research or you have Leslie Lamport on staff.
- **Raft with all reads through leader:** You're ignoring your "eventual-consistency tolerance" and creating an unnecessary bottleneck.

---

## Summary Table

| | Paxos | Raft | PBFT |
|--|-------|------|------|
| **Build from paper?** | Painful | Feasible | Don't |
| **5-node fault tolerance** | 2 crashes | 2 crashes | 1 Byzantine |
| **Best 5-node KV fit** | Legacy only | **Default choice** | Wrong threat model |
| **Exploit your eventual-consistency tolerance?** | No built-in support | Follower reads | No built-in support |