"""Electrical characterization with explicit external capacitor and total series resistance."""
import cmath
import csv
import math
import os
import re
from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import sys
from reference import design
from mismatch import local_models,draw

ROOT=Path(__file__).resolve().parent
BUILD=ROOT/'build'
MODEL=Path(os.environ['MODEL']).resolve()
NG=os.environ.get('NGSPICE','ngspice')
PVT=list(product(['tt','ff','ss','fnsp','snfp'],[3,3.3,3.6],[-40,27,125]))
RC=['typ','cbest','cworst','rcbest','rcworst']
C=design()


def run(path,net,body,cmd,probes,cr='tt',t=27,method='gear',extra=()):
    d=BUILD/path;d.mkdir(exist_ok=True,parents=True)
    res=cr if cr in ('tt','ff','ss') else 'tt'
    (d/'.spiceinit').write_text('set ngbehavior=hsa\nset num_threads=1\nsetseed 7781\n')
    lines=['LDO electrical test']+[f".lib '{MODEL}' {section}" for section in [cr+'_mos',res+'_res',*extra]]
    lines.extend([net,body,f'.temp {t}',f'.options method={method} reltol=1e-5 abstol=1e-13',
                  '.control','set wr_singlescale','set numdgt=13',cmd,'wrdata data '+probes,'quit','.endc','.end'])
    (d/'test.cir').write_text('\n'.join(lines)+'\n');data=d/'data';data.unlink(missing_ok=True)
    with (d/'log').open('w') as stream:
        ret=subprocess.run([NG,'-b','test.cir'],cwd=d,stdout=stream,stderr=subprocess.STDOUT,timeout=360)
    log=(d/'log').read_text(errors='replace').lower()
    if ret.returncode or not data.exists() or any(k in log for k in ('error:', 'timestep too small','simulation(s) aborted')):
        raise RuntimeError(d/'log')
    rows=[tuple(map(float,l.split())) for l in data.read_text().splitlines()]
    if not rows or not all(math.isfinite(x) for r in rows for x in r): raise ValueError(data)
    return rows


def deck(v,low=0,cap=.47,esr=4.7,enabled='rail',supply='',ref='Vref ref 0 1.2'):
    mode='rail' if low else '0'
    return f'''Vdd rail 0 {supply or v}
{ref}
Xd rail 0 ref {enabled} {mode} out pg ics55_ldo
Cpg pg 0 100f
Resr out cc {esr}
Cl cc 0 {cap}u'''


def netlist(rc='',full=False):
    if not rc: return C.cell().spice()
    ext='.spice' if full else '.reduced.spice'
    return (BUILD/'physical'/(rc+ext)).read_text().replace('\\$','zz').replace('$','zz')


def dc(path,net,cr,v,t,low):
    max_mA=.1 if low else 10
    r=run(path,net,deck(v,low)+'\nIload out 0 0',f'dc Iload 0 {max_mA}m {max_mA/10}m',
          'v(out) i(vdd) v(pg) i(vref)',cr,t)
    if len(r)!=11 or abs(r[-1][0]*1e3-max_mA)>1e-6: raise ValueError(path)
    out=[x[1] for x in r];iq=[(-x[2]-x[0])*1e6 for x in r]
    good=min(x[3] for x in r)
    return dict(vmin=min(out),vmax=max(out),iq0_uA=iq[0],max_overhead_uA=max(iq),pg_min_V=good,
                ref_uA=max(-x[4]*1e6 for x in r),failures='' if min(out)>=1.164 and max(out)<=1.236
                and good>.9*v and 0<min(iq)<=max(iq)<=100 else 'dc')


def loop(args):
    i,(cr,v,t,low,load,cap,esr,rc)=args
    net,n=re.subn(r'(?im)^(X\S+ \S+) out (\S+ \S+ nmod3p3_lp )',r'\1 feedback \2',netlist(rc))
    if n!=2: raise ValueError('feedback polarity')
    net=re.sub(r'(?im)^\.ends','Vinj feedback out dc 0 ac 1\n.ends',net)
    mode='rcloop' if rc else 'loop'
    rows=run(f'{mode}/{i}',net,deck(v,low,cap,esr)+f'\nIload out 0 {load}m',
             'ac dec 50 .1 1G','v(out) v(xd.feedback)',cr,t)
    if len(rows)!=501: raise ValueError(i)
    gain=[(f,-complex(a,b)/complex(x,y)) for f,a,b,x,y in rows]
    drops=[n for n in range(1,len(gain)) if abs(gain[n-1][1])>=1>abs(gain[n][1])]
    pm=unity=0
    if len(drops)==1:
        n=drops[0];f,a=gain[n-1];g,b=gain[n]
        k=math.log(abs(a))/math.log(abs(a/b))
        angle=cmath.phase(gain[0][1])+sum(cmath.phase(y[1]/x[1]) for x,y in zip(gain[:n-1],gain[1:n]))
        pm=180+math.degrees(angle+k*cmath.phase(b/a));unity=f*(g/f)**k
    ok=55<=pm<180 and gain[0][1].real>1 and abs(gain[-1][1])<1
    return [dict(index=i,corner=cr,vdd=v,temp_C=t,low=low,load_mA=load,cap_uF=cap,esr_ohm=esr,**({'rc':rc} if rc else {}),
                 crossings=len(drops),unity_Hz=unity,pm_deg=pm,failures='' if ok else 'loop')]


