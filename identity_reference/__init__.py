"""Bounded, in-memory Identity and Reference 0.1 reference profile."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
import re
from threading import RLock
from typing import Any

__version__ = '0.1.0'
_TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}\Z')


def token(value: str) -> str:
    if not isinstance(value, str) or not _TOKEN.fullmatch(value):
        raise ValueError('invalid identifier component')
    return value


def canonical(value: Any) -> bytes:
    """Restricted JSON profile: no floats, bounded safe integers, Unicode scalar strings."""
    def check(x: Any, depth: int = 0) -> None:
        if depth > 32:
            raise ValueError('maximum nesting exceeded')
        if x is None or type(x) is bool:
            return
        if type(x) is int and abs(x) <= 2**53 - 1:
            return
        if type(x) is str:
            x.encode('utf-8', errors='strict')
            return
        if type(x) is list:
            for item in x:
                check(item, depth + 1)
            return
        if type(x) is dict and all(type(k) is str for k in x):
            for k, v in x.items():
                check(k, depth + 1)
                check(v, depth + 1)
            return
        raise ValueError('outside canonical JSON profile')
    check(value)
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')
    if len(data) > 1024 * 1024:
        raise ValueError('maximum canonical size exceeded')
    return data


def digest(value: Any) -> str:
    return 'sha256:' + hashlib.sha256(canonical(value)).hexdigest()


@dataclass(frozen=True, order=True)
class Identity:
    namespace: str
    local_id: str

    def __post_init__(self) -> None:
        token(self.namespace)
        token(self.local_id)

    def __str__(self) -> str:
        return f'{self.namespace}:{self.local_id}'


@dataclass(frozen=True)
class Entity:
    identity: Identity
    kind: str
    persistence_criterion: str

    def __post_init__(self) -> None:
        token(self.kind)
        if not isinstance(self.persistence_criterion, str) or not self.persistence_criterion.strip():
            raise ValueError('explicit persistence criterion required')


@dataclass(frozen=True)
class Revision:
    identity: Identity
    parent: str | None
    content: bytes
    digest: str
    content_digest: str

    @classmethod
    def create(cls, identity: Identity, parent: str | None, state: dict) -> Revision:
        if type(state) is not dict:
            raise ValueError('state must be an object')
        payload = canonical(state)
        body = {'profile': 'identity-reference/0.1.0', 'identity': str(identity), 'parent': parent, 'state': json.loads(payload)}
        return cls(identity, parent, payload, digest(body), 'sha256:' + hashlib.sha256(payload).hexdigest())

    def state(self) -> dict:
        return json.loads(self.content)


@dataclass(frozen=True)
class Reference:
    identity: Identity
    revision: str | None = None


@dataclass(frozen=True)
class AddressBinding:
    scope: str
    address: str
    target: Reference | None
    generation: int


@dataclass(frozen=True)
class IdentityAssertion:
    assertion_id: Identity
    source: Identity
    left: Identity
    right: Identity
    relation: str
    evidence: tuple[str, ...]


class Conflict(ValueError):
    """A precondition failed; no mutation was applied."""


class Registry:
    """One trusted local writer boundary, no authenticated remote authority."""
    def __init__(self) -> None:
        self._lock = RLock()
        self._entities: dict[Identity, Entity] = {}
        self._heads: dict[Identity, str] = {}
        self._revisions: dict[str, Revision] = {}
        self._bindings: dict[tuple[str, str], list[AddressBinding]] = {}
        self._assertions: dict[Identity, IdentityAssertion] = {}

    def register(self, entity: Entity, state: dict) -> Revision:
        with self._lock:
            if entity.identity in self._entities:
                raise Conflict('identity already registered')
            rev = Revision.create(entity.identity, None, state)
            self._entities[entity.identity] = entity
            self._revisions[rev.digest] = rev
            self._heads[entity.identity] = rev.digest
            return rev

    def revise(self, identity: Identity, state: dict, *, expected: str) -> Revision:
        with self._lock:
            if self._heads.get(identity) != expected or identity not in self._heads:
                raise Conflict('unknown identity or stale revision')
            rev = Revision.create(identity, expected, state)
            self._revisions[rev.digest] = rev
            self._heads[identity] = rev.digest
            return rev

    def entity(self, identity: Identity) -> Entity:
        with self._lock:
            return self._entities[identity]

    def resolve(self, ref: Reference) -> Revision:
        with self._lock:
            revision = self._revisions[ref.revision if ref.revision is not None else self._heads[ref.identity]]
            if revision.identity != ref.identity:
                raise KeyError('revision belongs to another identity')
            return revision

    def history(self, identity: Identity) -> tuple[Revision, ...]:
        with self._lock:
            rev = self.resolve(Reference(identity))
            history = []
            while True:
                history.append(rev)
                if rev.parent is None:
                    return tuple(reversed(history))
                rev = self.resolve(Reference(identity, rev.parent))

    def bind(self, scope: str, address: str, target: Reference | None, *, expected_generation: int) -> AddressBinding:
        token(scope)
        if not isinstance(address, str) or not address.strip() or len(address) > 2048:
            raise ValueError('invalid address')
        if type(expected_generation) is not int or expected_generation < 0:
            raise ValueError('invalid generation')
        with self._lock:
            key = (scope, address)
            history = self._bindings.get(key, [])
            if len(history) != expected_generation:
                raise Conflict('stale address binding')
            if target is not None:
                self.resolve(target)
            binding = AddressBinding(scope, address, target, expected_generation + 1)
            self._bindings.setdefault(key, []).append(binding)
            return binding

    def address_history(self, scope: str, address: str) -> tuple[AddressBinding, ...]:
        with self._lock:
            return tuple(self._bindings.get((scope, address), ()))

    def resolve_address(self, scope: str, address: str) -> Revision:
        with self._lock:
            history = self.address_history(scope, address)
            if not history or history[-1].target is None:
                raise KeyError('address unbound')
            return self.resolve(history[-1].target)

    def assert_identity(self, assertion: IdentityAssertion) -> None:
        with self._lock:
            if assertion.assertion_id in self._assertions:
                raise Conflict('assertion ID already used')
            if assertion.relation not in ('same_referent', 'distinct_referent', 'derived_from'):
                raise ValueError('unsupported assertion relation')
            if not isinstance(assertion.evidence, tuple) or not assertion.evidence or not all(isinstance(e, str) and e.strip() for e in assertion.evidence):
                raise ValueError('explicit evidence references required')
            if assertion.left == assertion.right:
                raise ValueError('self assertions not supported in this profile')
            for identity in (assertion.source, assertion.left, assertion.right):
                self.entity(identity)
            self._assertions[assertion.assertion_id] = assertion

    def assertions(self) -> tuple[IdentityAssertion, ...]:
        with self._lock:
            return tuple(self._assertions.values())

    def rcf_external_entity(self, identity: Identity, *, local_ref: str) -> dict:
        """Explicit declaration only; RCF 0.4 will not inspect the target registry."""
        token(local_ref)
        self.entity(identity)
        return {'id': local_ref, 'type': 'entity'}
