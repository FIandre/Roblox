// The last overhead exposure is f1865. The street cue starts with
// sample 3600000 at f1866 (frame 1914 on the lens clock).
const {PI,sin,cos,atan,tan,exp}=Math
const mix=(a,b,t)=>a+(b-a)*t
const smooth=t=>t*t*(3-2*t)
const field=(degrees,focal)=>360/PI*atan(tan(PI/360*degrees)/focal)
export function arrival(m,f,e){
 if(f<1906||f>=1924)return m
 const [x,y,z,cx,cy,cz,lens,bank]=m
 const n=f-1914
 e.lockLens=true
 if(n<0){
  // Follow the original crane until acceleration. Tilt and narrow toward
  // the centre of the scar with a little clockwise torsion into the hit.
  const t=(n+8)/8,run=t*t*(.57+.43*t),aim=smooth(t)
  const target=[mix(cx,-12,aim),cy,mix(cz,134,aim)]
  const flight=exp(-1.26*run)
  const focal=1+.84*run
  e.point=[-12,5,134];e.tint=0xdb80ff
  e.flash=.095*run;e.blur+=3.08*t**1.85;e.shock=.41*run
  e.dive={travel:flight,focal,ratio:focal/flight}
  return [...target.map((p,i)=>p+flight*([x,y,z][i]-[cx,cy,cz][i])),
          ...target,field(lens,focal),bank+7.6*run]
 }
 // One compression and a clean release. Hold the camera on the incoming
 // debris instead of borrowing a frame of the overhead world.
 const release=1-smooth(Math.min(1,n/2.25))
 const spring=1-smooth(Math.max(0,(n-2.25)/7.75))
 const zoom=1-.14*spring+.345*release
 const slip=exp(-.4*n)*spring
 e.recoil={x:.039*slip*cos(n*1.12),y:-.021*slip*cos(n*1.07),
           roll:-2.34*slip*cos(n*1.14),zoom,energy:slip}
 e.point=[cx,cy,cz];e.tint=0xffe5d5
 e.flash=.47*exp(-n*1.54)*spring
 e.blur+=(.94+1.37*(1-smooth(Math.min(1,n/5))))*slip;e.shock+=.31*slip
 return [x,y,z,cx,cy,cz,field(lens,zoom),bank]
}
export function movingShutter(index){
 const roof=index>=312&&index<481
 if(!roof&&(index<1906||index>=1924))return null
 const open=1-smooth(Math.min(1,Math.max(0,(index-1916)/6)))
 const w=roof?.37:.49+.43*open,N=roof?5:17
 const lo=(index===1914)?0:-w/2
 const samples=Array.from({length:N},(_,i)=>{
  const t=i/(N-1)
  return {time:index+lo+t*(w/2-lo),weight:.45+.55*sin(PI*t),
          center:i===(lo===0?0:(N-1)/2),first:i===0,last:i===N-1}
 })
 const sum=samples.reduce((a,b)=>a+b.weight,0)
 for(const s of samples)s.weight/=sum
 return samples
}
