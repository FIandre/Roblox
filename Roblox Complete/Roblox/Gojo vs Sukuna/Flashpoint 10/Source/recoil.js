// Zoom is a multiplier on the physical focal length of the underlying shot.
// Each compression and release belongs to a cue in the existing mix.
const lensKeys=[
 [1680,1],[1683,.5],[1690,1],[1692,1],[1694,.5],[1696,.64],[1700,1],[1703,.915],[1707,1],
 // Brace against the pull, then kick the lens out on the second wave.
 [1716,1],[1719,.82],[1724,1],[1728,.962],[1733,1],
 [1746,1],[1749,.54],[1751,.635],[1757,1],[1760,.908],[1765,1],
 [1768,.785],[1774,1],[1778,.946],[1784,1],
 [1806,1],[1809,.735],[1816,1],[1820,.921],[1825,1],
 [1829,1],[1831,.87],[1837,1]
]
const impulses=[
 // start, scale, decay in frames, phase
 [1679.78,.97,4.6,2.16],[1691.87,1.44,5.25,.5],[1696.4,.54,3.8,2.33],
 [1715.96,.57,4.6,.57],[1745.93,1.12,6.2,.17],[1749.4,.47,5.7,1.14],
 [1765.37,.74,5.6,1.76],[1770.6,.3,4.5,.09],
 [1805.9,.86,5.3,2.05],[1811,.44,4.6,1.03],[1829,.49,3.6,.2]
]
const {PI,cos,sin,exp}=Math
export function recoil(f){
 // Keep the raised view through contact. Put the impulse into camera
 // travel and roll with just a small give in the lens.
 if(f<1584||f>=1838)return null
 if(f<1599){
  const t=f-1584,v=t<=2?t/2:(15-t)/13
  const amount=v*v*(3-2*v)
  const rate=-.132*v*(1-v)*(t<=2?.5:-1/13)
  const j=Math.min(1,(t+.16)/1.32)
  const throwback=j*j*(3-2*j)*Math.exp(-.34*Math.max(0,t-1.16))*Math.min(1,(15-t)/3)
  return {zoom:1-.022*amount,x:.017*throwback,y:-.009*throwback,roll:1.18*throwback,rate,energy:throwback}
 }
 const window=f<1680?null:
              f<1707?[1680,1707]:f<1716?null:f<1734?[1716,1734]:f<1746?null:
              f<1787?[1746,1787]:f<1806?null:[1806,1838]
 if(!window)return null
 let zoom=1,rate=0
 for(let j=1;j<lensKeys.length;j++){
  const [a,l]=lensKeys[j-1],[b,r]=lensKeys[j]
  if(f<a||f>b)continue
  const t=(f-a)/(b-a)
  zoom=l+(r-l)*t*t*(3-2*t)
  rate=6*(r-l)*t*(1-t)/(b-a)
  break
 }
 let x=0,y=0,roll=0,energy=0
 for(const [at,gain,decay,phase] of impulses){
  const age=f-at
  if(age<0||age>74||at<window[0]-.4)continue
  const a=gain*exp(-age/decay)*Math.min(1,(age+.15)/.89)*Math.min(1,(window[1]-f)/8)
  // A lateral jolt followed by a delayed vertical and torsional return.
  x+=a*(.047*sin(age*1.46+phase)+.018*sin(age*2.62-.49))
  y+=a*(.034*cos(age*1.17+phase)+.012*sin(age*2.05+phase))
  roll+=a*(2.3*sin(age*1.36-.7+phase)+.68*cos(age*2.4))
  energy+=a
 }
 return {zoom,x,y,roll,rate,energy}
}
export function cameraResponse(e,f,lens){
 const move=recoil(f)
 if(!move)return lens
 e.recoil=move
 e.lockLens=true
 if(e.detonate)e.detonate*=move.zoom
 if(e.star)e.star*=Math.pow(move.zoom,.64)
 // Blur follows zoom velocity. The shutter separately integrates translation,
 // camera roll and moving fragments from the live 3D scene.
 e.blur+=Math.min(.56,2.48*Math.abs(move.rate))+.13*move.energy
 return 360/PI*Math.atan(Math.tan(lens*PI/360)/move.zoom)
}
export function shutter(index){
 if(index<1557||index>=1838||(index>=1674&&index<1680)||index>=1680&&(!recoil(index)&&(index<1707||index>1716)))return null
 const turn=index>=1707&&index<=1716
 const fast=index>=1608&&index<1644
 const {rate,energy}=recoil(index)||{rate:0,energy:0}
 const heavy=turn||fast||(index>=1692&&index<1707)||(index>=1584&&index<1598)||Math.abs(rate)>.065
 const count=heavy?11:(energy>.25||index>=1594&&index<=1612?7:5)
 const width=.40+.19*Math.min(1,energy+Math.abs(rate)*5)
 // Never average two cameras or blend intact geometry with the cutaway.
 const left=index===1584||index===1608||index===1680||index===1692||index===1746?0:-width*.5
 const right=width*.5
 const samples=[]
 for(let k=0;k<count;k++){
  const t=k/(count-1)
  const offset=left+(right-left)*t
  samples.push({time:index+offset,center:left===0?k===0:k===(count-1)/2,
                weight:.48+.52*sin(PI*t)})
 }
 const sum=samples.reduce((a,b)=>a+b.weight,0)
 return samples.map((s,i)=>({...s,weight:s.weight/sum,first:i===0,last:i===count-1}))
}
