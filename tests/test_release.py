import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from contract import verify_reports
from reference import design


class Release(unittest.TestCase):
    def test_circuit(self):
        c=design()
        self.assertEqual(len(c.parts),91)
        self.assertEqual(c.ports,tuple('vdd g vin en low out pg'.split()))
        power=[d for d in c.parts if d.name.startswith('Xpower')]
        self.assertEqual(len(power),20)
        for d in power: self.assertEqual(d.pins,('out','gate','vdd','vdd'))
        with tempfile.TemporaryDirectory() as tmp:
            c.write(tmp)
            for f in Path(tmp).rglob('*'):
                if f.is_file(): self.assertEqual(f.read_bytes(),(Path('views')/f.relative_to(tmp)).read_bytes())

    def test_reports(self):
        verify_reports(Path('reports'))
        meta=json.loads(Path('reports/physical.json').read_text())
        self.assertEqual((meta['erc'],meta['release'],meta['lvs']),(4,'BLOCKED','match'))
        self.assertEqual(hashlib.sha256(design().cell().spice().encode()).hexdigest(),meta['schematic_sha256'])

    def test_chain(self):
        with Path('reports/chain.csv').open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),18)
        self.assertEqual(len({(r['corner'],r['rc']) for r in rows}),18)
        for r in rows:
            self.assertEqual(r['failures'],'')
            self.assertEqual(r['pg_edges'],'2')
            self.assertTrue(1.164<=float(r['vmin'])<=float(r['vmax'])<=1.236)

    def test_solver(self):
        with Path('reports/numeric.csv').open() as f: rows=list(csv.DictReader(f))
        for a,b in zip(rows[::2],rows[1::2]):
            self.assertEqual([a['method'],b['method']],['gear','trap'])
            for k in ('corner','vdd','temp_C','low','cap_uF','esr_ohm'): self.assertEqual(a[k],b[k])
            self.assertLess(abs(float(a['start_us'])-float(b['start_us'])),1)
            for k in ('min_V','max_V'): self.assertLess(abs(float(a[k])-float(b[k])),.001)
