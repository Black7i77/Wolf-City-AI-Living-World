// Wolf graphics core: clipped RGB tile compositing, no dependencies.
#[no_mangle]
pub unsafe extern "C" fn wolf_blit(dst:*mut u8, width:i32,height:i32, src:*const u8, sw:i32,sh:i32,x:i32,y:i32) -> i32 {
    if dst.is_null() || src.is_null() || width<=0 || height<=0 || sw<=0 || sh<=0 || width>16384 || height>16384 || sw>4096 || sh>4096 {return 0;}
    let l=0.max(x); let t=0.max(y); let r=width.min(x.saturating_add(sw)); let b=height.min(y.saturating_add(sh));
    if l>=r || t>=b {return 1;}
    for row in t..b {
        let a=((row as i64-y as i64)*sw as i64+l as i64-x as i64)*3;
        let d=(row as usize*width as usize+l as usize)*3;
        std::ptr::copy_nonoverlapping(src.add(a as usize),dst.add(d),((r-l)*3) as usize);
    }
    1
}
