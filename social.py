"""Deterministic personality-driven social decisions, once per simulated hour."""
from collections import defaultdict
import random
from datetime import datetime

def personality(i):
    r=random.Random(17041+i*7919)
    return {k:r.randint(20,100) for k in ('kindness','sociability','creativity','confidence','ambition')}

def tick(world,stamp):
    from world import TZ,festival
    t=datetime.fromtimestamp(stamp,TZ); hour=int(stamp//3600)
    groups=defaultdict(list)
    for p in world.people:
        plan=world.plan(p,t); leg=max((a for a in plan if a[0]<=t.hour),key=lambda a:a[0]);_,dest,activity=leg
        if activity not in ('Sleeping','At home') and world.location(p,t)[2]!='Walking':groups[dest].append(p)
    # Sample bounded nearby encounters rather than comparing every citizen pair.
    for dest,people in sorted(groups.items()):
        r=random.Random(hour*100003+dest);r.shuffle(people)
        for a,b in zip(people[::2],people[1::2]):
            pa,pb=personality(a.id),personality(b.id)
            if r.random()>(pa['sociability']+pb['sociability'])/240:continue
            key=f'{min(a.id,b.id)}:{max(a.id,b.id)}'; bond=world.bonds.setdefault(key,{'score':0,'stage':'acquaintance','since':stamp,'last':stamp})
            bond['last']=stamp;bond['score']=min(100,bond['score']+2+(pa['kindness']+pb['kindness'])//50+int(bool(festival(t))))
            old=bond['stage'];days=(stamp-bond['since'])/86400
            if old=='acquaintance' and bond['score']>=20:bond['stage']='friend';world.log_life(f'{a.name} and {b.name} became friends.')
            elif old=='friend' and days>=3 and bond['score']>=55 and a.partner is None and b.partner is None and a.age>=18 and b.age>=18 and r.random()<.18:
                bond['stage']='dating';bond['dating_since']=stamp;a.partner=b.id;b.partner=a.id;world.log_life(f'{a.name} and {b.name} started dating.')
            elif old=='dating' and stamp-bond['dating_since']>=7*86400 and bond['score']>=85 and a.partner==b.id and b.partner==a.id and r.random()<.2:
                bond['stage']='married';a.married=b.married=True;b.home=a.home;world._plans.clear();world.log_life(f'Wedding: {a.name} and {b.name}!')
    # Keep the acquaintance graph bounded; preserve durable relationships.
    world.bonds={k:v for k,v in world.bonds.items() if v['stage']!='acquaintance' or stamp-v['last']<7*86400}


def christmas_gifts(world):
    """One modest gift per eligible pair, on Christmas midnight only."""
    count=0
    for key,bond in sorted(world.bonds.items()):
        if bond['stage'] not in ('friend','dating','married'):continue
        a,b=(world.people[int(i)] for i in key.split(':'))
        if a.money>=5 and b.money>=5:
            a.money-=5;b.money-=5;bond['score']=min(100,bond['score']+3);count+=1
    if count:world.log_life(f'Christmas: {count} pairs exchanged presents!')
