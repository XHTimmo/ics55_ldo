"""Route the pass bank first and reserve wide M4 stripes for VIN and VOUT."""
from collections import defaultdict
from pathlib import Path
import json
import klayout.db as k
from ics55_pycell_lib import tech
from physical import Macro
from reference import design


class PowerMacro(Macro):
    def finish(self):
        # Derived from AnalogLib Macro.save with separate rail widths, via arrays
        # and wider metal access over the current-carrying terminals.
        if self.placed.keys()!=self.parts.keys(): raise ValueError('Unplaced devices')
        self.cell.flatten(True)
        pins={}
        y=51000
        for net in list(self.c.ports)+sorted(set(self.buses)-set(self.c.ports)):
            rail=net in ('vdd','out')
            half=1800 if rail else 100
            y+=half
            pts=self.buses[net]
            for x,yy,metal in pts:
                if metal!=3: raise ValueError(net)
                self.box('MET3',x-90,min(yy,y)-90,x+90,max(yy,y)+90)
                self.via(x,y,3)
                if rail:
                    for shift in (300,600,900,1200):
                        self.via(x,y+(shift if yy>y else -shift),3)
            lo=400 if net in self.c.ports else min(z[0] for z in pts)-150
            hi=max(z[0] for z in pts)+150
            self.box('MET4',lo,y-half,hi,y+half)
            if net in self.c.ports:
                pins[net]=[500,y-half+10,3500 if rail else 1000,y+half-10]
                self.box('MET4pin',*pins[net])
                # LVS labels use drawing metal; KPEX reads the port on 84/6.
                for layer in ('MET4','MET4pin'):
                    self.cell.shapes(self.ly.layer(*tech.LAYERS[layer])).insert(k.Text(net,k.Trans(750,y)))
            y+=half+600
        if y>=90000: raise ValueError('Route overflow')
        dest=Path('build/physical');dest.mkdir(exist_ok=True,parents=True)
        opts=k.SaveLayoutOptions();opts.gds2_write_timestamps=False
        self.ly.write(str(dest/'core.gds'),opts)
        (dest/'core.spice').write_text(self.c.cell().spice())
        (dest/'placement.json').write_text(json.dumps(dict(pins=pins,placed=self.placed,
                    width=self.width,height=self.height,units='nm'),indent=2)+'\n')
        lines=['* ICS55 LDO',f'.subckt {self.c.name} '+ ' '.join(self.c.ports)]
        for d in self.c.parts:
            name='M'+d.name[1:] if len(d.pins)==4 else d.name
            params=[p for p in d.params if not p.startswith(('mr=','nf=','flag_cc='))]
            lines.append(' '.join([name,*d.pins,d.model,*params]))
        (dest/'core.cdl').write_text('\n'.join(lines+[f'.ends {self.c.name}', '.end','']))
        print(len(self.placed),'devices',len(self.buses),'nets on tracks',self.cell.bbox())


def build():
    c=design()
    m=PowerMacro(c,414000,225000)
    x=4000
    active=[d for d in c.parts if len(d.pins)==4]
    for prefix in ('Xpower','Xsense','Xdp','Xpm','Xpg_dp','Xpg_nm','X'):
        devices=[d for d in active if d.name.startswith(prefix) and d.name not in m.placed]
        if prefix in ('Xdp','Xpm','Xpg_dp','Xpg_nm'):
            devices=[devices[i] for i in (0,1,3,2)]
        for d in devices: x=m.mos(d,x)
    groups=defaultdict(list)
    for d in c.parts:
        if d.model=='re_ppo_sab_3t': groups[d.name.rsplit('_',1)[0]].append(d)
    x=110000
    for group in groups.values(): x=m.string(group,x,95000)
    m.guard(92500)
    m.finish()


if __name__=='__main__': build()
