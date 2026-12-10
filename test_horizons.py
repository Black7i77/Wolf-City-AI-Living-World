from contextlib import closing
import unittest, tempfile, sqlite3
from pathlib import Path
from types import SimpleNamespace
from datetime import datetime
from PIL import Image, ImageFont
from civilization import begin_build, demand
from horizons import seed_save, extended_frame

class Fake:
    def __init__(self):
        self.blocks=[{'x':0,'y':0,'kind':'house'},{'x':1,'y':0,'kind':'shop'}];self.people=[0]*30;self.steps=0;self.events=[]
    def grid(self):return {(b['x'],b['y']):i for i,b in enumerate(self.blocks)}
    def add_block(self,x,y,kind,ready):self.blocks.append(dict(x=x,y=y,kind=kind,ready=ready))
    def log(self,s):self.events.append(s)
class Tests(unittest.TestCase):
    def test_growth(self):
        w=Fake();old=list(w.blocks);begin_build(w,100);self.assertEqual(w.blocks[:2],old);b=w.blocks[-1];self.assertEqual(b['ready'],160);self.assertIn('architecture',b);self.assertIn('decision',b);self.assertEqual(len(w.grid()),3);self.assertLessEqual(b['x'],3)
    def test_repeat(self):
        a,b=Fake(),Fake();begin_build(a,200);begin_build(b,200);self.assertEqual(a.blocks,b.blocks)
    def test_many(self):
        w=Fake()
        for i in range(200):begin_build(w,100+i*300);w.steps+=1
        self.assertEqual(len(w.grid()),202);self.assertTrue(all(b['x']<=3 for b in w.blocks))
    def test_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'a.db',Path(tmp)/'b.db'
            with closing(sqlite3.connect(a)) as db, db:db.execute('create table test(x)');db.execute('insert into test values (1)')
            self.assertTrue(seed_save(a,b));self.assertFalse(seed_save(a,b))
            with closing(sqlite3.connect(b)) as db, db:self.assertEqual(db.execute('select x from test').fetchone(),(1,))
    def test_panel(self):
        w=Fake();begin_build(w,100)
        def txt(d,x,y,s,c,size):d.text((x,y),s,fill=c,font=ImageFont.load_default(size=size))
        base=Image.new('RGB',(1440,900),'#345678')
        im=extended_frame(base,w,datetime(2026,12,10,12),SimpleNamespace(text=txt));self.assertEqual(im.size,(1920,900));self.assertEqual(im.getpixel((0,0)),base.getpixel((0,0)))
        self.assertEqual(extended_frame(base,w,datetime(2026,12,10,23),SimpleNamespace(text=txt)).size,(1920,900))
if __name__=='__main__':unittest.main()
