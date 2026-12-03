# Foundations

Distinguish a referent from a representation of it. Registries can be wrong, incomplete or inconsistent with other registries. An entity's persistence criterion is explicit and domain-dependent, not a universal theory of individuation.

| Term | Meaning |
|---|---|
| Entity | A represented participant, object or system |
| Identity | The criterion or designation by which a referent is distinguished over time; the implementation uses a scoped identifier as its representation |
| Identifier | A namespace-qualified opaque designation |
| Namespace | Scope in which identifiers are allocated and interpreted |
| Reference | An identity plus an optional exact revision selector |
| Address | A scope-relative locator, independently bound to a reference |
| State | A representation of properties at a revision |
| Revision | Immutable state record with an identity and predecessor |
| Content digest | Hash of the canonical state alone |
| Revision digest | Hash of identity, predecessor and state under a named encoding profile |
| Identity assertion | Attributed, evidence-referencing claim of sameness, distinction or derivation |
| Resolution | Determining what a reference or address denotes within the registry |
| Authority | An independently established entitlement to decide or act, not conferred by a reference |

## Open problems

- What distinguishes continuation, duplication, replacement and composition under differing domain criteria?
- Can incompatible identity claims be reconciled without erasing their original provenance?
- How should a reader distinguish absent, inaccessible, unresolved and explicitly unknown references across authorities?
- What are the minimum semantics for historical references and address rebinding across distributed boundaries?

Do not infer that formal identity records settle questions of consciousness, personhood or moral status. Mere membership does not entail ownership or authority. Physical continuity cannot be proved by a cryptographic record alone.
