"""Validate the delivered ZIP, all nested project/CAM ZIPs and the SHA-256 manifest."""
import argparse
import hashlib
import io
import re
from pathlib import PurePosixPath
from zipfile import ZipFile

def verify(path):
    with ZipFile(path) as outer:
        assert outer.testzip() is None, 'Outer ZIP CRC error'
        members=outer.namelist()
        assert len(members)==len(set(members)), 'Duplicate member'
        roots={PurePosixPath(name).parts[0] for name in members}
        assert len(roots)==1, 'Expected one repository directory'
        prefix=roots.pop()+'/'
        expected={name.removeprefix(prefix) for name in members}
        rows=outer.read(prefix+'SHA256SUMS').decode().splitlines()
        entries=dict(line.split('  ',1)[::-1] for line in rows)
        assert set(entries)==expected-{'SHA256SUMS'}, 'Incomplete release manifest'
        for name,digest in entries.items():
            assert '..' not in PurePosixPath(name).parts and not name.startswith('/')
            assert hashlib.sha256(outer.read(prefix+name)).hexdigest()==digest,name
        boards=sorted({PurePosixPath(n).parts[1] for n in expected if n.startswith('downloads/')})
        assert len(boards)==6
        for board in boards:
            for kind in ('KiCad-Flux','OSH-Park'):
                name=f'downloads/{board}/{board}-{kind}.zip'
                with ZipFile(io.BytesIO(outer.read(prefix+name))) as inner:
                    assert inner.testzip() is None,name
                    if kind=='KiCad-Flux':
                        assert all(f'{board}.{ext}' in inner.namelist() for ext in ('kicad_sch','kicad_pcb','kicad_pro'))
                        for item in inner.namelist():
                            assert outer.read(prefix+f'hardware/{board}/{item}')==inner.read(item),item
                    else:
                        assert any(n.endswith('.drl') for n in inner.namelist()),name
        print(f'{len(entries)} content hashes and 12 nested ZIPs verified.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release')
    verify(parser.parse_args().release)
