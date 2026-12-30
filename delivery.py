"""LDO local-only delivery. Adapted from AnalogLib and OTA for PG and load checks."""
from contract import counts, verify_reports
import csv
import hashlib
import json
from pathlib import Path
import tarfile
import xml.etree.ElementTree as ET
from reference import design

c=design()
base=Path('build')
phy=base/'physical'
reports=base/'reports'


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


if (phy/'core.spice').read_text()!=c.cell().spice(): raise ValueError('Stale layout')
meta=json.loads((phy/'placement.json').read_text())
result={'schematic_sha256':digest(phy/'core.spice'),'gds_sha256':digest(phy/'core.gds'),
        'width_um':meta['width']/1000,'height_um':meta['height']/1000}
for name,rules in [('drc',629),('ant',28)]:
    if ET.parse(phy/(name+'.lyrdb')).findall('.//item') or f'{rules} rules executed, 0 failed' not in (phy/(name+'.log')).read_text():
        raise ValueError(name)
    result[name+'_rules']=rules
if 'Congratulations! Netlists match' not in (phy/'lvs.log').read_text(): raise ValueError('LVS')
result['lvs']='match'
erc=ET.parse(phy/'lvs.erc.lyrdb').findall('.//item')
result['erc']=len(erc)
if len(erc)!=4 or any('GROUND && !POWER NOFLOAT' not in r.findtext('category') for r in erc):
    raise ValueError('Review changed ERC results')
result['release']='BLOCKED'
for rc in ('typ','cbest','cworst','rcbest','rcworst'):
    wires=[line.split() for line in (phy/(rc+'.spice')).read_text().splitlines() if line.startswith('Rext_')]
    for rail in ('out','vdd'):
        if not any(rail in row[1:3] and any(x.endswith('.met4') for x in row[1:3]) for row in wires):
            raise ValueError(f'{rc} incorrect power port attachment {rail}')
(reports/'physical.json').write_text(json.dumps(result,indent=2)+'\n')
paths=[reports/'physical.json']
for name in ('connectivity','reduced'):
    (reports/(name+'.csv')).write_text((phy/(name+'.csv')).read_text())
    paths.append(reports/(name+'.csv'))
verify_reports(reports)
paths.extend(reports/(name+'.csv') for name in counts)
paths += [phy/n for n in ('core.gds','core.spice','core.cdl','ports.json','placement.json',c.name+'.lib',c.name+'.lef',
                           'lvs.lvsdb','lvs.erc.lyrdb','drc.lyrdb','ant.lyrdb')]
paths += [phy/(k+ext) for k in ('typ','cbest','cworst','rcbest','rcworst') for ext in ('.spice','.reduced.spice')]
manifest=base/'SHA256SUMS'
manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(base)}\n' for p in paths))
archive=base/(c.name+'-'+Path('VERSION').read_text().strip()+'-internal.tar.gz')
with tarfile.open(archive,'w:gz') as tar:
    for p in [*paths,manifest]: tar.add(p,arcname=str(p.relative_to(base)))
with tarfile.open(archive) as tar:
    for p in paths:
        if tar.extractfile(str(p.relative_to(base))).read()!=p.read_bytes(): raise ValueError(p)
print(archive,digest(archive))
