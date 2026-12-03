# Identity and Reference — 0.1 local profile

MUST denotes a profile requirement. This specification defines a bounded local registry, not a universal theory of identity. A namespace is assumed to be administered by the local caller; global uniqueness and authentication are out of scope.

## Identifiers and entities

An identity is a pair `(namespace, local_id)`. Each component MUST match `[A-Za-z0-9][A-Za-z0-9._-]{0,127}`; case matters. Its canonical text is `namespace:local_id`. Allocation MUST reject already-registered pairs. Entity metadata includes `kind` (same token syntax) and a nonempty textual `persistence_criterion`. The criterion is a declaration, not an automatically evaluated predicate. Registration establishes a record, not the existence of a physical referent. Names and addresses MUST NOT determine identity.

## Canonical profile

The state MUST be a JSON object with recursively JSON-compatible values. Integers are restricted to ±(2^53−1); floats are excluded. Strings are Unicode scalar sequences, without normalization. Keys MUST be strings and sorted by Unicode scalar value; no duplicate keys are representable in the object interface. Use UTF-8 without BOM, no insignificant whitespace, lowercase JSON literals, decimal integers with no leading zero, escape quote and backslash and control characters using JSON short escapes where defined, otherwise lowercase four-digit `\u` escapes. Other scalars remain literal. Nesting depth is at most 32 (root depth zero; keys count as child strings) and canonical encoding at most 1 MiB. No JSON text parser is exposed by this profile. Interoperability outside Python remains untested. This is not RFC 8785/JCS.

## Revisions and references

A revision commits to the canonical object `{"profile":"identity-reference/0.1.0","identity":"namespace:local_id","parent":null-or-revision-digest,"state":object}`. Hash using SHA-256, formatted `sha256:` followed by lowercase hex. The content digest uses the canonical state object alone. Revision records MUST be immutable after acceptance; first parent is null. A subsequent write MUST supply the current digest, reject stale preconditions atomically and retain predecessor records. Revisions are a linear history per entity in this profile, not a DAG of concurrent branches. Exact references MUST reject revisions belonging to another identity; floating references resolve to current head. Matching content MUST NOT imply matching identity.

## Addresses

A binding maps `(scope, address)` to a reference or an explicit unbinding. Scope uses token syntax; address is a nonblank string of at most 2048 characters, compared exactly without normalization or network access. Each change MUST supply the current generation (zero for a new address). Successful changes append an immutable binding and increment generation by one. A target MUST resolve at binding time. Unbinding does not delete the referent or prior bindings. A pinned address resolves its exact revision, a floating address resolves the current head. Missing or unbound address resolution fails explicitly.

## Identity assertions

An assertion carries a unique assertion ID within the assertion collection, source identity, two distinct registered target identities, relation `same_referent`, `distinct_referent` or directed `derived_from` (left derived from right), and at least one nonempty evidence-reference string. Evidence references are not inspected in 0.1. Source and endpoints MUST resolve locally. Assertions MUST NOT automatically merge or alter entity records. Conflicting assertions may coexist. Their acceptance is not a trust decision or a proof of lineage. No adjudication, retraction, transitivity or assertion graph evaluation is implemented here.

## Trust boundary and limits

One in-process lock serializes registry writes. No durability, remote authentication, malicious-memory resistance, signature verification, identity recovery, authorization or global ordering is implied. Callers must not concurrently mutate their input object while an operation is encoding it. Registry size is unbounded; do not expose it directly to untrusted clients. Registry operations are a local programming interface, not a network protocol. A future wire profile needs strict parsing, quotas, version negotiation and independently verifiable resolution receipts.
