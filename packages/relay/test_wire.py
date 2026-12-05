"""python packages/relay/test_wire.py  -> checks the Python encoder against the shared test vectors."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import perplex_wire as W  # noqa: E402

V = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'schema', 'vectors.json'), encoding='utf-8'))


def main():
    assert W.keccak256(b'').hex() == 'c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470'
    x, y = W.unhex(V['device']['x']), W.unhex(V['device']['y'])
    assert W.hx(W.device_id_of(x, y)) == V['device']['id'], 'device id'
    key = W.key_from_jwk(V['device']['jwk_test_only'])
    assert W.public_xy(key) == (x, y), 'jwk import'
    for p in V['pages']:
        f = p['fields']
        events = [{**e, 'id': e['id'], 't': e['t']} for e in p['events']]
        core, ev = W.build_core(W.unhex(f['device_id']), f['seq'], f['t0'], f['t1'], W.unhex(f['nonce']), W.unhex(f['prev']),
                                events, owner=f['owner'], live=f['live'], model=f['model'].encode())
        assert W.hx(ev) == p['events_hex'], f'events of page {f["seq"]}'
        assert W.hx(core) == p['core'], f'core of page {f["seq"]}'
        assert W.verify(x, y, core, W.unhex(p['sig'])), 'vector signature'
        mine = W.sign(key, core)
        assert W.verify(x, y, core, mine), 'own signature'
    assert W.verify(x, y, W.auth_message(V['auth']['challenge']), W.unhex(V['auth']['sig']))
    print(f'ok: {len(V["pages"])} pages, events, signatures and device id match the JS schema')


if __name__ == '__main__':
    main()
