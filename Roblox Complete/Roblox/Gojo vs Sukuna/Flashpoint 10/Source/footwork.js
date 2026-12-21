import {poses} from './actors.js'

// One contact clock, including the seam between the last tread and the deck.
// Distances are metres in the terrace frame. Both actors use their original limbs.
const {sin,cos,PI,abs,sign,sqrt}=Math, rad=PI/180
const mix=(a,b,t)=>a+(b-a)*t
function ease(a,b,x){
 const t=Math.min(1,Math.max(0,(x-a)/(b-a)))
 return t*t*(3-2*t)
}
function route(id,lag,lane,xEnd,zEnd,steps,look){
 const end=21+steps,weights=Array.from({length:steps},(_,j)=>
  j===0?.67:j===1?.91:j===steps-1?.56:j===steps-2?.92:1)
 const total=weights.reduce((a,b)=>a+b)
 let marks=[-7.78]
 for(let w of weights)marks.push(marks[marks.length-1]+w*(zEnd+7.78)/total)
 function center(i){
  const j=Math.min(steps,i-21)
  return {
   x:mix(lane,xEnd,ease(.9,steps-1,j)),
   y:-3.78+.18*Math.max(0,Math.min(21,i)),
   z:i<=21?-15.34+.36*i:marks[j]
  }
 }
 function contact(i){
  let p=center(i),a=center(i-1),b=center(i+1)
  // Preserve the same orientation for the entire plant, even through the turn.
  p.yaw=i>=end?look*rad:Math.atan2(b.x-a.x,b.z-a.z)
  return p
 }
 return {id,lag,end,look,contact,xEnd,zEnd}
}
const lead=route('h',0,-.5,0,2.78,14,0)
const follow=route('Ijichi',29,.95,-1,1.04,12,3)

function step({at,f},{id,lag,end,look,contact,xEnd,zEnd}){
 const tick=(f-lag-24)/12,i=Math.floor(tick),t=tick-i
 if(tick>=end+1.75){
  const a=at(id,[xEnd,0,zEnd],look,'stand')
  a.rl.position.set(-.5,0,0);a.ll.position.set(.5,0,0)
  return
 }
 const pre=contact(i-1),plant=contact(i),post=contact(i+1)
 const side=i%2===0?-1:1,phase=PI*tick
 const weight=1-ease(end-.35,end+1.25,tick),settle=ease(end+.62,end+1.75,tick)
 const stairs=ease(-1,1.5,tick)*(1-ease(20.5,22.5,tick))
 const deck=1-stairs, swing=i>end?0:sin(t*PI)
 // Pass smoothly through double support, easing into the final half stride.
 const before=contact(i-2),after=contact(i+2)
 function body(key){
  const a=(pre[key]+plant[key])*.5,b=(plant[key]+post[key])*.5
  const v=i>end?0:(plant[key]+post[key]-before[key]-pre[key])*.25
  const w=i>=end?0:(post[key]+after[key]-pre[key]-plant[key])*.25
  return mix(a,b,ease(0,1,t))+t*(1-t)*(v*(1-t)-w*t)
 }
 const yaw=body('yaw'),rock=sin(phase)*weight
 const x=body('x')-.021*rock
 const z=body('z')
 const y=plant.y-(plant.y-pre.y)*.53*(1-ease(0,.48,t))+
   (post.y-plant.y)*.47*ease(.52,1,t)+weight*(.015*swing*swing+deck*(.039*swing*swing-.033))
 const rhythm=cos(phase-.32)*weight,arm=(id==='h'?16:13)+5*deck
 const pose=[0,0,1+(3+stairs*4)*weight,-4.2*rhythm,-3-(3+stairs*4)*weight,
  3.1*rhythm,3+rhythm*arm,4+weight*3,3-rhythm*arm,4+weight*3,0,0,0,0,0]
 const a=at(id,[x,y,z],yaw/rad,pose)
 a.chest.rotation.z=1.6*rad*rock
 // move() auto-grounds generic poses on the flat. Here each sole is independently
 // grounded on its tread, then the solver hands back to that same standing pose.
 const s=a.s,L=s*a.H,R=s*(id==='h'?.5:.4265)
 const rest=poses.stand,spread=rest[12]*rad
 const restY=s*((a.H*cos(spread)+.48*sin(spread))*cos(rest[11]*rad)+.47*sin(abs(rest[11]*rad)))-L
 a.root.position.y=mix(y,restY,settle)
 for(let foot of [-1,1]){
  const leg=foot<0?a.rl:a.ll,planted=foot===side
  const upward=post.y-pre.y>.001
  const move=planted?0:ease(upward?.105:0,1,t)
  const from=planted?plant:pre
  const q=mix(from.yaw,post.yaw,move)
  const bias=k=>k<21?-.043:0
  const sz=mix(from.z+bias(planted?i:i-1),post.z+bias(i+1),move)
  const sx=mix(from.x,post.x,move)
  const sy=planted?plant.y:pre.y+(plant.y-pre.y)*ease(0,.19,t)+
    (post.y-plant.y)*ease(.16,.49,t)+(.083+.016*stairs)*swing*swing
  // Roll a rigid foot around the planted heel or toe. Solve
  // |run| = L sin(pitch) + R (1 - cos(pitch)) for its leg angle.
  const run=(x-sx)*sin(q)+(z-sz)*cos(q)
  const angle=sign(run)*(Math.asin((abs(run)-R)/sqrt(L*L+R*R))+Math.atan2(R,L))
  // Keep the leading shin clear of the next riser until toe-off.
  const barrier=planted?(i<21?1:0):(i<=21?1-ease(0,.18,t):0)
  const pitch=mix(angle,Math.min(.19,angle),barrier)
  const back=L*sin(pitch)+sign(pitch)*R*(1-cos(pitch))
  const dx=sx+back*sin(q)-x+foot*.5*s*(cos(q)-cos(yaw))
  const dz=sz+back*cos(q)-z-foot*.5*s*(sin(q)-sin(yaw))
  const py=sy+L*cos(pitch)+R*abs(sin(pitch))-y-L
  leg.position.set(foot*.5+(dx*cos(yaw)-dz*sin(yaw))*(1-settle)/s,py*(1-settle)/s,
   (dx*sin(yaw)+dz*cos(yaw))*(1-settle)/s)
  leg.rotation.set(mix(pitch,rest[foot<0?10:11]*rad,settle),(q-yaw)*(1-settle),foot*spread*settle,'YXZ')
 }
}
export function approach(c){
 // Begin near the crest. The walk continues off camera while we see the
 // streets. Return to the terrace on the established contact phase at f408.
 const t=Math.min(1,Math.max(0,(c.f-170)/238)),bridge=1-t*t*(3-2*t)
 step({...c,f:c.f+132*bridge},lead)
 step({...c,f:c.f+145*bridge},follow)
}

