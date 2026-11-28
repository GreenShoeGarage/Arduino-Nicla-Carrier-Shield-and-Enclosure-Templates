"""Check all content hashes, nested PCB projects and fabrication packages in a family release."""
import argparse
import hashlib
import io
from pathlib import PurePosixPath
from zipfile import ZipFile

def verify(path):
    with ZipFile(path) as release:
        assert release.testzip() is None, 'Outer ZIP CRC error'
        members = release.namelist()
        assert len(members) == len(set(members)), 'Duplicate member'
        roots = {PurePosixPath(name).parts[0] for name in members}
        assert len(roots) == 1, 'Expected one repository directory'
        prefix = roots.pop() + '/'
        expected = {name.removeprefix(prefix) for name in members}
        rows = release.read(prefix+'SHA256SUMS').decode().splitlines()
        entries = dict(line.split('  ',1)[::-1] for line in rows)
        assert set(entries) == expected-{'SHA256SUMS'}, 'Incomplete release manifest'
        for name, digest in entries.items():
            assert '..' not in PurePosixPath(name).parts and not name.startswith('/')
            assert hashlib.sha256(release.read(prefix+name)).hexdigest() == digest, name
        projects = {
            '': ('Carrier-Sense-ME', 'Carrier-Vision', 'Carrier-Voice', 'Carrier-Sense-Env', 'Shield-Blank', 'Shield-Prototype'),
            'vision-rev-d/': ('Vision-Carrier-D','Vision-Cartridge-D'),
            'vision-side-headers/': ('Vision-Side-Headers',),
            'side-header-carriers/sense-me/': ('Sense-ME-Side-Headers',),
            'side-header-carriers/voice/': ('Voice-Side-Headers',),
            'side-header-carriers/sense-env/': ('Sense-Env-Side-Headers',)
        }
        if any(name.startswith('compact-shields/') for name in expected):
            projects['compact-shields/'] = ('S1-Shield-Prototype', 'S1-Shield-Blank')
        checked = 0
        for directory, boards in projects.items():
            for board in boards:
                for kind in ('KiCad-Flux', 'OSH-Park'):
                    name = f'{directory}downloads/{board}/{board}-{kind}.zip'
                    with ZipFile(io.BytesIO(release.read(prefix+name))) as inner:
                        assert inner.testzip() is None, name
                        if kind == 'KiCad-Flux':
                            assert all(f'{board}.{ext}' in inner.namelist() for ext in ('kicad_sch','kicad_pcb','kicad_pro'))
                            for item in inner.namelist():
                                assert release.read(f'{prefix}{directory}hardware/{board}/{item}') == inner.read(item), item
                        else:
                            suffixes = {PurePosixPath(item).suffix.lower() for item in inner.namelist()}
                            assert {'.gtl','.gbl','.drl'}.issubset(suffixes), name
                            inner_layers = {s for s in suffixes if s in ('.g1','.g2')}
                            assert inner_layers == ({'.g1','.g2'} if board == 'Vision-Carrier-D' else set()), name
                    checked += 1
        print(f'{len(entries)} content hashes and {checked} nested ZIPs verified.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release')
    verify(parser.parse_args().release)
