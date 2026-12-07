import unittest,tempfile
from pathlib import Path
from datetime import datetime
from PIL import Image
from world import World,TZ,save,load
from festive import points,festive_date,fallback
from native_engine import festive_glow,festive_native
from inspector import profile,select_citizen
from pixel import frame,screen_point,TOP,MAP_W,MAP_H

class ChristmasTests(unittest.TestCase):
    def setUp(self):self.t=datetime(2026,12,25,3,tzinfo=TZ);self.w=World(self.t.timestamp())
    def test_calendar(self):
        for m,d,expected in [(11,30,False),(12,1,True),(12,25,True),(12,26,False),(1,1,False)]:
            self.assertEqual(festive_date(datetime(2026,m,d,tzinfo=TZ)),expected)
    def test_animation(self):
        args=('house',42,20,30,192)
        a=points(*args,0,True);b=points(*args,1.2,True)
        self.assertEqual([p[:-1] for p in a],[p[:-1] for p in b]);self.assertNotEqual(a,b)
        self.assertEqual(points(*args,0,True,True),points(*args,1.2,True,True))
        self.assertEqual(points('construction',42,0,0,192,0,True),[])
    def test_colored_glow_and_clip(self):
        im=Image.new('RGB',(20,20),(30,30,30));p=[(7,7,5,255,0,0,120),(0,0,4,0,255,0,100)]
        out=festive_glow(im.copy(),2,15,18,p);self.assertEqual(out.getpixel((7,7)),(150,30,30));self.assertEqual(out.getpixel((0,0)),(30,30,30));self.assertEqual(out.getpixel((16,7)),(30,30,30))
        self.assertEqual(out.tobytes(),fallback(im.copy(),2,15,18,p).tobytes())
    def test_sleeping_selection(self):
        p=self.w.people[0];block=self.w.blocks[p.home];cam=(block['x']*96+48,block['y']*96+48,192);x,y=screen_point(block['x']*96+40,block['y']*96+40,cam)
        a=select_citizen(self.w,self.t,x,y,cam,None);b=select_citizen(self.w,self.t,x,y,cam,a)
        self.assertEqual(self.w.people[a].home,p.home);self.assertNotEqual(a,b);self.assertEqual(profile(self.w,self.w.people[a],self.t)['activity'],'Sleeping');self.assertTrue(profile(self.w,p,self.t)['wake'].startswith('06:'))
    def test_life_log_save(self):
        self.w.log_life('Wedding: Example!');[self.w.log('Construction') for _ in range(15)]
        self.assertNotIn('Wedding: Example!',self.w.events);self.assertIn('Wedding: Example!',self.w.life_events)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'world.db';save(self.w,p);self.assertEqual(load(p,self.w.last).life_events,self.w.life_events)
        old=self.w.snapshot();old.pop('life_events');self.assertEqual(World.restore(old).life_events,[])
    def test_frame_animation(self):
        from traffic import Traffic
        tr=Traffic(self.w);cam=(-200,260,192)
        a=frame(self.w,self.t,cam,anim=0,selected=0,traffic=tr);b=frame(self.w,self.t,cam,anim=1,selected=0,traffic=tr)
        self.assertNotEqual(a.crop((0,TOP,MAP_W,MAP_H)).tobytes(),b.crop((0,TOP,MAP_W,MAP_H)).tobytes())
if __name__=='__main__':unittest.main()
