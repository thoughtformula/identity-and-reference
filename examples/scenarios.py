"""Executable comparisons against deliberately minimal naive baselines."""
from identity_reference import Entity, Identity, IdentityAssertion, Reference, Registry, Conflict


def main():
    registry = Registry()
    a, b = Identity('world', 'a'), Identity('world', 'b')
    first = registry.register(Entity(a, 'artifact', 'explicit logical object continuity'), {'name': 'model', 'weights': 'same'})
    second = registry.register(Entity(b, 'artifact', 'explicit logical object continuity'), first.state())
    assert first.content_digest == second.content_digest and first.digest != second.digest
    print('copy: content-only baseline conflates distinct entities; scoped identities distinguish them')
    registry.bind('world', '/models/current', Reference(a), expected_generation=0)
    old = registry.resolve_address('world', '/models/current')
    new = registry.revise(a, {'name': 'renamed', 'weights': 'same'}, expected=old.digest)
    assert old.content_digest != new.content_digest and old.identity == new.identity
    print('rename: content-only baseline changes identity; scoped identity persists')
    registry.bind('world', '/models/current', Reference(b), expected_generation=1)
    assert registry.resolve_address('world', '/models/current').identity == b
    assert registry.resolve(Reference(a, old.digest)) == old
    print('relocation: path-only baseline changes referent; pinned reference remains resolvable')
    for n, kind in enumerate(('same_referent', 'distinct_referent')):
        registry.assert_identity(IdentityAssertion(Identity('reports', str(n)), a, a, b, kind, ('observation:' + str(n),)))
    assert len(registry.assertions()) == 2 and registry.entity(a) != registry.entity(b)
    print('disagreement: boolean merge baseline loses contradiction; assertions remain separate')
    try:
        registry.revise(a, {}, expected=old.digest)
    except Conflict:
        assert registry.resolve(Reference(a)) == new
    else:
        raise AssertionError('stale revision accepted')
    print('concurrency: last-write-wins baseline may overwrite; stale revision rejected')
    print('RCF declaration (unverified, not authenticated):', registry.rcf_external_entity(a, local_ref='model-a'))


if __name__ == '__main__': main()
