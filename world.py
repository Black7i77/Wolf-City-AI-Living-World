"""Persistent, deterministic agent and city simulation. No network or neural model."""
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from collections import deque, Counter
from contextlib import closing
import tempfile
import json, random, sqlite3, math
from social import personality, tick as social_tick, christmas_gifts

# Wolf City Global Time Engine v0.6.2
import os
from tzlocal import get_localzone

def detect_timezone():
    override = os.environ.get("WOLF_CITY_TZ", "").strip()

    if override and override.lower() != "auto":
        return ZoneInfo(override)

    return get_localzone()

TZ = detect_timezone()

GROWTH_SECONDS=300
MAX_BLOCKS=1200
MAX_PEOPLE=4000
BUILD_SECONDS=60
MAX_CATCHUP=86400
NAMES='Alex Maya Noah Ava Leo Sofia Finn Ruby Kai Mila Sam Ivy Luca Jade Max Zoe Eli Nina Ben Ella Amir Lily Hugo Rose'.split()
KINDS=['house','shop','house','park','office','house','church','house','shop','park','office','house']

def easter(year):
    a=year%19; b,c=divmod(year,100); d,e=divmod(b,4); f=(b+8)//25; g=(b-f+1)//3
    h=(19*a+b-d-g+15)%30; i,k=divmod(c,4); l=(32+2*e+2*i-h-k)%7; m=(a+11*h+22*l)//451
    return ((h+l-7*m+114)//31,(h+l-7*m+114)%31+1)
def festival(t):
    if (t.month,t.day)==(12,25):return 'Christmas Day'
    if (t.month,t.day)==(1,1):return 'New Year'
    if (t.month,t.day)==easter(t.year):return 'Easter Sunday'
    return ''
def utc_now():return datetime.now(timezone.utc).timestamp()
@dataclass
class Citizen:
    id:int; name:str; home:int; work:int; birthday:str; faith:bool; color:int; wage:int; money:int=100; age:int=25; partner:int|None=None; married:bool=False

class World:
    def __init__(self,now=None):
        self.last=utc_now() if now is None else now
        self.next_growth=self.last+GROWTH_SECONDS;self.blocks=[];self.people=[];self.events=['Welcome to Evergreen Harbour.'];self.life_events=[];self.celebrations=[];self.steps=0;self.bonds={};self.next_social=(int(self.last//3600)+1)*3600
        self._cache_reset()
        for y in range(6):
            for x in range(-4,4):self.add_block(x,y,('park' if (x,y) in ((0,2),(1,2)) else 'tower' if x in (-2,-1) and y in (2,3) else KINDS[(y*8+x+6)%len(KINDS)]),initial=True)
        self.expand_foundation(); self.populate(160); self.begin_build(self.last)
    def expand_foundation(self):
        # Extend westward, preserving every existing block index and citizen ID.
        for y in range(6):
            for x in range(-8,-4):
                if (x,y) not in self.grid():
                    kind=('tower' if x in (-5,-6) and y in (1,2,3) else 'office' if (x+y)%5==0 else 'park' if (x+y)%4==0 else 'shop' if (x+y)%3==0 else 'house')
                    self.add_block(x,y,kind,initial=True)
        for x in range(-4,4):
            if (x,6) not in self.grid():self.add_block(x,6,'house' if x%2 else 'park',initial=True)
    def _cache_reset(self):self._grid=None;self._routes={};self._plans={};self._plan_date=None
    def grid(self):
        if self._grid is None:self._grid={(b['x'],b['y']):i for i,b in enumerate(self.blocks)}
        return self._grid
    def log(self,msg):self.events=(self.events+[msg])[-12:]
    def log_life(self,msg):
        self.life_events=(self.life_events+[msg])[-100:];self.log(msg)
    def add_block(self,x,y,kind,initial=False,ready=None):
        b={'x':x,'y':y,'kind':kind,'seed':40109+len(self.blocks)*193}
        if ready is not None:b['ready']=ready
        self.blocks.append(b);self._cache_reset()
        if not initial:self.log(f'Construction started: {kind} ({x}, {y}).')
    def indices(self,*kinds):return [i for i,b in enumerate(self.blocks) if b['kind'] in kinds and 'ready' not in b]
    def populate(self,count):
        homes=self.indices('house');jobs=self.indices('shop','office','tower');counts=Counter(p.home for p in self.people)
        for _ in range(count):
            i=len(self.people);r=random.Random(9103+i)
            home=min(homes,key=lambda j:(counts[j],j));counts[home]+=1
            self.people.append(Citizen(i,NAMES[i%len(NAMES)]+(' '+str(i//len(NAMES)+1) if i>=len(NAMES) else ''),home,jobs[i%len(jobs)],f'{r.randint(1,12):02}-{r.randint(1,28):02}',r.random()<.35,r.randrange(6),r.randint(35,85),age=r.randint(18,72)))
        self._plans.clear()
    def begin_build(self,at):
        if len(self.blocks)>=MAX_BLOCKS:return
        grid=self.grid(); candidates={(x+dx,y+dy) for x,y in grid for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)) if x+dx<=3 and (x+dx,y+dy) not in grid}
        # Grow inland in all directions; avoid an infinitely narrow strip.
        x,y=min(candidates,key=lambda p:(max(abs(p[0]+1),abs(p[1]-2)),abs(p[0]+1)+abs(p[1]-2),p[1],p[0]))
        count=Counter(b['kind'] for b in self.blocks); demand=len(self.people)-count['house']*4
        if demand>=0 and self.steps%4!=3:kind='house'
        elif count['shop']*14<len(self.people):kind='shop'
        elif (count['office']+count['tower'])*14<len(self.people):kind='tower' if self.steps%3==0 else 'office'
        elif count['park']*18<len(self.people):kind='park'
        else:kind=['house','shop','park','tower','house','office'][self.steps%6]
        self.add_block(x,y,kind,ready=at+BUILD_SECONDS)
    def complete(self,b):
        b.pop('ready');self.steps+=1;self._cache_reset()
        if b['kind']=='house' and len(self.people)<MAX_PEOPLE:self.populate(min(3,MAX_PEOPLE-len(self.people)))
        self.log(f'Opened new {b["kind"]} at ({b["x"]}, {b["y"]}).')
    def advance(self,now):
        if now<=self.last:return
        start=self.last
        if now-start>MAX_CATCHUP:
            start=now-MAX_CATCHUP; self.next_growth=max(self.next_growth,start+GROWTH_SECONDS);self.next_social=max(self.next_social,(int(start//3600)+1)*3600)
            self.log('Offline growth catch-up limited to the most recent 24 hours.')
        date=datetime.fromtimestamp(start,TZ).date()+timedelta(days=1)
        def midnight(d):return datetime(d.year,d.month,d.day,tzinfo=TZ).timestamp()
        pending=[b for b in self.blocks if 'ready' in b]
        for b in pending:
            if b['ready']<=start:self.complete(b)
        while True:
            pending=[b for b in self.blocks if 'ready' in b]
            ready=min((b['ready'] for b in pending),default=float('inf'))
            event=min(ready,self.next_growth,midnight(date),self.next_social)
            if event>now:break
            if event==ready:
                for b in pending:
                    if b['ready']==ready:self.complete(b)
            elif event==self.next_growth:
                self.begin_build(event);self.next_growth+=GROWTH_SECONDS
            elif event==self.next_social:
                social_tick(self,event);self.next_social+=3600
            else:
                t=datetime.fromtimestamp(event,TZ)
                if festival(t):
                    message=f'{date}: {festival(t)} celebrations!';self.log(message);self.celebrations=(self.celebrations+[message])[-100:]
                for p in self.people:
                    if date.weekday()<5 and not festival(t):p.money+=p.wage
                    p.money=max(0,p.money-15)
                    if p.birthday==date.strftime('%m-%d'):p.age+=1;self.log_life(f'Happy birthday, {p.name}!')
                if festival(t)=='Christmas Day':christmas_gifts(self)
                date+=timedelta(days=1);self._plans.clear()
        self.last=now
    def snapshot(self):return {'version':4,'life_events':self.life_events,'bonds':self.bonds,'next_social':self.next_social,'last':self.last,'next_growth':self.next_growth,'blocks':self.blocks,'people':[asdict(p) for p in self.people],'events':self.events,'celebrations':self.celebrations,'steps':self.steps}
    @classmethod
    def restore(cls,d):
        obj=cls.__new__(cls);obj.last=d['last'];obj.next_growth=d['next_growth'];obj.blocks=d['blocks'];obj.people=[Citizen(**p) for p in d['people']];obj.events=d['events'];obj.life_events=d.get('life_events',[]);obj.celebrations=d.get('celebrations',[]);obj.steps=d['steps'];obj.bonds=d.get('bonds',{});obj.next_social=d.get('next_social',(int(obj.last//3600)+1)*3600);obj._cache_reset()
        if d.get('version',1)==1:
            for y in range(6):
                for x in range(-4,4):
                    if (x,y) not in obj.grid():obj.add_block(x,y,KINDS[(y*8+x+4)%len(KINDS)],initial=True)
            obj.populate(max(0,96-len(obj.people)));obj.next_growth=obj.last+GROWTH_SECONDS;obj.begin_build(obj.last);obj.log('Genesis world upgraded to v0.2.')
        if d.get('version',1)<3:
            obj.expand_foundation();obj.populate(max(0,160-len(obj.people)));obj.log('Willow Bay expanded: v0.3 city districts opened.')
        return obj
    def door(self,i):
        b=self.blocks[i];return (b['x']*96+39,b['y']*96+75)
    def route(self,a,b):
        if (a,b) in self._routes:return self._routes[a,b]
        u=self.blocks[a];v=self.blocks[b];start=(u['x'],u['y']);end=(v['x'],v['y']);grid=self.grid();q=deque([start]);prev={start:None}
        while q:
            p=q.popleft()
            if p==end:break
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                n=(p[0]+dx,p[1]+dy)
                if n in grid and n not in prev:prev[n]=p;q.append(n)
        if end not in prev:return [self.door(a)]
        path=[];p=end
        while p is not None:path.append(p);p=prev[p]
        pts=[self.door(a)]+[(x*96+75,y*96+75) for x,y in reversed(path)]+[self.door(b)]
        self._routes[a,b]=pts
        if len(self._routes)>4096:self._routes.clear()
        return pts
    def choose(self,p,kinds,r):
        choices=self.indices(*kinds)
        if not choices:return p.home
        x,y=self.door(p.home)
        nearest=sorted(choices,key=lambda i:math.dist((x,y),self.door(i)))[:5]
        return r.choice(nearest)
    def plan(self,p,t):
        day=t.date()
        if day!=self._plan_date:self._plans.clear();self._plan_date=day
        if p.id in self._plans:return self._plans[p.id]
        r=random.Random(p.id*1000003+day.toordinal());traits=personality(p.id);holiday=festival(t);off=t.weekday()>=5 or bool(holiday);shift=r.uniform(0,.65)
        # Independent goals based on faith, finances, weekday and daily preference.
        morning=self.choose(p,('church',),r) if p.faith and (t.weekday()==6 or holiday in ('Christmas Day','Easter Sunday')) else self.choose(p,('park','shop'),r)
        evening=self.choose(p,('shop',),r) if p.money>=15 and r.random()<traits['ambition']/150 else self.choose(p,('park',),r)
        late=r.random()<traits['sociability']/145
        if p.partner is not None and r.random()<.55:
            companion=self.people[p.partner];evening=self.choose(companion,('park',),random.Random(day.toordinal()+min(p.id,companion.id)))
        # (start hour, destination, purpose); walking occupies first part of each leg.
        plan=[(0,p.home,'Sleeping'),(6+shift,p.home,'At home'),(8+shift,morning,'Celebrating' if holiday else 'Leisure') if off else (7+shift,p.work,'At work'),(12+shift,self.choose(p,('park','shop'),r),'Lunch'),(13+shift,morning if off else p.work,'Leisure' if off else 'At work'),(17+shift,evening,'Shopping' if self.blocks[evening]['kind']=='shop' else 'At the park'),(19+shift,p.home,'At home')]
        if late:plan.extend([(21+shift,self.choose(p,('park','shop'),r),'Evening stroll'),(23+shift,p.home,'Sleeping')])
        else:plan.append((22+shift,p.home,'Sleeping'))
        self._plans[p.id]=plan;return plan
    def location(self,p,t):
        h=t.hour+t.minute/60+t.second/3600+t.microsecond/3.6e9;plan=self.plan(p,t)
        i=max(i for i,item in enumerate(plan) if item[0]<=h);start,dest,activity=plan[i];source=plan[max(0,i-1)][1];pts=self.route(source,dest) if source!=dest else [self.door(dest)]
        lengths=[math.dist(a,b) for a,b in zip(pts,pts[1:])];total=sum(lengths);duration=max(.025,min(.45,total/1800))
        if total and h-start<duration:
            distance=total*(h-start)/duration
            for a,b,l in zip(pts,pts[1:],lengths):
                if l and distance<=l:return (a[0]+(b[0]-a[0])*distance/l,a[1]+(b[1]-a[1])*distance/l,'Walking',True)
                distance-=l
        x,y=self.door(dest);visible=activity in ('Leisure','Celebrating','Lunch','At the park','Evening stroll')
        if visible:
            # Walk around the pedestrian plaza rather than teleporting through buildings.
            phase=(h*3600/24+p.id*.37)%4; k=int(phase);frac=phase-k
            corners=[(x-16,y),(x+25,y),(x+25,y-6),(x-16,y-6),(x-16,y)]
            a,b=corners[k:k+2];x=a[0]+(b[0]-a[0])*frac;y=a[1]+(b[1]-a[1])*frac
        return (x,y,activity,visible)

def save(world,path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)');db.execute('INSERT OR REPLACE INTO state VALUES (1,?)',(json.dumps(world.snapshot()),))
def _read_state(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)')
        return db.execute('SELECT payload FROM state WHERE id=1').fetchone()


def _recover(path, now):
    # Quarantine the closed database before allowing a fresh world to be saved.
    # Use a private new directory each time. Never overwrite a previous backup.
    if any(Path(str(path) + suffix).exists() for suffix in ('-wal', '-shm', '-journal')):
        raise RuntimeError('Save has SQLite side files. Close other sessions and back up the save folder before recovery.')
    folder = Path(tempfile.mkdtemp(prefix='damaged-save-', dir=path.parent))
    backup = folder / path.name
    path.rename(backup)  # On failure propagate the error and leave the original in place.
    world = World(now)
    world.log(f'Save unreadable. Original moved to {backup}. New city started.')
    return world


def load(path, now=None):
    now = utc_now() if now is None else now
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        row = _read_state(path)
    except sqlite3.DatabaseError as error:
        # Busy, locked, read-only and other operational errors must never reset a city.
        code = getattr(error, 'sqlite_errorcode', 0) & 0xff
        if code not in (11, 26):  # SQLITE_CORRUPT, SQLITE_NOTADB
            raise
        return _recover(path, now)
    if row is None:
        return World(now)
    try:
        data = json.loads(row[0])
        if not isinstance(data, dict):
            raise ValueError('Invalid city save')
        if data.get('version', 1) > 4:
            raise RuntimeError('This save needs a newer version of Wolf City.')
        world = World.restore(data)
    except (ValueError, KeyError, TypeError, IndexError):
        return _recover(path, now)
    world.advance(now)
    return world
