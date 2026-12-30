"""Render the load and overload waveforms of the actual characterized circuit."""
from pathlib import Path

base=Path('build')
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 510">',
     '<rect width="1080" height="510" rx="16" fill="#0d2336"/>',
     '<g font-family="sans-serif" font-size="14" fill="#e7eff6">',
     '<text x="55" y="45" font-size="23" font-weight="bold">ICS55 LDO   /   1.2 V   ·   10 mA</text>',
     '<text x="1025" y="43" text-anchor="end">TT   ·   3.3 V   ·   27 °C   ·   470 nF + 4.7 Ω</text>']


def trace(name):
    data=[]
    for row in (base/name/'data').read_text().splitlines():
        t,v,pg,i=map(float,row.split())
        data.append((t*1e6,v,pg,-i*1e3))
    return data


def chart(x,y,w,h,title,data,j,xlim,ylim,ticks,yticks,color):
    def px(t): return x+w*(t-xlim[0])/(xlim[1]-xlim[0])
    def py(v): return y+h*(ylim[1]-v)/(ylim[1]-ylim[0])
    svg.append(f'<text x="{x}" y="{y-16}" font-size="16">{title}</text>')
    for t in ticks:
        svg.append(f'<path d="M{px(t)} {y}v{h}" stroke="#304657"/><text x="{px(t)}" y="{y+h+22}" text-anchor="middle">{t}</text>')
    for v in yticks:
        svg.append(f'<path d="M{x} {py(v)}h{w}" stroke="#304657"/><text x="{x-9}" y="{py(v)+4}" text-anchor="end">{v}</text>')
    points=' '.join(f'{px(r[0]):.2f},{py(r[j]):.2f}' for r in data if xlim[0]<=r[0]<=xlim[1])
    svg.append(f'<polyline points="{points}" stroke="{color}" fill="none" stroke-width="2.3"/>')


normal=trace('tran/1')
# Locate a 3.3 V nominal fault trace generated only for this figure.
from bench import deck,netlist,run
body=deck(3.3)+'''\nRnom out 0 1200
Vctrl ctrl 0 pwl(0 0 25u 0 26u 1 90u 1 91u 0)
Gfault out 0 value={v(ctrl)*v(out)/10}'''
run('figure',netlist(),body,'tran .05u 290u 0 .15u','v(out) v(pg) i(vdd)')
fault=trace('figure')
chart(85,109,405,125,'Startup · output (V)',normal,1,(0,80),(0,1.3),[0,20,40,60,80],[0,.4,.8,1.2],'#4fe4c4')
chart(617,109,405,125,'Load 0 → 10 → 0 mA · output (V)',normal,1,(240,320),(1.188,1.212),[240,260,280,300,320],[1.19,1.20,1.21],'#4fe4c4')
chart(85,320,405,125,'10 Ω overload · output (V)',fault,1,(0,200),(0,1.3),[0,50,100,150,200],[0,.4,.8,1.2],'#4fe4c4')
chart(617,320,405,125,'10 Ω overload · supply current (mA)',fault,3,(0,200),(0,26),[0,50,100,150,200],[0,5,10,15,20,25],'#fbbe58')
svg.append('<text x="540" y="494" text-anchor="middle">Time (µs)</text></g></svg>')
(base/'reports/summary.svg').write_text('\n'.join(svg)+'\n')