def startup(path,net,cr,v,t,cap,esr,low=0,method='gear',resistive=False):
    load=.1 if low else 10
    body=deck(v,low,cap,esr,'en')+f'\nVen en 0 pwl(0 0 10u 0 11u {v})'
    if resistive: body+=f'\nRl out 0 {1200/load}'
    else: body+=f'\nIl out 0 pwl(0 0 245u 0 246u {load}m 310u {load}m 311u 0)'
    rows=run(path,net,body,'tran .1u 390u 0 .15u','v(out) v(pg) i(vdd)',cr,t,method)
    if abs(rows[-1][0]-390e-6)>1e-9: raise ValueError(path)
    late=max((r[0]*1e6 for r in rows if r[0]<240e-6 and abs(r[1]-1.2)>.036),default=0)
    transient=[r[1] for r in rows if r[0]>240e-6]
    steady=[r[1] for r in rows if 230e-6<r[0]<245e-6 or 298e-6<r[0]<310e-6 or r[0]>380e-6]
    flags=[r[2]>v/2 for r in rows];edges=sum(a!=b for a,b in zip(flags,flags[1:]))
    checks=dict(start=late-11<=200,steady=min(steady)>=1.164 and max(steady)<=1.236,
                transient=min(transient)>=1.1 and max(transient)<=1.30,pg=edges==1 and flags[-1] and not flags[0])
    return dict(start_us=max(0,late+.15-11),min_V=min(transient),max_V=max(transient),peak_V=max(r[1] for r in rows),
                peak_mA=max(-r[3]*1000 for r in rows),pg_edges=edges,
                failures=' '.join(k for k,p in checks.items() if not p))


def protect(case):
    cr,v,t=case
    body=deck(v)+'\nVfault out 0 0'
    path=f'limit/{cr}_{v}_{t}'
    rows=run(path,netlist(),body,'dc Vfault 0 1.19 .01','i(vfault) v(pg) i(vdd)',cr,t)
    if len(rows)!=120: raise ValueError(path)
    pg=next((r[0] for r in rows if r[2]>=v*.5),0)
    short=rows[0][1]*1000;peak=max(r[1]*1000 for r in rows)
    return [dict(corner=cr,vdd=v,temp_C=t,short_mA=short,max_mA=peak,pg_rise_V=pg,
                 failures='' if 10.1<short and peak<=30 and 1.05<=pg<=1.17 else 'limit_or_pg')]


def dispatch(mode):
    loads=[(0,0),(0,.01),(0,.1),(0,1),(0,5),(0,10),(1,0),(1,.1)]
    if mode=='loop':
        points=[(*p,*l,cap,esr,'') for p,l,cap,esr in product(PVT,loads,[.47,.68],[4.7,5.6])]
        return loop,enumerate(points)
    if mode=='rcloop':
        points=[('tt',3.3,27,*l,cap,esr,rc) for rc,l,(cap,esr) in product(RC,loads,[(.47,4.7),(.68,5.6)])]
        return loop,enumerate(points)
    if mode=='limit': return protect,PVT
    if mode=='mc':
        defs=local_models(MODEL,C)
        def sample(seed):
            return [dict(seed=seed,**dc(f'mc/{seed}',draw(C,seed,defs),'tt',3.3,27,0))]
        return sample,range(1,129)
    if mode in ('dc','post'):
        def static(case):
            rc,cr,v,t,low=case
            return [dict(rc=rc,corner=cr,vdd=v,temp_C=t,low=low,
                         **dc(f'{mode}/{rc}_{cr}_{v}_{t}_{low}',netlist(rc),cr,v,t,low))]
        return static,[(rc,*p,m) for rc,p,m in product(RC if mode=='post' else [''],
                    [('tt',v,27) for v in (3,3.3,3.6)] if mode=='post' else PVT,[0,1])]
    if mode in ('tran','rcstep','numeric'):
        def transient(args):
            i,(rc,cr,v,t,cap,esr,low,method,res)=args
            result=startup(f'{mode}/{i}',netlist(rc),cr,v,t,cap,esr,low,method,res)
            return [dict(index=i,rc=rc,corner=cr,vdd=v,temp_C=t,cap_uF=cap,esr_ohm=esr,low=low,
                         method=method,resistive=int(res),**result)]
        points=[('tt',3.3,27),('ss',3,-40),('ff',3.6,125),('fnsp',3,125),('snfp',3.6,-40)]
        cases=[(rc,*p,cap,esr,low,method,res) for rc,p,(cap,esr),low,method,res in product(
            RC if mode=='rcstep' else [''],points[:1] if mode=='rcstep' else points,
            [(.47,4.7),(.68,5.6)],[0,1],['gear','trap'] if mode=='numeric' else ['gear'],
            [True,False] if mode=='tran' else [False])]
        return transient,enumerate(cases)
    raise ValueError(mode)


def report(mode,fn,cases):
    target=BUILD/'reports'/(mode+'.csv');target.parent.mkdir(exist_ok=True,parents=True)
    target.unlink(missing_ok=True)
    with ThreadPoolExecutor(int(os.getenv('JOBS','8'))) as pool:
        rows=[r for group in pool.map(fn,cases) for r in group]
    with target.open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
    failed=sum(bool(r['failures']) for r in rows)
    print(mode,len(rows),'failed',failed,flush=True)
    if failed: raise SystemExit(1)


if __name__=='__main__':
    mode=sys.argv[1];report(mode,*dispatch(mode))
