#!/usr/bin/env python3
"""Wolf AI Living World v0.5 — Christmas Magic / Evergreen Harbour."""
import argparse, os, time, math
from contextlib import closing
from datetime import datetime
from pathlib import Path
from world import World,load,save,utc_now,TZ
from traffic import Traffic
from inspector import select_citizen
from pixel import frame,fit_camera,screen_point,world_point,W,H,MAP_W,MAP_H,TOP

DATA=Path(os.environ.get('XDG_DATA_HOME',str(Path.home()/'.local/share')))/'wolf-living-world'
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--save',type=Path,default=DATA/'evergreen-v04.sqlite3')
    ap.add_argument('--preview',type=Path,help='Render a PNG without opening a window or altering saves')
    ap.add_argument('--date',help='Preview only: ISO local date/time (e.g. 2026-12-25T12:00:00)')
    ap.add_argument("--animation",type=float,default=0,help="Preview animation phase in seconds")
    ap.add_argument("--steady-lights",action="store_true",help="Keep Christmas lights steady")
    args=ap.parse_args()
    if args.date and not args.preview:ap.error('--date requires --preview')
    if args.preview:
        t=datetime.fromisoformat(args.date) if args.date else datetime.now(TZ)
        t=t.replace(tzinfo=TZ) if t.tzinfo is None else t.astimezone(TZ)
        w=World(t.timestamp()); frame(w,t,anim=args.animation,steady_lights=args.steady_lights).save(args.preview);return
    import pygame
    from native_engine import status
    print(status())
    pygame.init();screen=pygame.display.set_mode((1200,768),pygame.RESIZABLE);pygame.display.set_caption('Wolf AI Living World v0.5 — Christmas Magic / Evergreen Harbour')
    w=load(args.save);save(w,args.save);clock=pygame.time.Clock();camera=fit_camera(w);auto_fit=True;selected=None;steady_lights=args.steady_lights;running=True;last_save=start=time.monotonic();last_count=len(w.blocks);traffic=Traffic(w)
    def viewport():
        sw,sh=screen.get_size();scale=min(sw/W,sh/H);size=(max(1,int(W*scale)),max(1,int(H*scale)));return scale,size,((sw-size[0])//2,(sh-size[1])//2)
    def zoom(delta):
        nonlocal camera,auto_fit
        cx,cy,size=camera;new=max(1,min(256,round(size*(1.25 if delta>0 else .8))))
        if new==size:new=max(1,min(256,size+(1 if delta>0 else -1)))
        camera=(cx,cy,new);auto_fit=False
    try:
        while running:
            dt=min(clock.tick(20)/1000,.1);now=utc_now();t=datetime.fromtimestamp(now,TZ);w.advance(now);traffic.update(w,dt)
            if auto_fit and len(w.blocks)!=last_count:camera=fit_camera(w)
            last_count=len(w.blocks)
            for event in pygame.event.get():
                if event.type==pygame.QUIT:running=False
                elif event.type==pygame.KEYDOWN:
                    if event.key==pygame.K_ESCAPE:running=False
                    elif event.key==pygame.K_HOME:camera=fit_camera(w);auto_fit=True
                    elif event.key in (pygame.K_PLUS,pygame.K_EQUALS,pygame.K_KP_PLUS):zoom(1)
                    elif event.key in (pygame.K_MINUS,pygame.K_KP_MINUS):zoom(-1)
                    elif event.key==pygame.K_l:steady_lights=not steady_lights
                    elif event.key==pygame.K_n:selected=0 if selected is None else (selected+1)%len(w.people)
                    elif event.key==pygame.K_p:selected=len(w.people)-1 if selected is None else (selected-1)%len(w.people)
                    elif event.key==pygame.K_F5:save(w,args.save);last_save=time.monotonic()
                elif event.type==pygame.MOUSEWHEEL and event.y:zoom(event.y)
                elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                    scale,_,(offx,offy)=viewport();mx=(event.pos[0]-offx)/scale;my=(event.pos[1]-offy)/scale
                    if 0<=mx<MAP_W and TOP<=my<MAP_H:
                        selected=select_citizen(w,t,mx,my,camera,selected)
            keys=pygame.key.get_pressed();dx=int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT]);dy=int(keys[pygame.K_s] or keys[pygame.K_DOWN])-int(keys[pygame.K_w] or keys[pygame.K_UP]);cx,cy,size=camera
            if dx or dy:
                auto_fit=False;speed=250*96/size
                # Keep the camera near the world, but allow exploration beyond the edge.
                xs=[b['x'] for b in w.blocks];ys=[b['y'] for b in w.blocks]
                camera=(max((min(xs)-10)*96,min((max(xs)+10)*96,cx+dx*speed*dt)),max((min(ys)-10)*96,min((max(ys)+10)*96,cy+dy*speed*dt)),size)
            im=frame(w,t,camera,anim=time.monotonic()-start,selected=selected,traffic=traffic,steady_lights=steady_lights);surface=pygame.image.fromstring(im.tobytes(),im.size,'RGB');_,dims,offset=viewport();screen.fill((15,23,32));screen.blit(pygame.transform.scale(surface,dims),offset);pygame.display.flip()
            if time.monotonic()-last_save>=30:save(w,args.save);last_save=time.monotonic()
    finally:
        try:save(w,args.save)
        finally:pygame.quit()
if __name__=='__main__':main()
