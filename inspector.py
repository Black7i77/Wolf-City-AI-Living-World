from social import personality
import math

def profile(world,p,t):
    _,_,activity,_=world.location(p,t);traits=personality(p.id);top=sorted(traits,key=traits.get,reverse=True)[:2]
    wake=next((hour for hour,_,task in world.plan(p,t) if task!='Sleeping'),None);minutes=round(wake*60) if wake is not None else None
    friends=sum(str(p.id) in k.split(':') and b['stage'] in ('friend','dating','married') for k,b in world.bonds.items())
    job={'shop':'Shop worker','office':'Office worker','tower':'Office worker'}.get(world.blocks[p.work]['kind'],'Worker')
    relationship=('Married: ' if p.married else 'Dating: ')+world.people[p.partner].name if p.partner is not None else 'Single'
    return {'activity':activity,'traits':' / '.join(k.title() for k in top),'wake':f'{minutes//60:02}:{minutes%60:02}' if minutes is not None else '--:--','friends':friends,'job':job,'relationship':relationship}

def select_citizen(world,t,mx,my,camera,selected):
    from pixel import screen_point,world_point
    best=(10,None)
    for p in world.people:
        x,y,_,outside=world.location(p,t)
        if outside:
            sx,sy=screen_point(x,y,camera);dist=math.hypot(sx-mx,sy-my)
            if dist<best[0]:best=(dist,p.id)
    if best[1] is not None:return best[1]
    wx,wy=world_point(mx,my,camera);idx=world.grid().get((math.floor(wx/96),math.floor(wy/96)))
    if idx is None:return selected
    residents=[p.id for p in world.people if p.home==idx]
    return (residents[(residents.index(selected)+1)%len(residents)] if selected in residents else residents[0]) if residents else selected
