export const C=0x39dfff,A=0xffa43d,R=0xff3645,Y=0xffed61,W=0xedfaff,pi=Math.PI,si=Math.sin,co=Math.cos
export function tools(t,F){
 const {T,scene,mix,smooth,cam,wing,glow,burst,trail,ring,actor,flash}=F
 const e=(a,b)=>smooth(a,b,t),p=(a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a)))
 const pulse=(a,d=.25)=>Math.exp(-Math.pow((t-a)/d,2))
 const V=(a,b,q)=>a.map((k,i)=>mix(k,b[i],q))
 const point=(obj,key='Left Arm',xyz=[0,-1.82,0])=>obj.getObjectByName(key).localToWorld(new T.Vector3(...xyz)).toArray()
 const aim=(a,b,c,d,u,f=48,roll=0)=>cam(V(a,b,u),V(c,d,u),f,roll)
 function hover(pos,size=.8,roll=0,side=0,fold){
  const [x,y,z]=pos;wing(x,y,z,size,side,0,roll,t*.8,fold)
  glow(pos,C,size*2.5,.6);flash(pos,C,3.3*size)
 }
 function arc(a,b,h,amp=.28,speed=6,k=0){let v=V(a,b,h);v[0]+=si(h*pi)*co(h*speed+t+k)*amp;v[1]+=si(h*pi)*(amp*si(h*speed+t+k)+amp*.56);return v}
 function streak(a,b,color,thick=.09,amt=1,energy=.65,amp=.38,twist=1){
  let z=a;for(let i=1;i<=26;i++){let w=arc(a,b,i/26*amt,amp,8*twist);trail(z,w,color,thick,energy);if(i%2===0)glow(w,color,thick*9,.55*energy);z=w}
 }
 function swarm(a,b,n,d,w,sz=.55){
  for(let i=0;i<n;i++){
   const v=i*2.398+2.2*t,q=Math.max(0,Math.min(1,d*1.36-(i*.7162%1)*.36)),z=V(a,b,q)
   const radius=(.19+.81*((i*.371)%1))*w
   z[0]+=si(v+q*4)*radius;z[1]+=co(v*1.39)*radius+.75*si(q*pi);z[2]+=co(v)*radius
   wing(...z,sz*(.32+.67*(i*.781%1)),.78*co(v),.48*si(v),.94*co(v*.79),i)
   glow(z,C,.85*sz,.62)
  }
 }
 function hit(pos,col,when,rad=5){
   let dt=t-when
   if(dt<0||dt>.85)return
   burst(pos,col,dt,rad,74)
   ring(pos,col,rad*Math.sqrt(dt),Math.max(0,1-1.3*dt),true)
   glow(pos,col,rad*2.4,2.1*Math.exp(-8*dt));flash(pos,col,180*Math.exp(-6*dt))
 }
 function friends(z=7){
  for(let [i,x,d] of [[10,-5,4],[9,4,3],[11,-2,8],[12,2,9],[13,6,13],[14,-5,16]])actor(i,x,0,z+d,pi+.15*x,{look:.17*si(i+1.8*t),r:.33+.4*co(i+t)})
 }
 function rest(o,u,side=1){return {lean:.28*u,wide:.42*u,drop:.24*u,tilt:.17*side*u,look:side*.44*u,...o}}
 return {e,p,pulse,V,point,aim,hover,arc,streak,swarm,hit,friends,rest}
}
