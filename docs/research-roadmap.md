# Research evidence and roadmap

## Current evidence

| Observation from RCF 0.4 | Local experiment | Implication |
|---|---|---|
| Scoped opaque IDs and uninspected external refs | Distinct namespaces with same local ID; cross-identity revision refusal | Independent identity/reference semantics justified |
| Stable entity identity and immutable state records | Equal content for two entities; rename changes hash but not identity | Separate identity from representation and content |
| Local revision-based transitions | Concurrent writes against one expected head | Explicit optimistic preconditions useful; no distributed result yet |
| Ontology permits identity-resolution assertions | Conflicting identity claims retained | Epistemic assertions must not be silently merged |
| Environment authority and evidence remain external | Address rebinding and pinned historical reference | Resolution is not authority; attestation needs a separate security design |

The included scenarios contrast deliberately minimal path-only, content-only, forced merge and last-write-wins baselines. These are executable counterexamples, not statistical benchmarks or evidence of broad cognitive improvement. They justify the distinctions, not the universal superiority of this implementation.

## Identity milestones (proposed)

- 0.1: scoped identifiers, local resolution, stable and pinned references, immutable revisions, address history and attributed identity assertions. Bootstrap tests and fixtures.
- 0.2: independent serialization vectors, strict parser and portable registry export/import, graph lineage and explicit lifecycle/persistence policies; reject malformed and tampered histories.
- 0.3: external resolver protocol and RCF integration; missing/inaccessible/unknown states, namespace ownership and alias collision tests.
- 0.4: evidence-bearing reconciliation, authority model and optional independently verified attestations; revocation and trust policy tests. Select vetted cryptographic implementations; do not invent signature algorithms.
- 0.5: durable adapter and restart/replay, migration and bounded resources; real application pilot (agent model artifacts or simulated worlds).
- 0.6+: distributed resolution only if multiple authorities or replicas actually need it; characterize consistency, failures and privacy.

## Additional abstractions: extraction gates

| Candidate | Concrete evidence now | Decision and next experiment |
|---|---|---|
| Information and representation | RCF distinguishes observation/claim/belief; identity profile distinguishes content and reference; encoding excludes floating values | Strongest next investigation; compare equivalent encodings and lossy observations across two domains before creating a repo |
| Temporal and causal structure | RCF ordering DAGs, time semantics and revision checks; identity histories separate versions from addresses | Investigate event histories, partial order and causation separately; require a shared need in both projects before extraction |
| Authority and attestation | RCF simulated trust; identity sources unauthenticated | Design explicit trust and delegation profile jointly; extract only if both integrations use it |
| Composition and mereology | RCF n-ary relations, overlapping environments, identity persistence criterion | Test split/merge/part replacement with contrasting domain criteria; keep as research chapter until semantics stabilize |
| Agency and autonomy | RCF graded agency and feedback; no identity-specific agency need | Keep within RCF 0.5 for now |
| Relational semantics | RCF typed terms and propositions; identity resolution not yet integrated | Defer standalone project; evaluate predicate interpretation and identity uncertainty together |
| Cognitive architecture | RCF bounded strategies; no empirical comparative baseline established | RCF 0.6 research with benchmark designs, not a new repo yet |

## Proposed next organization decision

Complete the RCF integration experiment and a second consumer (e.g. Thoughtform model/checkpoint identity or Paracosm resident/world state). Record failures and duplicated semantics. Extract a new abstraction only if it has a distinct invariant, at least two independent consumers or a compelling standalone experiment, and measurable acceptance criteria. Favor Information and Representation as the next investigation, not an automatic repository creation. Wispsy remains a possible production implementation home; Thoughtformula owns research specifications and reference experiments.
