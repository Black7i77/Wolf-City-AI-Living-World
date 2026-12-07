"""Gentle animated festive lights, separate from static city tiles."""
import math
from functools import lru_cache
from PIL import Image, ImageChops
COLORS=((255,70,100),(255,211,65),(60,220,255),(192,110,255),(110,255,125),(255,245,200))
TREE_BULBS=((-2,-24),(2,-20),(-5,-15),(5,-13),(-9,-8),(0,-8),(9,-6),(-12,-1),(0,0),(12,1))
def festive_date(t):return t.month==12 and 1<=t.day<=25
@lru_cache(maxsize=16)
def anchors(kind):
    out=[]
    def roof(x,y,w):
        for i,xx in enumerate(range(x+2,x+w-1,4)):out.append((xx,y+max(5,min(13,w//4))+1,i%6,False))
    def tree(x,y):
        out.extend((x+dx,y+dy,i%6,False) for i,(dx,dy) in enumerate(TREE_BULBS));out.append((x,y-33,1,True))
    if kind=='house':
        for x,y in ((13,21),(82,21),(13,91),(82,91)):roof(x,y,39);tree(x+33,y+38)
    elif kind=='park':tree(72,90)
    elif kind=='church':roof(44,56,57);tree(72,134)
    elif kind=='tower':roof(15,17,43);roof(77,30,43)
    elif kind in ('office','shop'):
        for x,y in ((14,15),(82,15),(14,89),(82,89)):roof(x,y,43)
    return tuple(out)
def points(kind,seed,xx,yy,size,anim,night,steady=False):
    if size<24:return []
    z=size/192;out=[]
    for i,(x,y,c,star) in enumerate(anchors(kind)):
        pulse=.78 if steady else .65+.35*math.sin(anim*1.7+(seed%97)*.17+i*1.8)
        strength=round((32+80*pulse if night else 16+40*pulse)/8)*8
        out.append((xx+round(x*z),yy+round(y*z),max(2,min(12,round(z*(9 if star else 4)))),*COLORS[c],strength))
    return out
@lru_cache(maxsize=512)
def patch(r,red,green,blue,s):
    im=Image.new('RGB',(2*r+1,2*r+1));im.putdata([tuple(c*s*max(0,r*r-x*x-y*y)//(255*r*r) for c in (red,green,blue)) for y in range(-r,r+1) for x in range(-r,r+1)]);return im

def fallback(im,top,right,bottom,bulbs):
    for x,y,r,red,green,blue,s in bulbs:
        l,u,e,b=max(0,x-r),max(top,y-r),min(right,x+r+1),min(bottom,y+r+1)
        if l>=e or u>=b:continue
        glow=patch(r,red,green,blue,s).crop((l-x+r,u-y+r,e-x+r,b-y+r));im.paste(ImageChops.add(im.crop((l,u,e,b)),glow),(l,u))
    return im
