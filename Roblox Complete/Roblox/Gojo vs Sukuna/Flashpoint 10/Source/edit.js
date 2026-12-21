// Flashpoint 09 outputs 1536 frames at 24 fps and 870 at 30 fps.
// timeline(n) feeds the original shot clock below. Frames count from zero.
// The existing physics runs on its source clock. The straight crane move
// and the dome size now use the delivery clock, independent of debris speed.
export function sourceFrame(frame){
 if(frame<=1608)return frame
 if(frame<1644){
  const t=frame-1608
  const easeTime=s=>6*((s/6)**3-.5*(s/6)**4)
  const extra=t<=6?easeTime(t):t>=30?30-easeTime(36-t):t-3
  return frame+3*extra
 }
 if(frame<1711.5)return frame+90
 if(frame<1746){
  // Reach the coloured whirlpool at 70.4s. Carry rotation smoothly to the
  // original shockwave without bringing the discarded whiteout back.
  const t=frame-1716
  return 1865+t*(8/30+11*t/900)
 }
 return frame+138
}
// Hard hits stay aligned to the mix, independent of the physics time warp.
export const lensClock=frame=>frame
// The last pink-star framing and first clear spiral share the same centre.
// Drive the physical camera continuously from the oblique view to overhead.
export function whip(frame,e,orbit){
 if(frame>=1711.5&&frame<1746)e.white=0
 if(frame<1707||frame>1716)return
 const t=(frame-1707)/9,s=t*t*(3-2*t),speed=4*t*(1-t)
 const aim=77-69.225*s,az=-60.253+16.514*s
 const pitch=32.4+55.27*s
 const distance=862.795-(862.795-399.52)*s-39*speed
 orbit(-12,aim,134,az,pitch,distance,57.67+5.11*s,-.232-4.092*s-8*speed)
 e.lockLens=true
 e.blur=.17+2.38*speed
 e.kick=.13+.18*speed
 e.flash=.06+1.67*speed**3+.48*s
 e.point=[-12,aim,134];e.tint=0xf42cff
 e.pan=.205*speed**2
 e.aura=.58+.33*s
 e.charge=.42+.274*s
 if(frame<1711.5)e.star=.249+.56*s
}

// Map only the bends in the new edit. The city, effects, faces and lens all
// sample the same source instant. Smoothstep velocity ramps match 1:1 motion
// at both boundaries and integrate to the precise number of frames required.
function ramp(t,d,w){
 const rise=x=>w*((x/w)**3-.5*(x/w)**4)
 return (t<w?rise(t):t>d-w?d-w-rise(d-t):t-w/2)/(d-w)
}
// Give the reveal ten frames that used to be spent above the towers.
// Match position and velocity at both joins. Keep the whip at full rate.
export function timeline(n){
 if(n>621&&n<704){
   const gain=n<662?ramp(n-621,41,4):n<677?1:1-ramp(n-677,27,6)
   n+=10*gain
 }
 if(n<=168)return n
 if(n<206)return n+34*ramp(n-168,38,4)
 if(n<=213)return n+34
 if(n<312)return n+34*(1-ramp(n-213,99,10))
 if(n<=613)return n
 if(n<672)return n+48*ramp(n-613,59,6)
 return n+48
}
export function glide(n){
 if(!(n>=168&&n<206||n>213&&n<312||n>613&&n<662))return null
 const width=n<206?.46:n<312?.41:.53
 const a=n===168?0:-.5*width
 return [0,1,2,3,4].map(i=>({time:timeline(n+a+(.5*width-a)*i/4),
        center:i===(n===168?0:2),weight:[.13,.22,.30,.22,.13][i],first:i===0,last:i===4}))
}
