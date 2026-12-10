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
    if size < 24:
        return []

    z = size / 192
    out = []

    for i,(x,y,c,star) in enumerate(anchors(kind)):

        if size < 48 and not star and i % 3:
            continue

        phase = anim * 2.4 + seed * 0.17 + i * 1.8

        pulse = 0.78 if steady else (
            0.5 + 0.5 * math.sin(phase)
        )

        flash = pulse ** 5

        px = xx + round(x*z)
        py = yy + round(y*z)

        radius = max(2, min(12, round(
            z * (18 if star else 7)
        )))

        strength = int(
            65 + 150*pulse if night
            else 20 + 65*pulse
        )

        out.append((
            px,py,radius,
            *COLORS[c],strength
        ))

        if star or (size >= 48 and i % 11 == 0):

            reach = max(3, min(14, round(
                z * (22 if star else 10)
            )))

            power = int(
                30 + 220*flash if night
                else 10 + 65*flash
            )

            for dx,dy in (
                (0,0),
                (-reach,0),
                (reach,0),
                (0,-reach),
                (0,reach)
            ):
                out.append((
                    px+dx,py+dy,2,
                    255,245,190,power
                ))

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
