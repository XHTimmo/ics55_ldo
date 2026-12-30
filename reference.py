"""ICS55 1.2 V regulator, OD33. Device dimensions in micrometres."""
from circuit import Circuit
from regulator import mos
from analoglib import Params
from comparator import core


def design(bias=72,tail=3,units=20,width=20,pl=.5,limit=11,sw=1,lp=1,nw=10,nl=3,pw=8,ml=4):
    c=Circuit('ics55_ldo','vdd g vin en low out pg')
    mos(c,'invp','off en vdd vdd','p',3,.5)
    mos(c,'invn','off en g g','n',1,.5)
    mos(c,'disable','gate en vdd vdd','p',5,.5)
    mos(c,'sleep','bn off g g','n',2,1)
    c.string('bias','head','bn','g',4,bias)
    mos(c,'on','head off vdd vdd','p',3,1)
    c.use('bias','nmos_mirror','bn src g g',Params(wn_um=4,length_um=4,mirror_ratio=lp))
    mos(c,'fast','extra bn g g','n',4*(tail-lp),4)
    mos(c,'lpp','active low vdd vdd','p',3,.5)
    mos(c,'lpn','active low g g','n',1,.5)
    mos(c,'lp','src active extra g','n',8,.5)
    for i in range(2):
        c.use(f'dp{i}','nmos_diffpair','out vin diode gate src g',Params(wn_um=nw,length_um=nl))
        c.use(f'pm{i}','pmos_mirror','diode gate vdd vdd',Params(wp_um=pw,length_um=ml))
    for i in range(units): mos(c,f'power{i}','out gate vdd vdd','p',width,pl)
    mos(c,'sense','isense gate vdd vdd','p',sw,pl)
    c.string('sense','isense','g','g',1,limit)
    mos(c,'clamp','trip isense g g','n',2,1)
    c.use('limit','pmos_mirror','trip gate vdd vdd',Params(wp_um=3,length_um=1))
    c.string('bleed','out','g','g',2,50)
    # Sense a fraction of the independent reference at the PG comparator.
    c.string('pgupper','vin','pgref','g',1,36)
    c.string('pglower','pgref','g','g',4,120)
    pg=Circuit('pgcore','vdd g inp inn en out')
    core(pg,hyst='vdd')
    mapping=dict(vdd='vdd',g='g',en='en',inp='out',inn='pgref',out='pg')
    for d in pg.parts:
        nets=' '.join(mapping.get(pin,'pg_'+pin) for pin in d.pins)
        c.add('pg_'+d.name[1:],nets,d.model,*d.params)
    return c


if __name__=='__main__': design().write('views')
