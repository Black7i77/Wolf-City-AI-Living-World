import unittest,tempfile,sqlite3,json
from pathlib import Path
from datetime import datetime,timedelta
from world import World,save,load,TZ,festival,GROWTH_SECONDS,BUILD_SECONDS,MAX_CATCHUP
from pixel import frame,fit_camera,screen_point,world_point,W,H,MAP_W,MAP_H,TOP

def dt(y=2026,m=12,d=7,h=0,minute=0):return datetime(y,m,d,h,minute,tzinfo=TZ)
class TestWorld(unittest.TestCase):
    def setUp(self):self.t=dt().timestamp();self.w=World(self.t)
    def test_initial(self):
        self.assertEqual(len(self.w.people),160);self.assertEqual(len(self.w.blocks),81);self.assertEqual(sum('ready' not in b for b in self.w.blocks),80)
    def test_building_phase(self):
        self.w.advance(self.t+BUILD_SECONDS-1);self.assertEqual(self.w.steps,0)
        self.w.advance(self.t+BUILD_SECONDS);self.assertEqual(self.w.steps,1)
        self.w.advance(self.t+GROWTH_SECONDS);self.assertEqual(len(self.w.blocks),82);self.assertEqual(sum('ready' in b for b in self.w.blocks),1)
    def test_growth_connected(self):
        self.w.advance(self.t+GROWTH_SECONDS*50);grid=self.w.grid();self.assertEqual(len(grid),len(self.w.blocks));self.assertTrue(all(x<=3 for x,y in grid));self.assertTrue(all(any((x+dx,y+dy) in grid for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))) for x,y in grid))
        self.assertTrue(all('ready' not in self.w.blocks[p.home] and 'ready' not in self.w.blocks[p.work] for p in self.w.people))
    def test_time_no_duplication(self):
        self.w.advance(self.t+310);a=json.dumps(self.w.snapshot());self.w.advance(self.t+310);self.w.advance(self.t-1);self.assertEqual(a,json.dumps(self.w.snapshot()))
    def test_save(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'world.db';save(self.w,p);w=load(p,self.t+GROWTH_SECONDS*2);self.assertEqual(w.steps,2);self.assertEqual(w.people[0].name,self.w.people[0].name);save(w,p);self.assertEqual(load(p,w.last).snapshot(),w.snapshot())
    def test_migrate(self):
        from dataclasses import asdict
        d=self.w.snapshot();d.pop('version');d['blocks']=[{'x':x,'y':y,'kind':('house','shop','park','church')[x],'seed':x+y*4} for y in range(3) for x in range(4)];d['people']=[dict(asdict(self.w.people[0]),home=0,work=1)];d['steps']=0
        w=World.restore(d);self.assertEqual(w.people[0].home,0);self.assertEqual(w.people[0].name,self.w.people[0].name);self.assertEqual(len(w.people),160);self.assertEqual(len(w.blocks),81)
    def test_catchup_cap(self):
        self.w.advance(self.t+MAX_CATCHUP*3);self.assertLessEqual(self.w.steps,290)
    def test_calendar(self):
        self.assertEqual(festival(dt(m=12,d=25)),'Christmas Day');self.assertEqual(festival(dt(2027,3,28)),'Easter Sunday');self.assertEqual(festival(dt(2027,1,1)),'New Year')
    def test_christmas_event(self):
        t=dt(m=12,d=24,h=23).timestamp();w=World(t);w.advance(t+7200);self.assertTrue(any('Christmas Day' in s for s in w.celebrations))
    def test_agents(self):
        p=self.w.people[0];self.assertEqual(self.w.location(p,dt(h=3))[2],'Sleeping');self.assertTrue(any(self.w.location(p,dt(h=22))[3] for p in self.w.people));self.assertTrue(any(self.w.location(p,dt(h=17,minute=15))[2]=='Walking' for p in self.w.people));self.assertGreater(len({self.w.plan(p,dt())[4][1] for p in self.w.people}),1)
    def test_routes(self):
        for p in self.w.people:
            route=self.w.route(p.home,p.work);self.assertEqual(route[0],self.w.door(p.home));self.assertEqual(route[-1],self.w.door(p.work));self.assertTrue(all(a[0]==b[0] or a[1]==b[1] for a,b in zip(route,route[1:])))
    def test_zoom(self):
        for _ in range(30):self.w.advance(self.w.next_growth)
        c=fit_camera(self.w)
        for b in self.w.blocks:
            x,y=screen_point(b['x']*96,b['y']*96,c);self.assertTrue(0<=x<MAP_W and TOP<=y<MAP_H)
        self.assertEqual(world_point(*screen_point(0,0,(0,0,96)),(0,0,96)),(0,0))
    def test_render(self):
        a=frame(self.w,dt(h=12));b=frame(self.w,dt(m=12,d=25,h=12));self.assertEqual(a.size,(W,H));self.assertNotEqual(a.tobytes(),b.tobytes());self.assertNotEqual(a.getpixel((25,90)),b.getpixel((25,90)));self.assertEqual(frame(self.w,dt(h=22),(0,0,1)).size,(W,H))
    def test_traffic(self):
        from traffic import Traffic
        traffic=Traffic(self.w)
        for _ in range(1600):traffic.update(self.w,.15)
        self.assertGreater(sum(c.trips for c in traffic.cars),10)
        self.assertTrue(all(c.node in self.w.grid() for c in traffic.cars))
        for c in traffic.cars:
            self.assertTrue(all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in zip([c.node]+c.route,c.route)))
    def test_v02_preserved(self):
        data=self.w.snapshot();data['version']=2;data['blocks']=data['blocks'][:48];data['people']=[p for p in data['people'] if p['home']<48 and p['work']<48];original=list(data['people']);oldblocks=list(data['blocks']);w=World.restore(data)
        self.assertEqual(w.blocks[:48],oldblocks);self.assertEqual(w.snapshot()['people'][:len(original)],original);self.assertEqual(len(w.blocks),80)
if __name__=='__main__':unittest.main()
