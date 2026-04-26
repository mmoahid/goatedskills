I'll apply the **comparative-analysis-orchestrator** pattern, running three parallel research lanes for Raft, PBFT, and Paxos, then synthesize.

---

## LANE 1: Raft — Leader-Based Consensus

| Dimension | Analysis |
|-----------|----------|
| **Core Mechanism** | Strong leader election + log replication; separates consensus into leader election, log replication, safety |
| **Best At** | Understandability, implementation correctness, crash-fault tolerance in benign environments; excellent tooling (etcd, Consul, TiKV) |
| **Fails At** | Byzantine faults (malicious nodes), leader bottleneck for write throughput, availability hiccups during leader election (~milliseconds-seconds) |
| **Complexity** | Low (designed for comprehension) |
| **Fault Tolerance** | Up to *f* failures in *2f+1* nodes (crash-stop/crash-recovery only) |

---

## LANE 2: PBFT — Byzantine Fault Tolerance

| Dimension | Analysis |
|-----------|----------|
| **Core Mechanism** | Multi-round voting (pre-prepare, prepare, commit) with cryptographic verification; no leader bottleneck on reads, but primary sequences requests |
| **Best At** | Malicious actors, arbitrary faults, permissioned blockchains/enterprise where nodes may be compromised; deterministic finality |
| **Fails At** | Scalability (>20 nodes degrades sharply due to *O(n²)* message complexity), complexity (hard to implement correctly), synchronous assumptions for liveness |
| **Complexity** | Very high |
| **Fault Tolerance** | Up to *f* Byzantine failures in *3f+1* nodes |

---

## LANE 3: Paxos — Classic Consensus Foundation

| Dimension | Analysis |
|-----------|----------|
| **Core Mechanism** | Two-phase accept/learn with majority quorums; Multi-Paxos optimizes with steady leader |
| **Best At** | Theoretical elegance, minimal message rounds, proven correctness; flexible quorum construction |
| **Fails At** | Operational complexity (notoriously subtle to implement correctly—see Chubby, ZooKeeper engineering notes), liveness without leader optimization, poor understandability |
| **Complexity** | High (implementation) / Low (theory) |
| **Fault Tolerance** | Same as Raft: *f* in *2f+1* crash faults |

---

## CROSS-LANE SYNTHESIS: KV Store Dimensions

| Requirement | Raft | PBFT | Paxos |
|-------------|------|------|-------|
| **Eventual consistency tolerance** | ✓ Excellent fit (can relax sync, batch) | ✗ Overkill; wastes *O(n²)* messages | ✓ Works, but no advantage |
| **5-node scale** | ✓ Optimal zone | △ Viable but inefficient | ✓ Viable |
| **Implementation velocity** | ✓ Fastest | ✗ Slowest, riskiest | △ Moderate (use library) |
| **Production maturity for KV** | ✓ TiKV, etcd, CockroachDB | △ Hyperledger, limited KV | ✓ ZooKeeper, Chubby |
| **Throughput at 5 nodes** | High | Medium (replica overhead) | High |
| **Byzantine threat model** | ✗ None | ✓ Required | ✗ None |

---

## FINAL ANSWER

**Pick Raft.**

For a **5-node KV store with eventual-consistency tolerance**, Raft dominates on three decisive axes:

1. **Matched fault model**: You don't need Byzantine tolerance (no malicious nodes implied), so PBFT's *3f+1* requirement and *O(n²)* messaging are pure overhead. Crash-fault tolerance suffices.

2. **Operational leverage**: Raft's design prioritizes understandability and debuggability. At 5 nodes, leader election is fast, log compaction is solved, and the ecosystem (etcd's raft lib, TiKV) gives you battle-tested replication without reimplementing subtle corner cases. Paxos offers equivalent correctness but punishes you in engineering time and latent bugs.

3. **Eventual consistency as optimization**: Raft's strong consistency is tunable— you can pipeline, batch, and acknowledge writes at the leader before full replication to exploit your tolerance for staleness. PBFT's determinism prevents such relaxation; Paxos permits it but with more friction.

**What you'd actually build**: Use Raft for the consensus core (membership, configuration changes), but serve reads from followers with version vectors or lease timestamps to exploit your eventual-consistency budget. This hybrid—Raft for coordination, relaxed reads for throughput—is the architecture of modern systems like TiKV and CockroachDB.

Skip PBFT unless you're in a adversarial/multi-party setting. Skip raw Paxos unless you need custom quorum geometries or are building a consensus library, not a KV store.