// Street clock. The old orbit stopped on the cut to a Cartesian dolly,
// then doubled its angular speed when the aim changed from elbow to sky.
// One cubic B-spline moves around the planted body. Aim angles, lens and
// distance are independent so that racking far away never yanks the view.
const keys = [
 // Every ten frames from 2133. Azimuth around Sukuna, horizontal radius,
 // height, gaze yaw, upward pitch, vertical field, roll, target distance.
 [-59,   1.62, 1.07, -53.7, -4.2, 37,  -1.2, 1.48],
 [-55.1, 1.54,  .99, -50,    -.4, 37,  -1.1, 1.47],
 [-49,   1.56,  .85, -46,    4.7, 37.8, -.9, 1.52],
 [-39,   1.68,  .77, -39,    7.2, 41.6,-1.4, 1.65],
 [-24,   1.87,  .72, -24,    7.1, 49.2,-2.5, 1.82],
 [ -9,   2.05,  .62,  -4,    6,   56.5,-2.6, 2.04],
 [ 13,   1.90,  .54,  24,    8,   68,   -.3, 1.91],
 [ 44,   1.71,  .50,  57,   15.4, 78.5, 1.5, 2.02],
 [ 65,   1.63,  .48,  82,   32.2, 83.5, 1.4, 8.35],
 [ 68,   1.56,  .45,  84,   42.5, 82.6,  .4,10.69],
 [ 69,   1.43,  .40,  85.2, 48.7, 81.2, -.3,12.73],
 [ 68,   1.38,  .40,  85.4, 48.7, 81,   -.4,12.89],
 [ 66,   1.33,  .39,  84.3, 47,   80.7, -.2,12.46]
]
const rad=Math.PI/180
function ease(x){
 const t=Math.max(0,Math.min(1,x))
 return t*t*t*(10+t*(-15+6*t))
}
// The low haze cards used in ash.js can meet the cheek or wrist exactly
// edge-on. Thin only those wisps as they meet the actor's depth. Their
// unattenuated strength is supplied again by cloud() on each exposure.
function clearSightline(scene,cam,amount){
 const [x,y,z,tx,ty,tz]=cam,dx=tx-x,dy=ty-y,dz=tz-z
 const len=Math.hypot(dx,dy,dz)
 const radius=(.55*Math.abs(dx)+.65*Math.abs(dz)+1.05*Math.abs(dy))/len
 for(const o of scene.children){
   if(!o.visible||o.name!=='Street • rolling silicate dust'||
      o.scale.x!==3||o.scale.y!==1.14)continue
   const p=o.position
   const gap=Math.abs((p.x+48.44)*dx+(p.y-.52)*dy+(p.z-.31)*dz)/len
   o.material.uniforms.strength.value*=1-amount*ease((radius+.39-gap)/.45)
 }
}
export function smoothReveal(f,motion,e,scene){
 if(f<=2143 || f>=2240)return motion
 const u=(f-2143)/10,i=Math.floor(u),t=u-i,s=1-t
 const weights=[s*s*s,4+t*t*(3*t-6),4+s*s*(3*s-6),t*t*t]
 const [az,r,h,yaw,pitch,lens,roll,distance]=keys[0].map((_,j)=>
   weights.reduce((v,w,k)=>v+w*keys[i+k][j],0)/6)
 const x=-48.44+r*Math.sin(az*rad), z=.31-r*Math.cos(az*rad)
 const run=distance*Math.cos(pitch*rad)
 const path=[x,h,z,x-run*Math.sin(yaw*rad),h+distance*Math.sin(pitch*rad),
             z+run*Math.cos(yaw*rad),lens,roll]
 const blend=ease((f-2143)/11)*ease((2240-f)/12)
 // Carry the smirk through the wrap at 2172 and pick up Gojo by 2214.
 // A wider, lower shutter response replaces the momentary whip smear.
 if(f>=2173){
   e.pan=.095*Math.exp(-(((f-2199)/12)**2))*ease((f-2173)/7)*ease((2240-f)/11)
   // Move through focus in diopters. Match the actual gaze depth at
   // both joins, and land on the descending figure on the overtone.
   const near=distance+(1.69-distance)*ease((f-2173)/14)
   const far=15+(distance-15)*ease((f-2222)/18)
   const pull=ease((f-2193)/23)
   const sourceDepth=Math.hypot(...motion.slice(0,3).map((v,j)=>v-motion[j+3]))
   e.focus=sourceDepth+(1/((1-pull)/near+pull/far)-sourceDepth)*blend
 }
 const cam=motion.map((v,j)=>v+(path[j]-v)*blend)
 if(scene)clearSightline(scene,cam,ease((f-2143)/10)*ease((2240-f)/17))
 return cam
}
