#!/usr/bin/env python3
"""Wolf City v0.6 — install beside the original v0.5 main.py."""
import sys, sqlite3, textwrap
from pathlib import Path
from functools import lru_cache
from contextlib import closing
from PIL import Image, ImageDraw, ImageOps, ImageEnhance
from civilization import begin_build, demand

ROOT = Path(__file__).resolve().parent
ASSET = ROOT / 'assets' / 'horizons-4k.jpg'
SIDE = 480

def seed_save(source, dest):
    """Clone SQLite safely, never replace an existing destination."""
    if dest.exists() or not source.is_file():
        return False
    dest.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive file creation prevents overwriting a concurrent launch.
    with dest.open('xb'): pass
    try:
        with closing(sqlite3.connect(source.resolve().as_uri()+'?mode=ro',uri=True)) as src, closing(sqlite3.connect(dest)) as dst:
            src.backup(dst)
    except Exception:
        dest.unlink(missing_ok=True)
        raise
    return True

@lru_cache(maxsize=2)
def scenic(night):
    with Image.open(ASSET) as img:
        im=ImageOps.fit(img.convert('RGB'),(448,252),Image.Resampling.LANCZOS)
    if night:
        im=ImageEnhance.Brightness(im).enhance(.57)
        im=Image.blend(im,Image.new('RGB',im.size,'#142a56'),.21)
    return im

def extended_frame(base, world, t, pixel):
    w,h=base.size
    im=Image.new('RGB',(w+SIDE,h),'#091827');im.paste(base,(0,0))
    d=ImageDraw.Draw(im); x=w+16
    def tx(y,s,c='#d5e9ee',size=16):pixel.text(d,x+12,y,s,c,size)
    def panel(y,height,title):
        d.rounded_rectangle((x,y,x+447,y+height),radius=12,fill='#10263b',outline='#34556d',width=1)
        tx(y+10,title,'#8fe5e1',17)
    def wrap(y,s,width=45,max_lines=3):
        for line in textwrap.wrap(s,width)[:max_lines]:
            tx(y,line); y+=21
        return y
    night=t.hour<6 or t.hour>=19
    d.rectangle((w,0,w+3,h),fill='#62cbd1')
    tx(15,'WOLF CITY  /  NEURAL HORIZONS','#ffdfa0',22)
    tx(45,'v0.6  |  AUTONOMOUS DEVELOPMENT','#91b8c9',14)
    im.paste(scenic(night),(x,77));d=ImageDraw.Draw(im)
    tx(336,'COASTAL VISION  /  CONCEPT ART','#a2b9c9',13)
    panel(366,174,'CIVILIZATION INTELLIGENCE')
    p=demand(world)
    for i,(kind,label) in enumerate((('house','Housing'),('shop','Retail'),('office','Employment'),('park','Green space'))):
        y=408+i*29;v=max(0,min(1,p[kind]));tx(y,label,size=15)
        d.rounded_rectangle((x+160,y+4,x+355,y+13),radius=4,fill='#263d50')
        if v:d.rounded_rectangle((x+160,y+4,x+160+max(2,round(195*v)),y+13),radius=4,fill='#f4bd72' if v>.5 else '#58c7ac')
        pixel.text(d,x+370,y,f'{v*100:.0f}%','#d5e9ee',14)
    panel(552,190,'LATEST AI CONSTRUCTION DECISION')
    block=next((b for b in reversed(world.blocks) if 'architecture' in b),None)
    if block:
        tx(592,f"{block['kind'].upper()}   /   ({block['x']}, {block['y']})",'#ffdc92',20)
        tx(623,block['architecture'],'#9fe2c7',17)
        wrap(649,block['decision']);tx(703,'UNDER CONSTRUCTION' if 'ready' in block else 'COMPLETED','#8fe5e1',14)
    else:
        wrap(595,'The next growth cycle will choose a new building based on the city’s needs.')
    panel(754,99,'WORLD MEMORY')
    tx(796,f"{sum('architecture' in b for b in world.blocks):,} new AI development plans saved",size=15)
    tx(820,f"{len(world.people):,} residents  |  {len(world.blocks):,} total blocks",size=15)
    tx(868,'LOCAL SIMULATION  /  NO NETWORK REQUIRED','#7fa8bc',13)
    return im

def main():
    import main as app
    import world, pixel
    if not ASSET.is_file():raise SystemExit(f'Missing landscape: {ASSET}')
    old_frame=app.frame
    def frame(w,t,*args,**kwargs):
        return extended_frame(old_frame(w,t,*args,**kwargs),w,t,pixel)
    app.frame=frame
    app.W=pixel.W+SIDE
    world.World.begin_build=lambda self,at:begin_build(self,at,world.BUILD_SECONDS)
    original_mode='--preview' not in sys.argv and '--help' not in sys.argv and '-h' not in sys.argv
    explicit=any(a=='--save' or a.startswith('--save=') for a in sys.argv[1:])
    if not explicit:
        source=app.DATA/'evergreen-v04.sqlite3';dest=app.DATA/'evergreen-v06.sqlite3'
        if original_mode and seed_save(source,dest):print(f'Copied original city to {dest}')
        sys.argv.extend(['--save',str(dest)])
    app.main()

if __name__=='__main__':main()
