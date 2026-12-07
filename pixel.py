"""Original layered pixel art, rendered from the actual simulation at every frame."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import random, math, textwrap
from world import festival
from social import personality
from native_engine import Canvas,light,status,festive_glow
from festive import festive_date, points as bulb_points, TREE_BULBS, COLORS as BULB_COLORS
from inspector import profile
W,H=1440,900; MAP_W=1130; MAP_H=848; TOP=60; R=192
COLORS=['#ec5570','#ffd35a','#36d3d7','#ad7df1','#f88fb9','#a8e663','#f4f3dc','#ff8b45']
@lru_cache(maxsize=16)
def font(size):
    try:return ImageFont.load_default(size=size)
    except TypeError:return ImageFont.load_default()
def text(d,x,y,s,c='#d5e9ee',size=16):d.text((x,y),str(s),font=font(size),fill=c)
def shade(c,k):
    c=c.lstrip('#');return tuple(max(0,min(255,int(int(c[i:i+2],16)*k))) for i in (0,2,4))
def rect(d,x,y,w,h,c,outline=None):d.rectangle((x,y,x+w-1,y+h-1),fill=c,outline=outline)
def tree(d,x,y,r,snow=False,pink=False,pine=False):
    # Canopies built from overlapping pixel clusters, with directional highlights.
    pal=('#214f49','#2b7750','#479b50','#85c652','#c0df74')
    if pink:pal=('#75445f','#b34f84','#df719e','#ffa8c1','#ffe1c9')
    if snow:pal=('#2e6467','#52918d','#93b9ba','#d7eff0','#ffffff')
    d.ellipse((x-13,y-4,x+19,y+5),fill='#325b43' if not snow else '#a3c4ca')
    rect(d,x-2,y-11,5,15,'#704d38');rect(d,x-2,y-9,2,12,'#c18b57')
    if pine:
        for i in range(3):
            yy=y-35+i*10;ww=6+i*5;d.polygon([(x,yy),(x-ww,yy+16),(x+ww,yy+16)],fill=pal[1+i%2],outline=pal[0]);d.line((x,yy+2,x-ww+2,yy+14),fill=pal[3],width=2)
    else:
        for dx,dy,ww,hh in [(-12,-21,22,22),(0,-27,22,26),(-8,-34,21,22),(8,-19,15,20),(-16,-13,21,15)]:
            d.ellipse((x+dx,y+dy,x+dx+ww,y+dy+hh),fill=pal[r.randrange(1,4)],outline=pal[0])
        for _ in range(38):
            xx=x+r.randint(-10,12); yy=y+r.randint(-27,-7);rect(d,xx,yy,r.randint(1,3),2,pal[r.randrange(2,5)])

def ground(d,r,snow):
    for _ in range(1200):
        x,y=r.randrange(R),r.randrange(R);rect(d,x,y,r.choice([1,1,2,3]),1,r.choice(['#69a352','#7dbb5c','#8dc664','#4e914b'] if not snow else ['#c2dbe2','#f5ffff','#dbeef3']))

def structure(d,x,y,w,h,kind,r,night,snow,festive=False):
    """Small 3/4-perspective sprite; each facade has its own architectural detail."""
    roof,wall,side=r.choice([('#d76a51','#ffd3a0','#be896e'),('#3c86bb','#b6dce3','#678fa7'),('#a06dbb','#f2d5c4','#a48aa7'),('#369587','#e3e9b5','#83a997'),('#d99e45','#f6dfa0','#b28c57')])
    depth=max(5,min(13,w//4)); base=y+h
    d.polygon([(x+5,base+5),(x+w+depth+9,base+5),(x+w+depth+9,y+depth),(x+w,y+1)],fill='#396b51' if not snow else '#9dbbc9')
    rect(d,x,y+depth,w,h-depth,wall,'#373e57')
    d.polygon([(x+w-1,y+depth),(x+w+depth,y+1),(x+w+depth,base-depth),(x+w-1,base-1)],fill=side,outline='#39465d')
    if kind in ('tower','office','shop'):
        d.polygon([(x,y+depth),(x+depth,y),(x+w+depth,y),(x+w-1,y+depth)],fill=roof,outline='#34485b')
        d.line((x+depth+1,y+2,x+w+depth-2,y+2),fill='#d4f1e6',width=2)
        rect(d,x+w-9,y+3,9,5,'#b3d6d7','#4c657c')
        if kind=='tower':
            rect(d,x+w//2,y-5,3,9,'#dbe4e5');rect(d,x+w//2-3,y-5,9,2,'#ff7398')
        if snow:
            d.polygon([(x+depth,y+1),(x+w+depth-1,y+1),(x+w-3,y+depth-2),(x+3,y+depth-2)],fill='#e4f1f6',outline='#f7ffff')
            d.line((x+depth,y,x+w+depth,y),fill='#ffffff',width=2)
    else:
        d.polygon([(x-3,y+depth+1),(x+w//2,y-6),(x+w+3,y+depth+1)],fill=roof,outline='#494456')
        d.polygon([(x+w//2,y-6),(x+w//2+depth,y-6-depth),(x+w+depth+3,y+1),(x+w+3,y+depth+1)],fill=shade(roof,.75),outline='#494456')
        for j in range(3,depth+6,3):
            half=int(w/2*(j+1)/(depth+6));d.line((x+w//2-half,y-6+j,x+w//2+half,y-6+j),fill=shade(roof,.80))
        if snow:
            d.polygon([(x+1,y+depth-1),(x+w//2,y-5),(x+w-1,y+depth-1),(x+w-6,y+depth-3),(x+w//2,y-1),(x+6,y+depth-3)],fill='#eaf6fa')
            d.polygon([(x+w//2+depth,y-5-depth),(x+w//2,y-5),(x+w+2,y+depth),(x+w+depth+2,y+1)],fill='#c4dbe4',outline='#eaf6fa')
            d.line((x-2,y+depth,x+w//2,y-6,x+w+3,y+depth),fill='#fff',width=2)
    winstep=9 if w<45 else 11
    for yy in range(y+depth+4,base-8,10):
        for xx in range(x+4,x+w-4,winstep):
            rect(d,xx-1,yy-1,7,8,'#4b5368');lit=night and r.random()<.78
            rect(d,xx,yy,5,6,r.choice(['#ffce70','#fff0aa','#ffad70']) if lit else r.choice(['#3974a0','#4a93b5','#77c6d4']));rect(d,xx,yy,2,5,'#fce5a3' if lit else '#a6e3e7')
        if kind in ('tower','office'):d.line((x+1,yy+8,x+w-2,yy+8),fill=shade(wall,.85))
    rect(d,x+w//2-3,base-10,7,10,'#614b57','#393d50');rect(d,x+w//2+2,base-5,1,2,'#ffd66d')
    if kind=='shop':
        rect(d,x-1,base-16,w+2,5,'#f8e7c8','#764e6e')
        for xx in range(x,x+w,6):rect(d,xx,base-16,3,5,roof)
        rect(d,x+2,base-23,w-4,5,r.choice(COLORS));rect(d,x+5,base-21,w-10,1,'#fff3c4')
    if kind=='tower':
        rect(d,x+3,y+depth+5,w-6,6,r.choice(['#b85df3','#19d0dc','#f74c94']));rect(d,x+6,y+depth+7,w-12,1,'#f7f7e6')
    if kind=='church':
        cx=x+w//2;rect(d,cx-7,y-22,14,24,wall,'#5d5764');d.polygon([(cx-10,y-22),(cx,y-40),(cx+10,y-22)],fill=roof,outline='#494456');d.line((cx,y-46,cx,y-37),fill='#ffe297',width=2);d.line((cx-4,y-43,cx+4,y-43),fill='#ffe297');rect(d,cx-2,y-18,5,7,'#5888a5')
    if festive:
        for j,xx in enumerate(range(x+2,x+w-1,4)):
            c=BULB_COLORS[j%len(BULB_COLORS)];rect(d,xx,y+depth,2,3,c)
            if night:rect(d,xx,y+depth+1,1,1,'#fff6d0')
        cx=x+w//2;d.ellipse((cx-3,base-15,cx+3,base-9),outline='#2b8250',width=2);rect(d,cx-1,base-10,3,2,'#e94d56')
        if kind=='house':
            rect(d,x+2,base-5,5,5,'#e44f69');rect(d,x+4,base-5,1,5,'#ffe46b');rect(d,x+2,base-3,5,1,'#ffe46b')

def flowerbed(d,r,x,y,w,h,snow):
    rect(d,x,y,w,h,'#436e4d' if not snow else '#a8c8cf','#d5c7a5')
    for _ in range(w*h//13):rect(d,r.randrange(x+1,x+w-1),r.randrange(y+1,y+h-1),2,2,r.choice(['#ffcb64','#ed83a8','#f5e1d0','#83ce67']))

def christmas_tree(d,x,y,r):
    rect(d,x-2,y-3,5,9,'#885c40')
    for j in range(3):
        yy=y-30+j*9;ww=6+j*5
        d.polygon([(x,yy),(x-ww,yy+15),(x+ww,yy+15)],fill=('#287550','#246448','#175440')[j],outline='#153b3a')
        d.line((x,yy+2,x-ww+2,yy+13),fill='#79b77c',width=2)
        d.line((x-ww+3,yy+12,x,yy+15,x+ww-3,yy+12),fill='#e5bd66',width=1)
    for i,(dx,dy) in enumerate(TREE_BULBS):rect(d,x+dx,y+dy,2,2,BULB_COLORS[i%len(BULB_COLORS)])
    d.polygon([(x,y-38),(x+2,y-34),(x+6,y-34),(x+3,y-31),(x+4,y-27),(x,y-30),(x-4,y-27),(x-3,y-31),(x-6,y-34),(x-2,y-34)],fill='#ffdc63',outline='#fff0ad')
    for dx,col in [(-9,'#e05870'),(5,'#67becd')]:
        rect(d,x+dx,y+3,6,5,col);rect(d,x+dx+2,y+3,1,5,'#ffe59c')

@lru_cache(maxsize=384)
def tile(kind,seed,night,snow,stage=0,festive=False):
    r=random.Random(seed);im=Image.new('RGB',(R,R),'#79b65d' if not snow else '#dbeaf0');d=ImageDraw.Draw(im);ground(d,r,snow)
    # 96 logical units, 192 artist pixels. Street centers remain at logical 85.
    rect(d,0,146,192,46,'#cebfaa' if not snow else '#e1e9ea');rect(d,146,0,46,192,'#cebfaa' if not snow else '#e1e9ea')
    rect(d,0,156,192,30,'#414b60');rect(d,156,0,30,192,'#414b60')
    for i in range(0,146,23):rect(d,i,169,12,2,'#f3ca75');rect(d,169,i,2,12,'#f3ca75')
    for i in range(158,185,5):rect(d,i,148,2,6,'#f8edd7');rect(d,148,i,6,2,'#f8edd7')
    for i in range(4,145,14):rect(d,i,151,11,1,'#a89991');rect(d,151,i,1,11,'#a89991')
    rect(d,6,6,134,134,'#97b86e' if not snow else '#d7e5e8','#69995e')
    if kind=='construction':
        rect(d,8,8,132,132,'#d2a46e','#936b4e');
        for i in range(28):rect(d,r.randrange(12,132),r.randrange(12,132),r.randint(2,6),2,'#ad8054')
        rect(d,38,35,81,82,'#969996','#e9dfc7')
        for xx in (39,64,89,116):rect(d,xx,35,4,82,'#d8d4c4')
        for yy in range(40,118,20):rect(d,38,yy,81,3,'#e3dcc2')
        if stage>=1:rect(d,41,42,74,35,'#b3b6b6','#5b646f')
        if stage>=2:rect(d,41,45,74,29,'#c0a9a0','#d9d9c9')
        rect(d,16,15,8,117,'#f7c447','#82583b');rect(d,10,14,122,6,'#ffd85d','#956238');d.line((108,20,108,65),fill='#4e4e4b',width=2);rect(d,103,64,10,6,'#f4b14a')
        for xx in range(10,139,12):rect(d,xx,134,7,4,'#f8d368')
    elif kind=='park':
        rect(d,12,12,124,124,'#6bb75c' if not snow else '#c8dce5','#458952');rect(d,64,13,13,124,'#e7cdb1');rect(d,13,64,124,13,'#e7cdb1')
        if festive:
            d.ellipse((33,32,112,112),fill="#d9c2a1",outline="#b2936c",width=2);d.ellipse((40,39,105,105),outline="#eedec0",width=2)
            for px,py in [(43,48),(94,48),(44,96),(94,96)]:rect(d,px,py,6,5,"#b14c59");rect(d,px+2,py,1,5,"#ffe69a")
        elif seed%3==0:
            d.ellipse((35,31,111,109),fill='#deca9f',outline='#538c78',width=2);d.ellipse((40,36,106,104),fill='#168fae',outline='#79e1dc',width=2);d.ellipse((48,44,99,96),fill='#2cbbc8');rect(d,71,53,3,24,'#f4fcdd');d.ellipse((60,73,84,80),outline='#d1fbef')
        elif seed%3==1:
            rect(d,40,38,65,65,'#d9bd91','#b49f83')
            for px,py in [(43,41),(79,41),(43,77),(79,77)]:flowerbed(d,r,px,py,23,23,snow)
            rect(d,67,65,12,12,'#4bb3c7','#e2f0da');rect(d,70,68,6,6,'#d1f7ef')
        else:
            d.ellipse((30,27,115,112),fill='#d2b693',outline='#a68e78',width=2)
            d.polygon([(45,63),(73,39),(101,63)],fill='#65a4bd',outline='#3e617c');rect(d,48,63,50,6,'#e9d2ad','#806d6a')
            for xx in (49,62,83,95):rect(d,xx,68,3,24,'#d9e2d8')
            rect(d,45,92,56,5,'#a68e7c')
        for x,y in [(19,38),(118,40),(19,132),(118,132)]:tree(d,x,y,r,snow,pink=not snow and r.random()<.65)
        for x in (40,90):flowerbed(d,r,x,115,15,13,snow)
        if festive:christmas_tree(d,72,90,r)
    elif kind=='house':
        # Multiple independent facades, gardens, paths and cherry trees.
        rect(d,67,8,9,132,'#d3c4a8');rect(d,8,70,132,9,'#d3c4a8')
        for x,y in [(13,21),(82,21),(13,91),(82,91)]:
            rect(d,x-3,y+28,56,15,'#8bad63' if not snow else '#c2d9e0','#b2b58a');structure(d,x,y,39,39,'house',r,night,snow,festive)
            flowerbed(d,r,x+1,y+41,22,7,snow);
            for fx in range(x-2,x+35,5):rect(d,fx,y+37,2,4,'#f7e9c6')
            tree(d,x+44,y+44,r,snow,pink=r.random()<.33)
            if festive:christmas_tree(d,x+33,y+38,r)
    elif kind=='church':
        rect(d,27,29,94,103,'#c9bea8','#ad9983');structure(d,44,56,57,62,'church',r,night,snow,festive)
        for x,y in [(17,52),(128,52),(18,133),(128,133)]:tree(d,x,y,r,snow,pink=True)
        if festive:christmas_tree(d,72,134,r)
    else:
        rect(d,10,10,130,130,'#bcb8aa' if not snow else '#d2e1e6','#738c91')
        rect(d,10,79,130,7,'#e6d0ad')
        if kind=='tower':
            structure(d,15,17,43,111,'tower',r,night,snow,festive);structure(d,77,30,43,97,'tower',r,night,snow,festive)
            flowerbed(d,r,12,131,118,8,snow)
        else:
            for x,y in [(14,15),(82,15),(14,89),(82,89)]:structure(d,x,y,43,48 if kind=='office' else 40,kind,r,night,snow,festive)
            tree(d,72,140,r,snow,pink=True)
    # Street furniture, crossings and lit lamps.
    for x,y in [(10,148),(143,50),(143,143)]:
        rect(d,x,y-7,2,8,'#526676');rect(d,x-2,y-9,6,3,'#ffe69b' if night else '#f4f0d3')
    if night:
        im=Image.blend(im,Image.new('RGB',im.size,'#131b49'),.32)
        d=ImageDraw.Draw(im)
        for x,y in [(10,148),(143,50),(143,143)]:rect(d,x-2,y-9,6,3,'#fff0a0')
    return im

@lru_cache(maxsize=160)
def terrain(gx,gy,night,snow):
    r=random.Random(500001+gx*7919+gy*104729);im=Image.new('RGB',(R,R),'#6ca954' if not snow else '#d6e8ef');d=ImageDraw.Draw(im);ground(d,r,snow)
    for _ in range(14):tree(d,r.randint(15,175),r.randint(34,184),r,snow,pink=r.random()<.14,pine=r.random()<.45)
    if night:im=Image.blend(im,Image.new('RGB',im.size,'#162246'),.36)
    return im
@lru_cache(maxsize=512)
def scaled_tile(kind,seed,night,snow,stage,size,festive=False):return tile(kind,seed,night,snow,stage,festive).resize((size,size),Image.Resampling.NEAREST)
@lru_cache(maxsize=384)
def scaled_terrain(x,y,night,snow,size):return terrain(x,y,night,snow).resize((size,size),Image.Resampling.NEAREST)
def fit_camera(world):
    xs=[b['x'] for b in world.blocks];ys=[b['y'] for b in world.blocks];left=(min(xs)-1)*96;right=(max(xs)+3)*96;top=(min(ys)-1)*96;bottom=(max(ys)+2)*96
    size=max(1,min(144,int(min(MAP_W/(right-left),(MAP_H-TOP)/(bottom-top))*96)))
    return ((left+right)/2,(top+bottom)/2,size)
def screen_point(x,y,camera):
    cx,cy,size=camera;z=size/96;return round((x-cx)*z+MAP_W/2),round((y-cy)*z+(TOP+MAP_H)/2)
def world_point(x,y,camera):
    cx,cy,size=camera;z=size/96;return (x-MAP_W/2)/z+cx,(y-(TOP+MAP_H)/2)/z+cy

def panel(d,x,y,w,h,title):
    d.rounded_rectangle((x,y,x+w,y+h),radius=8,fill='#102438',outline='#416681',width=2);rect(d,x+2,y+2,w-3,28,'#20445c');text(d,x+11,y+5,title,'#ffda88',15)
def badge(d,x,y,s):
    width=int(d.textlength(s,font=font(14)))+18
    d.rounded_rectangle((x-width//2,y,x+width//2,y+23),radius=5,fill='#173645',outline='#c4d3ae');text(d,x-width//2+9,y+3,s,'#fff4d6',14)

def frame(world,t,camera=None,anim=0,selected=None,traffic=None,steady_lights=False):
    snow=festival(t)=='Christmas Day';festive=festive_date(t);night=t.hour>=19 or t.hour<6;camera=camera or fit_camera(world);cx,cy,size=camera;z=size/96
    im=Image.new('RGB',(W,H),'#102339');d=ImageDraw.Draw(im)
    left,top=world_point(0,TOP,camera);right,bottom=world_point(MAP_W,MAP_H,camera);x0=math.floor(left/96);x1=math.floor(right/96);y0=math.floor(top/96);y1=math.floor(bottom/96);grid=world.grid()
    d.rectangle((0,TOP,MAP_W,MAP_H),fill='#086c98' if not night else '#133d72');shore,_=screen_point(384,0,camera)
    if shore>0:d.rectangle((0,TOP,min(MAP_W,shore+max(3,round(15*z))),MAP_H),fill='#d9c790' if not snow else '#c4dce5')
    if size<12 and shore>0:d.rectangle((0,TOP,min(shore-1,MAP_W),MAP_H),fill='#6d9b63')
    coords=((gx,gy) for gy in range(y0,y1+1) for gx in range(x0,min(3,x1)+1)) if size>=12 else ((gx,gy) for gx,gy in grid if x0<=gx<=x1 and y0<=gy<=y1)
    canvas=Canvas(im) if size>=12 else None
    lights=[];festive_points=[]
    for gx,gy in coords:
        xx,yy=screen_point(gx*96,gy*96,camera);idx=grid.get((gx,gy))
        if idx is None:canvas.paste(scaled_terrain(gx,gy,night,snow,size),(xx,yy));continue
        b=world.blocks[idx];kind='construction' if 'ready' in b else b['kind'];stage=max(0,min(2,int((60-(b.get('ready',world.last)-world.last))/20))) if kind=='construction' else 0
        if size>=12:
            canvas.paste(scaled_tile(kind,b['seed'],night,snow,stage,size,festive),(xx,yy))
            if festive:
                festive_points.extend(bulb_points(kind,b["seed"],xx,yy,size,anim,night,steady_lights))
            if night and kind!='construction':
                for lx,ly in ((10,148),(143,50),(143,143)):
                    lights.append((xx+round(lx*size/R),yy+round(ly*size/R),max(3,round(size*.13))))
        else:rect(d,xx,yy,size,size,{'house':'#ec9b81','office':'#66b3c9','tower':'#9a8cdb','shop':'#e4bc62','park':'#69b96b','church':'#e8d5a6','construction':'#ffca65'}[kind])
    if canvas:im=canvas.finish()
    d=ImageDraw.Draw(im)
    # Bright shallows, surf and moving wave highlights.
    if shore<MAP_W:
        a=max(0,shore+int(14*z));b=min(MAP_W,a+max(3,int(23*z)))
        if b>a:rect(d,a,TOP,b-a,MAP_H-TOP,'#31b8c2' if not night else '#27708e')
        for i in range(140):
            r=random.Random(200+i);x=int(b+r.random()*max(0,MAP_W-b));y=TOP+int((r.randrange(MAP_H-TOP)+anim*2)%(MAP_H-TOP));rect(d,x,y,r.randint(2,12),1,'#4faeca' if not night else '#397da3')
        # Small waterfront piers tied to completed coastal blocks, with surf and lamps.
        if size>=28:
            for gy in (1,4,7):
                if (3,gy) not in grid:continue
                px,py=screen_point(384,gy*96+48,camera);length=max(10,round(60*z));width=max(4,round(12*z));
                if 0<=px<MAP_W and TOP+10<py<MAP_H-10:
                    rect(d,px,py+2,length,width,'#245d78');rect(d,px,py,length,width,'#b98b5c','#704b40')
                    for xx in range(px+3,px+length, max(2,round(4*z))):rect(d,xx,py+1,1,max(1,width-2),'#e2bf83')
                    rect(d,px+length-2,py-3,4,width+6,'#e5c69d');rect(d,px+length-1,py-4,2,2,'#fff0aa')
        for i in range(5):
            x,y=screen_point(440+80*i,(i-1)*155+math.sin(anim*.09+i)*50,camera)
            if shore<x<MAP_W and TOP<y<MAP_H:
                d.polygon([(x-9,y),(x+10,y),(x+5,y+5),(x-5,y+5)],fill='#ba7750');d.polygon([(x,y-17),(x,y-2),(x-8,y-2)],fill='#fff2cd');d.polygon([(x+2,y-15),(x+8,y-2),(x+2,y-2)],fill=COLORS[i]);d.line((x-12,y+7,x+12,y+7),fill='#68c9da')
    if traffic is None:
        from traffic import Traffic
        traffic=Traffic(world)
        for _ in range(100):traffic.update(world,.15)
    for car in traffic.cars:
        wx,wy,dx,dy=car.pose();x,y=screen_point(wx,wy,camera)
        if not(0<=x<MAP_W and TOP<=y<MAP_H) or size<16:continue
        l=max(4,round(12*z));w=max(2,round(5*z));a,b=(l,w) if dx else (w,l);x-=a//2;y-=b//2
        rect(d,x-1,y-1,a+2,b+2,'#263342');rect(d,x,y,a,b,COLORS[car.color]);rect(d,x+max(0,a//3),y+max(0,b//3),max(1,a//3),max(1,b//3),'#a6e5eb')
        if night:rect(d,x+(a-1 if dx>0 else 0),y+(b-1 if dy>0 else 0),2,2,'#fff0a3')
    visible=walking=0;activities={};selected_pos=None
    for p in world.people:
        wx,wy,activity,outside=world.location(p,t);activities[activity]=activities.get(activity,0)+1;visible+=int(outside);walking+=int(activity=='Walking');x,y=screen_point(wx,wy,camera)
        if outside and 0<=x<MAP_W and TOP<=y<MAP_H:
            if size>=18:
                h=max(4,round(8*z));w=max(2,round(4*z));rect(d,x-w//2,y-h,w,h,'#2e3851');rect(d,x-w//2,y-h+2,w,max(1,h-3),COLORS[p.color]);rect(d,x-w//2+1,y-h-1,max(1,w-1),2,'#ffd0a0')
            else:d.point((x,y),fill=COLORS[p.color])
            if p.id==selected:selected_pos=(x,y)
    im=light(im,t,TOP,MAP_W,MAP_H,lights)
    if festive_points:im=festive_glow(im,TOP,MAP_W,MAP_H,festive_points)
    d=ImageDraw.Draw(im)
    if snow:
        for i in range(380):
            r=random.Random(1234+i);x=int((r.randrange(MAP_W)+anim*(3+i%3))%MAP_W);y=TOP+int((r.randrange(MAP_H-TOP)+anim*(8+i%8))%(MAP_H-TOP));rect(d,x,y,1+i%2,1+i%2,'#ffffff')
    if selected is not None and selected_pos is None and 0<=selected<len(world.people):
        p=world.people[selected];wx,wy=world.door(p.home);x,y=screen_point(wx,wy,camera)
        if world.location(p,t)[2] in ("Sleeping","At home") and 0<=x<MAP_W and TOP<=y<MAP_H:selected_pos=(x,y)
    if selected_pos:
        x,y=selected_pos;d.ellipse((x-7,y-12,x+7,y+4),outline='#ffdf83',width=2)
    if 40<=size<=115:
        for gx,gy,name in [(-6,0,'PINE RIDGE'),(-6,4,'OLD HARBOUR'),(0,0,'EVERGREEN'),(0,4,'ROSEWOOD')]:
            x,y=screen_point(gx*96+45,gy*96+8,camera)
            if 90<x<MAP_W-90 and TOP+12<y<MAP_H-30:badge(d,x,y,name)
    # Genuine minimap of the current blocks, not a baked concept image.
    if size>=12:
        panel(d,12,MAP_H-123,176,111,'CITY MAP');xs=[b['x'] for b in world.blocks];ys=[b['y'] for b in world.blocks];xlo,ylo=min(xs),min(ys);ms=min(150/(max(xs)-xlo+1),65/(max(ys)-ylo+1));
        for block in world.blocks:
            x=24+int((block['x']-xlo)*ms);y=MAP_H-84+int((block['y']-ylo)*ms);rect(d,x,y,max(1,int(ms)-1),max(1,int(ms)-1),'#edb95b' if 'ready' in block else '#7bd998' if block['kind']=='park' else '#568fb4' if block['kind'] in ('office','tower') else '#d9859e')
    rect(d,0,0,W,TOP,'#10263d');rect(d,0,TOP-3,W,3,'#64c9ce');text(d,18,7,'WOLF CITY AI LIVING WORLD  /  EVERGREEN HARBOUR','#ffe3a0',26);text(d,20,37,'CHRISTMAS MAGIC  |  REAL-TIME CIVILISATION','#97dbe0',14)
    text(d,820,13,t.strftime('%a %d %b %Y   %H:%M:%S'),'#e1f4eb',20);text(d,820,37,festival(t) or ('NIGHT CITY' if night else 'DAY CITY'),'#ffd788',14)
    rect(d,MAP_W,TOP,W-MAP_W,MAP_H-TOP,'#0d1e30');x=MAP_W+12
    panel(d,x,TOP+12,286,207,'EVERGREEN HARBOUR  /  LIVE')
    lines=[f'Population     {len(world.people):,}',f'Outside {visible}   |   Walking {walking}',f'Completed blocks   {sum("ready" not in b for b in world.blocks)}',f'Active construction   {sum("ready" in b for b in world.blocks)}',f'Road vehicles   {len(traffic.cars)}',f'Completed trips   {sum(c.trips for c in traffic.cars)}',f'Next project   {max(0,int(world.next_growth-world.last))//60}m {max(0,int(world.next_growth-world.last))%60:02}s']
    for i,s in enumerate(lines):text(d,x+11,TOP+49+i*22,s,'#a8f0c6' if i==0 else '#d5e9ee',15)
    panel(d,x,TOP+231,286,143,'CITIZEN ACTIVITIES')
    sleeping=activities.get('Sleeping',0);text(d,x+12,TOP+267,f'Sleeping  |  {sleeping} of {len(world.people)}','#b7b9ff',15)
    for i,(name,n) in enumerate([(k,v) for k,v in sorted(activities.items(),key=lambda p:(-p[1],p[0])) if k!='Sleeping'][:4]):text(d,x+12,TOP+287+i*20,f'{name}  |  {n}',COLORS[i],14)
    panel(d,x,TOP+384,286,150,'CITY JOURNAL');yy=TOP+419
    for event in reversed(world.events[-2:]):
        for line in textwrap.wrap(event,32)[:2]:text(d,x+12,yy,line,size=14);yy+=17
        yy+=4
    life=getattr(world,'life_events',[])
    if life:
        text(d,x+12,TOP+504,'Life: '+textwrap.shorten(life[-1],width=34,placeholder='...'),'#ffcf9c',13)
    panel(d,x,TOP+544,286,192,'CITIZEN INSPECTOR')
    if selected is not None and 0<=selected<len(world.people):
        p=world.people[selected];info=profile(world,p,t)
        text(d,x+11,TOP+578,p.name+'  /  Age '+str(p.age),'#ffe0a0',16)
        text(d,x+11,TOP+601,info['activity']+'  |  Wake '+info['wake'],'#b7b9ff' if info['activity']=='Sleeping' else '#9ce4b7',15)
        text(d,x+11,TOP+623,info['job']+'  |  Friends '+str(info['friends']),size=14)
        text(d,x+11,TOP+645,info['traits'],size=14)
        text(d,x+11,TOP+667,info['relationship'],size=14)
        text(d,x+11,TOP+689,f'Birthday {p.birthday}  |  ${p.money}',size=14)
        text(d,x+11,TOP+712,'N/P: next / previous resident','#92bdcc',13)
    else:
        text(d,x+11,TOP+584,'Click a citizen or residential block.',size=14)
        text(d,x+11,TOP+608,'N/P browses all residents,',size=14)
        text(d,x+11,TOP+630,'including those asleep indoors.',size=14)
    text(d,x+10,TOP+748,'MERRY CHRISTMAS!' if snow else 'FESTIVE LIGHTS: '+('STEADY' if steady_lights else 'TWINKLING') if festive else 'THE CITY KEEPS GROWING','#ffd578',15)
    rect(d,0,MAP_H,W,H-MAP_H,'#10263d');rect(d,0,MAP_H,W,2,'#4f8ca6');text(d,14,MAP_H+7,'WASD / arrows  Pan     Wheel / +/-  Zoom     Home  Whole city     Click  Inspect     N/P  Citizens     L  Steady lights     F5  Save     Esc  Exit',size=16);text(d,14,MAP_H+29,f'Zoom {size/96:.0%}   |   {status()}  |  Personality AI  |  Christmas snow automatic','#9bd4db',14)
    return im
