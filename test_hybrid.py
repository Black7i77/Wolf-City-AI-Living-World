import unittest,tempfile
from pathlib import Path
from datetime import datetime
from PIL import Image
from world import World,TZ,save,load
from social import personality,tick,christmas_gifts
import native_engine as n
from pixel import tile,frame,W,H,TOP,MAP_W,MAP_H

class HybridTests(unittest.TestCase):
    def setUp(self):self.t=datetime(2026,12,7,12,tzinfo=TZ);self.w=World(self.t.timestamp())
    def test_traits(self):
        self.assertEqual(personality(1),personality(1));self.assertNotEqual(personality(1),personality(2));self.assertTrue(all(20<=v<=100 for v in personality(1).values()))
    def test_relationship_lifecycle(self):
        w=self.w;w.people=w.people[:2];a,b=w.people;a.age=b.age=25
        w.plan=lambda p,t:[(0,0,'Leisure')];w.location=lambda p,t:(0,0,'Leisure',True)
        for i in range(24*60):tick(w,self.t.timestamp()+i*3600)
        self.assertTrue(a.married and b.married);self.assertEqual(a.partner,b.id);self.assertEqual(b.partner,a.id);self.assertEqual(a.home,b.home);self.assertEqual(w.bonds['0:1']['stage'],'married')
    def test_gifts(self):
        w=self.w;w.bonds={'0:1':{'stage':'friend','score':25,'since':w.last,'last':w.last}};a,b=w.people[:2];a.money=b.money=10
        christmas_gifts(w);self.assertEqual((a.money,b.money),(5,5));self.assertEqual(w.bonds['0:1']['score'],28)
    def test_social_save(self):
        w=self.w;w.advance(w.last+7200)
        self.assertTrue(w.bonds)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'evergreen.sqlite3';save(w,p);self.assertEqual(w.snapshot(),load(p,w.last).snapshot())
    def test_festive_layers(self):
        self.assertNotEqual(tile('house',42,True,False,0,False).tobytes(),tile('house',42,True,False,0,True).tobytes())
    def test_canvas_clipping(self):
        im=Image.new('RGB',(6,6),(0,0,0));sprite=Image.new('RGB',(3,3),(22,44,66));c=n.Canvas(im);c.paste(sprite,(-1,4));out=c.finish();self.assertEqual(out.getpixel((0,5)),(22,44,66));self.assertEqual(out.getpixel((2,5)),(0,0,0))
    @unittest.skipUnless(n.cpp,'C++ native compiler unavailable')
    def test_cpp_lighting(self):
        im=Image.new('RGB',(20,20),(100,100,100));t=self.t.replace(hour=23);out=n.light(im,t,2,15,18,[(7,7,5)]);self.assertEqual(out.getpixel((19,19)),(100,100,100));self.assertLess(out.getpixel((0,2))[0],100);self.assertGreater(out.getpixel((7,7))[0],out.getpixel((0,2))[0])
    @unittest.skipUnless(n.rust,'Rust compiler unavailable')
    def test_rust_native(self):self.test_canvas_clipping()
    def test_frame(self):self.assertEqual(frame(self.w,self.t).size,(W,H))
if __name__=='__main__':unittest.main()
