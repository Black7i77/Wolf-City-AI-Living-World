"""Native rendering bridge. Both libraries have independent, visible fallbacks."""
import ctypes as C
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent/'native'
def open_lib(name):
    try:return C.CDLL(str(ROOT/name))
    except OSError:return None
rust=open_lib('libwolf_graphics.so'); cpp=open_lib('libwolf_lighting.so')
if rust:
    rust.wolf_blit.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_char_p,C.c_int,C.c_int,C.c_int,C.c_int];rust.wolf_blit.restype=C.c_int
if cpp:
    cpp.wolf_light.argtypes=[C.c_void_p]+[C.c_int]*6+[C.POINTER(C.c_int32),C.c_int];cpp.wolf_light.restype=C.c_int

def status():return ('Rust' if rust else 'Pillow')+' graphics / '+('C++' if cpp else 'Pillow')+' lighting'
class Canvas:
    def __init__(self,im):
        self.im=im;self.buf=bytearray(im.tobytes()) if rust else None
        if rust:self.ptr=(C.c_uint8*len(self.buf)).from_buffer(self.buf)
    def paste(self,tile,xy):
        if not rust:self.im.paste(tile,xy);return
        if not rust.wolf_blit(self.ptr,*self.im.size,tile.tobytes(),*tile.size,*xy):raise RuntimeError('Rust blit failed')
    def finish(self):return Image.frombytes('RGB',self.im.size,bytes(self.buf)) if rust else self.im

def light(im,t,top,right,bottom,points):
    if not cpp:
        # Existing Python artist sprites already include nighttime shading.
        return im
    buf=bytearray(im.tobytes());ptr=(C.c_uint8*len(buf)).from_buffer(buf)
    flat=[v for p in points[:4096] for v in p];arr=(C.c_int32*len(flat))(*flat)
    if not cpp.wolf_light(ptr,*im.size,top,right,bottom,t.hour*60+t.minute,arr,len(flat)//3):raise RuntimeError('C++ lighting failed')
    return Image.frombytes('RGB',im.size,bytes(buf))

festive_native=getattr(cpp,'wolf_festive',None) if cpp else None
if festive_native:
    festive_native.argtypes=[C.c_void_p]+[C.c_int]*5+[C.POINTER(C.c_int32),C.c_int];festive_native.restype=C.c_int

def festive_glow(im,top,right,bottom,points):
    points=points[:20000]
    if not points:return im
    if not festive_native:
        from festive import fallback
        return fallback(im,top,right,bottom,points)
    buf=bytearray(im.tobytes());ptr=(C.c_uint8*len(buf)).from_buffer(buf)
    flat=[v for p in points for v in p];arr=(C.c_int32*len(flat))(*flat)
    if not festive_native(ptr,*im.size,top,right,bottom,arr,len(points)):raise RuntimeError('C++ festive lighting failed')
    return Image.frombytes('RGB',im.size,bytes(buf))
