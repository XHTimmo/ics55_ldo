"""Supply sequencing, recovery, dropout and joint tests using unmodified sibling IPs."""
from bench import C,BUILD,ROOT,RC,run,report,deck,netlist
from sim import mom_adapter
from refbench import CODES
from itertools import product
import sys


def joint(args):
    i,(rc,cr,v,t)=args
    def read(ip):
        folder=ROOT.parent/('ics55_'+ip)
        path=folder/'build/physical'/(rc+'.reduced.spice') if rc else folder/'views'/('ics55_'+ip+'.sp')
        return path.read_text().replace('\\$','zz').replace('$','zz').replace('mom_3t','bgr_mom')
    code=CODES['_'.join([cr]*3)]
    pins=' '.join('rail' if code&(1<<j) else '0' for j in range(5))
    net='\n'.join([mom_adapter(),read('bgr'),read('vref'),netlist(rc)])
    circuit=f'''Vs rail 0 pwl(0 0 10u {v})
Xbg rail 0 bg {pins} ics55_bgr
Cbg bg 0 1p
Vbuf buf 0 pwl(0 0 110u 0 112u {v})
Xbuf rail 0 bg buf ref ics55_vref
Cr ref 0 10p
Ve en 0 pwl(0 0 130u 0 132u {v} 500u {v} 502u 0)
Vlow low 0 pwl(0 0 400u 0 401u {v} 465u {v} 466u 0)
Vlocal rail local 0
Xd local 0 ref en low out pg ics55_ldo
Cpg pg 0 100f
Rseries out cc 4.7
Cout cc 0 .47u
Istep out 0 pwl(0 0 340u 0 341u 10m 380u 10m 381u 0 410u 0 411u .1m 450u .1m 451u 0)'''
    rows=run(f'chain/{i}',net,circuit,'tran .2u 520u 0 .3u','v(out) v(pg) v(bg) v(ref) i(vlocal) i(vs)',
             cr,t,extra=[cr+'_bjt',cr+'_mom'])
    if rows[-1][0]<519.99e-6: raise ValueError(i)
    data=[r for r in rows if 330<=r[0]*1e6<=499]
    stable=[r for r in rows if 330<=r[0]*1e6<=340 or 365<=r[0]*1e6<=380 or 430<=r[0]*1e6<=450 or 485<=r[0]*1e6<=499]
    lo=min(r[1] for r in stable);hi=max(r[1] for r in stable)
    edges=[r[0]*1e6 for q,r in zip(rows,rows[1:]) if (q[2]>=v/2)!=(r[2]>=v/2)]
    checks=dict(regulation=lo>=1.164 and hi<=1.236,step=all(1.1<=r[1]<=1.3 for r in data),
                pg=len(edges)==2 and 130<edges[0]<330 and 500<edges[1]<510,
                startup=max(r[1] for r in rows if r[0]<130e-6)<.1)
    return [dict(index=i,rc=rc or 'schematic',corner=cr,vdd=v,temp_C=t,trim=code,
                 bg_peak=max(r[3] for r in rows),ref_peak=max(r[4] for r in rows),vmin=lo,vmax=hi,
                 step_min=min(r[1] for r in data),step_max=max(r[1] for r in data),
                 peak_supply_mA=max(-r[6]*1e3 for r in rows),pg_edges=len(edges),
                 failures=' '.join(k for k,val in checks.items() if not val))]


def overload(case):
    cr,v,t=case
    # Finite current demand with a hard overload, then remove it. Supply power
    # dissipation and capacitor discharge currents require system-level review.
    body=deck(v)+'''\nRnom out 0 1200
Vctrl ctrl 0 pwl(0 0 25u 0 26u 1 90u 1 91u 0)
Gfault out 0 value={v(ctrl)*v(out)/10}'''
    rows=run(f'fault/{cr}_{v}_{t}',netlist(),body,'tran .05u 290u 0 .15u','v(out) v(pg) i(vdd)',cr,t)
    if rows[-1][0]<289.99e-6: raise ValueError(case)
    fault=[r for r in rows if 65e-6<=r[0]<=89e-6]
    end=[r for r in rows if r[0]>260e-6]
    flags=[r[2]>v/2 for r in rows]
    events=sum(a!=b for a,b in zip(flags,flags[1:]))
    checks=dict(limit=all(.010<-r[3]<.030 and r[1]<.32 and r[2]<.1*v for r in fault),
                recovery=all(abs(r[1]-1.2)<=.036 and r[2]>.9*v for r in end),pg=events==2)
    return [dict(corner=cr,vdd=v,temp_C=t,peak_supply_mA=max(-r[3]*1e3 for r in rows),
                 fault_mA=max(-r[3]*1e3 for r in fault),fault_V=max(r[1] for r in fault),
                 recovered_V=end[-1][1],pg_edges=events,failures=' '.join(k for k,val in checks.items() if not val))]


def headroom(case):
    cr,t=case
    rows=run(f'headroom/{cr}_{t}',netlist(),deck(3.3)+'\nRl out 0 120',
             'dc Vdd 3.6 1.2 -.01','v(out) i(vdd) v(pg)',cr,t)
    if len(rows)!=241: raise ValueError(case)
    first=next((r for r in rows if r[1]<1.164),None)
    if not first: raise ValueError('threshold not reached')
    return [dict(corner=cr,temp_C=t,first_below_spec_vdd=first[0],vout=first[1],
                 load_mA=first[1]/.12,headroom_V=first[0]-first[1],failures='' if first[0]<3 else 'headroom')]


if __name__=='__main__':
    points=[('tt',3.3,27),('ss',3,-40),('ff',3.6,125)]
    if sys.argv[1]=='stress':
        report('headroom',headroom,product(['tt','ss','ff','fnsp','snfp'],[-40,27,125]))
        report('fault',overload,product(['tt','ss','ff','fnsp','snfp'],[3,3.6],[-40,125]))
    else:
        views=['',*RC] if sys.argv[1]=='chain' else ['']
        report(sys.argv[1],joint,enumerate((rc,*pt) for rc,pt in product(views,points)))
