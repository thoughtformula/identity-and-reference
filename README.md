# Identity and Reference

**0.1.0 — initial local reference profile (proposed)**

A Thoughtformula research project investigating individuation, identity, reference, addressing and persistence through transformation. It complements the [Relational Cognitive Framework](https://github.com/thoughtformula/relational-cognitive-framework) (RCF) without replacing its domain semantics.

Identity is not content, a name, an address, an assertion, authority or proof of existence. A registry is a representation maintained within an explicit boundary. Identity criteria are domain-dependent and claims about sameness may disagree.

## First implementation

```python
from identity_reference import Entity, Identity, Reference, Registry

registry = Registry()
plant = Identity('garden', 'plant-1')
initial = registry.register(Entity(plant, 'plant', 'organism continuity'), {'name': 'Fern'})
next_revision = registry.revise(plant, {'name': 'Ivy'}, expected=initial.digest)
assert registry.resolve(Reference(plant, initial.digest)).state()['name'] == 'Fern'
assert registry.resolve(Reference(plant)) == next_revision
```

```sh
python -m unittest discover -s tests -v
python -m examples.scenarios
```

Python 3.11+; no third-party runtime dependencies. The initial registry is in-memory and locally trusted. Content digests detect changes against a known digest, not fraud or real-world truth. No remote resolution, signatures, durable storage, consensus, universal equivalence policy or authoritative identity reconciliation is claimed. Python 3.11/3.14 cross-platform CI is configured but not yet run remotely.

- [Foundations and terminology](docs/foundations.md)
- [Normative 0.1 profile](specification/identity-reference-0.1.md)
- [RCF integration and boundaries](docs/rcf-integration.md)
- [Evidence and roadmap](docs/research-roadmap.md)

Naming is descriptive rather than acronym-driven. A licensing decision is left to the project owner; no license is asserted by this bootstrap.
