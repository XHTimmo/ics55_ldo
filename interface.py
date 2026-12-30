"""Build abstract macro views from merged MET4 pin shapes and the circuit port list."""
import json
import klayout.db as k
from pathlib import Path
from reference import design

# Derived from AnalogLib ref_interface.py for separate VCORE and PG pins.
ROOT = Path.cwd()
circuit = design()
TOP, PORTS = circuit.name, ' '.join(circuit.ports)

out=ROOT/'build/physical'
meta=json.loads((out/'placement.json').read_text())
ly=k.Layout()
ly.read(str(out/'core.gds'))
cell=ly.top_cell()
boundary=k.Box(0,0,meta['width'],meta['height'])
if ly.dbu!=.001 or cell.name!=TOP or not all(boundary.contains(p) for p in (cell.bbox().p1,cell.bbox().p2)):
    raise ValueError('Macro boundary')
metal=k.Region(cell.shapes(ly.layer(84,1))).merged()
markers=k.Region(cell.shapes(ly.layer(84,6)))
access=k.Region()
pins={}
for s in cell.shapes(ly.layer(84,1)).each():
    if not s.is_text(): continue
    t=s.text
    box,=[p.bbox() for p in markers.each() if p.bbox().contains(k.Point(t.x,t.y))]
    if not (k.Region(box)-metal).is_empty() or t.string in pins: raise ValueError(t)
    pins[t.string]=[box.left,box.bottom,box.right,box.top]
    access.insert(k.Box(0,box.bottom-100,box.right+100,box.top+100))
if pins!=meta['pins'] or markers.count()!=len(PORTS.split()): raise ValueError('Pin mismatch')


def rect(coords): return '      RECT '+' '.join(f'{n/1000:.3f}' for n in coords)+' ;'


lef=['VERSION 5.8 ;','BUSBITCHARS "[]" ;','DIVIDERCHAR "/" ;',f'MACRO {TOP}',
     '  CLASS BLOCK ;','  ORIGIN 0 0 ;',f'  SIZE {boundary.width()/1000:g} BY {boundary.height()/1000:g} ;']
lib=[f'library ({TOP}_interface) {{','  delay_model : table_lookup;', '  time_unit : "1ns";',
     '  voltage_unit : "1V";', '  current_unit : "1mA";', '  pulling_resistance_unit : "1kohm";',
     '  capacitive_load_unit (1,pf);','  leakage_power_unit : "1nW";']
for edge in ('rise','fall'):
    for key,v in [('input_threshold',50),('output_threshold',50),('slew_lower_threshold',20),('slew_upper_threshold',80)]:
        lib.append(f'  {key}_pct_{edge} : {v};')
lib.extend([f'  cell ({TOP}) {{',f'    area : {boundary.area()/1e6:g};', '    is_macro_cell : true;'])
for pin in PORTS.split():
    use={'vdd':'POWER','g':'GROUND'}.get(pin,'SIGNAL')
    direction='INOUT' if use!='SIGNAL' else 'OUTPUT' if pin in ('out','pg') else 'INPUT'
    lef.extend([f'  PIN {pin}',f'    DIRECTION {direction} ;',f'    USE {use} ;','    PORT',
                '      LAYER MET4 ;',rect(pins[pin]),'    END',f'  END {pin}'])
    if use!='SIGNAL':
        lib.append(f'    pg_pin ({pin}) {{ pg_type : primary_{use.lower()}; voltage_name : {pin}; }}')
    else:
        lib.append(f'    pin ({pin}) {{ direction : {direction.lower()}; related_power_pin : "vdd"; related_ground_pin : "g"; }}')
lef.append('  OBS')
for i in range(1,6):
    lef.append(f'    LAYER MET{i} ;')
    region=k.Region(boundary)
    if i==4: region-=access
    for p in region.decompose_trapezoids().each():
        box=p.bbox()
        lef.append(rect([box.left,box.bottom,box.right,box.top]))
lef.extend(['  END',f'END {TOP}','END LIBRARY'])
lib.extend(['  }','}'])
(out/(TOP+'.lef')).write_text('\n'.join(lef)+'\n')
(out/(TOP+'.lib')).write_text('\n'.join(lib)+'\n')
(out/'ports.json').write_text(json.dumps(pins,indent=2)+'\n')
print('Verified MET4 pin rectangles:',len(pins))
