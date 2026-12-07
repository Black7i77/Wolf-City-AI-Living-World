#include <algorithm>
#include <cmath>
#include <cstdint>
extern "C" int wolf_light(uint8_t* pixels,int w,int h,int top,int right,int bottom,int minute,const int32_t* lights,int n){
 if(!pixels||w<=0||h<=0||w>16384||h>16384||top<0||bottom>h||top>bottom||right<0||right>w||minute<0||minute>=1440||n<0||n>4096||(n&&!lights)) return 0;
 // Gentle dawn/dusk tint, and darker late-night ambience. UI outside the map is untouched.
 double hour=minute/60.0, sun=std::clamp(std::sin((hour-6)*3.141592653589793/13.0),0.0,1.0);
 if(hour<6||hour>19) sun=0;
 int rr=int(205+50*sun), gg=int(215+40*sun), bb=int(239+16*sun);
 for(int y=top;y<bottom;++y) for(int x=0;x<right;++x){auto p=pixels+(static_cast<size_t>(y)*w+x)*3;p[0]=p[0]*rr/255;p[1]=p[1]*gg/255;p[2]=p[2]*bb/255;}
 if(sun>.30) return 1;
 for(int i=0;i<n;++i){int cx=lights[3*i],cy=lights[3*i+1],r=std::clamp(lights[3*i+2],1,60);if(cx< -60||cx>right+60||cy<top-60||cy>bottom+60) continue;
 for(int y=std::max(top,cy-r);y<std::min(bottom,cy+r+1);++y) for(int x=std::max(0,cx-r);x<std::min(right,cx+r+1);++x){int d=(x-cx)*(x-cx)+(y-cy)*(y-cy);if(d>=r*r)continue;int a=int(36*(1-sun)*(r*r-d)/(r*r));auto p=pixels+(static_cast<size_t>(y)*w+x)*3;p[0]=std::min(255,p[0]+a);p[1]=std::min(255,p[1]+a*3/4);p[2]=std::min(255,p[2]+a/4);}}
 return 1;
}

extern "C" int wolf_festive(uint8_t* pixels,int w,int h,int top,int right,int bottom,const int32_t* lights,int n){
 if(!pixels||w<=0||h<=0||w>16384||h>16384||top<0||bottom>h||top>bottom||right<0||right>w||n<0||n>20000||(n&&!lights)) return 0;
 for(int i=0;i<n;++i){const auto p=lights+7*i;int cx=p[0],cy=p[1],r=std::clamp(p[2],1,16),s=std::clamp(p[6],0,255);
 if(cx< -16||cx>right+16||cy<top-16||cy>bottom+16)continue;
 for(int y=std::max(top,cy-r);y<std::min(bottom,cy+r+1);++y)for(int x=std::max(0,cx-r);x<std::min(right,cx+r+1);++x){int d=(x-cx)*(x-cx)+(y-cy)*(y-cy);if(d>=r*r)continue;auto q=pixels+(static_cast<size_t>(y)*w+x)*3;
 for(int c=0;c<3;++c){int color=std::clamp(p[3+c],0,255);q[c]=std::min(255,int(q[c])+color*s*(r*r-d)/(255*r*r));}}}return 1;
}
