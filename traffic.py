"""Destination-based local traffic on the connected city street graph."""
from dataclasses import dataclass, field
from collections import deque
import math, random

@dataclass
class Car:
    node: tuple
    color: int
    speed: float
    route: list = field(default_factory=list)
    progress: float = 0
    wait: float = 0
    trips: int = 0
    destination: tuple = None
    last_destination: tuple = None
    def pose(self):
        x,y=self.node; dx,dy=1,0
        if self.route:
            nx,ny=self.route[0];dx,dy=nx-x,ny-y
        # Keep to the left-hand lane. Offset only on straight travel.
        offset=3*min(1,self.progress/9,(96-self.progress)/9) if self.route else 0
        return (x*96+85+dx*self.progress+dy*offset,
                y*96+85+dy*self.progress-dx*offset,dx,dy)

class Traffic:
    def __init__(self,world,seed=312):
        self.r=random.Random(seed);self.cars=[];self.graph={};self.completed=[];self.signature=None;self.sync(world)
    def sync(self,world):
        sig=(len(world.blocks),world.steps)
        if sig==self.signature:return
        self.signature=sig;self.graph=world.grid().copy()
        self.completed=[(b['x'],b['y']) for b in world.blocks if 'ready' not in b]
        count=min(180,max(8,len(self.completed)//2))
        if not self.completed:return
        # New vehicles join the existing fleet as districts grow.
        free=[n for n in self.completed if n not in {c.node for c in self.cars}];self.r.shuffle(free)
        while len(self.cars)<count and free:
            car=Car(free.pop(),self.r.randrange(8),self.r.uniform(28,52),wait=self.r.uniform(0,3));self.cars.append(car)
    def path(self,start,end):
        q=deque([start]);prev={start:None}
        while q:
            node=q.popleft()
            if node==end:break
            x,y=node
            for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if n in self.graph and n not in prev:prev[n]=node;q.append(n)
        if end not in prev:return []
        path=[]
        while end!=start:path.append(end);end=prev[end]
        return path[::-1]
    def dispatch(self,car):
        options=[n for n in self.completed if n!=car.node and n!=car.last_destination]
        if not options:options=[n for n in self.completed if n!=car.node]
        if not options:car.wait=5;return
        # Reach actual destinations rather than restarting at the beginning of a tile.
        for end in self.r.sample(options,min(8,len(options))):
            path=self.path(car.node,end)
            if path:
                car.route=path;car.destination=end;return
        car.wait=5
    def update(self,world,dt):
        self.sync(world);dt=max(0,min(dt,.25))
        # Simple same-lane following gap. Intersection right-of-way is not yet simulated.
        lanes={}
        for car in self.cars:
            if car.route:lanes.setdefault((car.node,car.route[0]),[]).append(car.progress)
        for car in self.cars:
            if car.wait>0:car.wait=max(0,car.wait-dt);continue
            if not car.route:self.dispatch(car);continue
            ahead=[p for p in lanes.get((car.node,car.route[0]),[]) if p>car.progress]
            travel=car.speed*dt
            if ahead:travel=min(travel,max(0,min(ahead)-car.progress-13))
            car.progress+=travel
            if car.progress>=96:
                car.node=car.route.pop(0);car.progress=0
                if not car.route:
                    car.trips+=1;car.last_destination=car.destination;car.wait=self.r.uniform(2,8)
                    car.destination=None
