# RCF 0.4 integration

Source baseline: RCF main README (0.4.0); reference README, validation.py and runtime.py; terminology and ontology specifications. RCF 0.4 is an implementation milestone, not a new exchange format. The supported exchange versions remain 0.2.0 and 0.3.0.

RCF's `Id` is an opaque string within an exchange namespace. RCF `Ref` targets a local record or declared external reference. The reference validator builds an internal registry, validates target types and flags uninspected external references as `unverified`; it does not authenticate them. RCF's runtime implements local optimistic revision checks and simulated trust. Do not replace its domain semantics with this project's registry.

The bootstrap adapter `Registry.rcf_external_entity(identity, local_ref=...)` emits only an `external_refs` entry with `id` and `type: entity`, after confirming the local registry contains that identity. It is an explicit alias declaration, NOT a proof, verified resolution, or persistent cross-namespace mapping. The caller must maintain the alias-to-identity mapping and avoid collisions with RCF record IDs. No RCF source changes have been made. The local adapter is tested against the documented shape only; a live integration/conformance run against RCF itself is still required.

## Next integration experiment

1. Use an unchanged RCF 0.3 garden/dynamics bundle with a selected external entity declaration; confirm RCF 0.4 reports unverified, not authenticated.
2. Construct an explicit alias mapping to a pinned identity/revision. Resolve it through a separately supplied registry adapter; return resolved, missing, inaccessible, stale or unverified outcomes without modifying historical RCF records.
3. Verify type, namespace, revision digest and provenance separately from authority. If resolution succeeds, do not automatically upgrade the authority of RCF claims, permissions or effects.
4. Rebind an address and repeat the same historic reference; test that the pinned identity is unchanged. Run duplicate alias, unknown target, cross-identity revision, stale grant and conflicting assertion cases.
5. Compare with the original RCF validator and a naive string-only resolver. Report which guarantees are newly demonstrated and which remain unknown.

Only after this experiment consider an optional resolver interface in RCF 0.5. Preserve original 0.2/0.3 fixtures and current status semantics.
