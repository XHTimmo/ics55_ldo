"""Shared release checks, also used by the offline regression."""
import csv
from itertools import product

counts=dict(dc=90,limit=45,loop=1440,mc=128,tran=40,numeric=40,post=30,rcloop=80,
            rcstep=20,headroom=15,fault=20,joint=3)


def verify_reports(folder):
    tables={}
    for name,n in counts.items():
        with (folder/(name+'.csv')).open() as f: rows=list(csv.DictReader(f))
        if len(rows)!=n or any(r['failures'] for r in rows): raise ValueError(name)
        tables[name]=rows
    for name in ('loop','rcloop'):
        for r in tables[name]:
            if not (55<=float(r['pm_deg'])<180 and int(r['crossings'])==1): raise ValueError(r)
    for name in ('dc','mc','post'):
        for r in tables[name]:
            if not (1.164<=float(r['vmin'])<=float(r['vmax'])<=1.236 and
                    0<float(r['iq0_uA'])<=float(r['max_overhead_uA'])<=100 and
                    float(r['pg_min_V'])>.9*float(r.get('vdd',3.3))): raise ValueError(r)
    for name in ('tran','numeric','rcstep'):
        for r in tables[name]:
            if not (0<=float(r['start_us'])<=200 and 1.1<=float(r['min_V'])<=float(r['max_V'])<=1.3
                    and int(r['pg_edges'])==1): raise ValueError(r)
    for r in tables['limit']:
        if not 10.1<=float(r['short_mA'])<=float(r['max_mA'])<=30: raise ValueError(r)
    loads=[(0,0),(0,.01),(0,.1),(0,1),(0,5),(0,10),(1,0),(1,.1)]
    expected=set(product(['tt','ff','ss','fnsp','snfp'],[3,3.3,3.6],[-40,27,125],loads,[.47,.68],[4.7,5.6]))
    actual={(r['corner'],float(r['vdd']),int(r['temp_C']),(int(r['low']),float(r['load_mA'])),
             float(r['cap_uF']),float(r['esr_ohm'])) for r in tables['loop']}
    if expected!=actual: raise ValueError('incomplete stability matrix')
    if {int(r['seed']) for r in tables['mc']}!=set(range(1,129)): raise ValueError('mismatch seeds')
    for name in ('connectivity','reduced'):
        with (folder/(name+'.csv')).open() as f: rows=list(csv.DictReader(f))
        if len(rows)!=5 or any((r['devices'],r['nets'])!=('91','42') for r in rows): raise ValueError(name)
