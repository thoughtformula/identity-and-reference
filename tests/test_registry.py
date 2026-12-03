import unittest
from dataclasses import FrozenInstanceError
from concurrent.futures import ThreadPoolExecutor
from identity_reference import (Identity, Entity, Reference, Registry, Revision,
                                IdentityAssertion, Conflict, canonical, digest)


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.r = Registry()
        self.a = Identity('garden', 'plant')
        self.b = Identity('other', 'plant')
        self.initial = self.r.register(Entity(self.a, 'plant', 'living organism continuity'), {'name': 'fern'})
        self.other = self.r.register(Entity(self.b, 'plant', 'living organism continuity'), {'name': 'fern'})

    def test_equal_content_distinct_identity(self):
        self.assertEqual(self.initial.content_digest, self.other.content_digest)
        self.assertNotEqual(self.initial.digest, self.other.digest)
        self.assertNotEqual(self.a, self.b)

    def test_rename_continuity(self):
        new = self.r.revise(self.a, {'name': 'ivy'}, expected=self.initial.digest)
        self.assertEqual(new.identity, self.a)
        self.assertEqual(self.r.resolve(Reference(self.a)), new)
        self.assertEqual(self.r.resolve(Reference(self.a, self.initial.digest)).state(), {'name': 'fern'})
        self.assertEqual(self.r.history(self.a), (self.initial, new))

    def test_cross_identity_revision_refused(self):
        with self.assertRaises(KeyError): self.r.resolve(Reference(self.a, self.other.digest))

    def test_stale_revision(self):
        new = self.r.revise(self.a, {}, expected=self.initial.digest)
        with self.assertRaises(Conflict): self.r.revise(self.a, {'wrong': True}, expected=self.initial.digest)
        self.assertEqual(self.r.resolve(Reference(self.a)), new)

    def test_duplicate_registration(self):
        with self.assertRaises(Conflict): self.r.register(Entity(self.a, 'plant', 'continuity'), {})

    def test_detached_state_and_frozen_record(self):
        state = self.initial.state(); state['name'] = 'changed'
        self.assertEqual(self.initial.state()['name'], 'fern')
        with self.assertRaises(FrozenInstanceError): self.initial.parent = 'fake'

    def test_address_history_and_unbind(self):
        self.r.bind('garden', '/plant', Reference(self.a), expected_generation=0)
        self.r.bind('garden', '/plant', Reference(self.b, self.other.digest), expected_generation=1)
        self.assertEqual(self.r.resolve_address('garden', '/plant'), self.other)
        with self.assertRaises(Conflict): self.r.bind('garden', '/plant', None, expected_generation=1)
        self.r.bind('garden', '/plant', None, expected_generation=2)
        self.assertEqual(len(self.r.address_history('garden', '/plant')), 3)
        with self.assertRaises(KeyError): self.r.resolve_address('garden', '/plant')

    def test_pinned_and_floating_addresses(self):
        self.r.bind('garden', '/current', Reference(self.a), expected_generation=0)
        self.r.bind('garden', '/old', Reference(self.a, self.initial.digest), expected_generation=0)
        new = self.r.revise(self.a, {}, expected=self.initial.digest)
        self.assertEqual(self.r.resolve_address('garden', '/current'), new)
        self.assertEqual(self.r.resolve_address('garden', '/old'), self.initial)

    def test_failed_binding_no_history(self):
        with self.assertRaises(KeyError): self.r.bind('garden', '/bad', Reference(self.a, self.other.digest), expected_generation=0)
        self.assertEqual(self.r.address_history('garden', '/bad'), ())

    def test_conflicting_identity_assertions_preserved(self):
        for i, rel in enumerate(('same_referent', 'distinct_referent')):
            self.r.assert_identity(IdentityAssertion(Identity('claims', str(i)), self.a, self.a, self.b, rel, ('evidence:' + str(i),)))
        self.assertEqual(len(self.r.assertions()), 2)
        self.assertNotEqual(self.r.resolve(Reference(self.a)).identity, self.r.resolve(Reference(self.b)).identity)

    def test_assertion_evidence_required(self):
        with self.assertRaises(ValueError): self.r.assert_identity(IdentityAssertion(Identity('claims', '1'), self.a, self.a, self.b, 'same_referent', ()))
        self.assertEqual(self.r.assertions(), ())

    def test_rcf_external_declaration_not_authority(self):
        self.assertEqual(self.r.rcf_external_entity(self.a, local_ref='plant'), {'id': 'plant', 'type': 'entity'})
        with self.assertRaises(KeyError): self.r.rcf_external_entity(Identity('x', 'missing'), local_ref='plant')

    def test_concurrent_writers_one_wins(self):
        def write(n):
            try: self.r.revise(self.a, {'n': n}, expected=self.initial.digest); return True
            except Conflict: return False
        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(sum(pool.map(write, range(8))), 1)
        self.assertEqual(len(self.r.history(self.a)), 2)

    def test_invalid_state_no_mutation(self):
        with self.assertRaises(ValueError): self.r.revise(self.a, {'float': 1.5}, expected=self.initial.digest)
        self.assertEqual(self.r.resolve(Reference(self.a)), self.initial)

    def test_canonical(self):
        self.assertEqual(canonical({'b': 2, 'a': 'é'}), b'{"a":"\xc3\xa9","b":2}')
        self.assertEqual(digest({'b': 2, 'a': 1}), digest({'a': 1, 'b': 2}))
        for value in [float('nan'), 1.0, 2**53, {1: 2}, ('tuple',), '\ud800']:
            with self.assertRaises(ValueError): canonical(value)

    def test_identity_components(self):
        for ns, ident in [('a:b', 'c'), ('a', 'b:c'), ('', 'x'), ('a', 'a b')]:
            with self.assertRaises(ValueError): Identity(ns, ident)


if __name__ == '__main__': unittest.main()
