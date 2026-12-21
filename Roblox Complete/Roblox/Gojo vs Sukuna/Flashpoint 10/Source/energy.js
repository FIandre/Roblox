import * as T from './three.js'
const V=T.Vector3, pi=Math.PI,sin=Math.sin,cos=Math.cos, rand=i=>{let n=sin(i*78.233+43.91)*41761.23;return n-Math.floor(n)}
export const R=0xff1633,B=0x1689ff,P=0xa83dff,W=0xe3faff,Y=0xffb75f,K=0x130d20
export function magic(scene){
 let pool={},used={},geos={stone:new T.DodecahedronGeometry(1,0),spray:new T.OctahedronGeometry(1,0),ball:new T.SphereGeometry(1,48,28),box:new T.BoxGeometry(),hoop:new T.TorusGeometry(1,.009,5,112),arc:new T.TorusGeometry(1,.011,5,88,4.45),rod:new T.CylinderGeometry(1,1,1,6),burst:new T.ConeGeometry(1,1,5)}
 let mat={fog:new T.MeshLambertMaterial(),solid:new T.MeshPhongMaterial(),light:new T.MeshBasicMaterial({side:2,fog:false}),air:new T.MeshBasicMaterial({side:2,fog:false,blending:T.AdditiveBlending})}
 let canvas=document.createElement('canvas');canvas.width=canvas.height=128;let ctx=canvas.getContext('2d'),grad=ctx.createRadialGradient(64,64,1,64,64,64)
 for(let [x,o] of [[0,1],[.12,.78],[.34,.38],[.71,.07],[1,0]])grad.addColorStop(x,'rgba(255,255,255,'+o+')')
 ctx.fillStyle=grad;ctx.fillRect(0,0,128,128)
 let dot=new T.CanvasTexture(canvas)
 let lights=Array.from({length:5},()=>{let l=new T.PointLight(0,0,10,1.6);scene.add(l);return l})
 let f,li,e,boltFrame
 function init(frame,out=frame){
 boltFrame=out
 f=frame;li=0;e={moment:f,flash:0,shock:0,charge:0,blur:0,ink:0,white:0,point:[0,1,0],tint:W,kick:0}
 for(let l of lights)l.intensity=0
 for(let [k,arr] of Object.entries(pool)){for(let i=0;i<used[k];i++)arr[i].visible=false;used[k]=0}
 return e
 }
 function item(geo,pos,col,size,op=1,kind='light'){
 let k=geo+kind;if(!pool[k]){pool[k]=[];used[k]=0}
 let i=used[k]++,o=pool[k][i];if(!o){
 o=geo==='dot'?new T.Sprite(new T.SpriteMaterial({map:dot,blending:kind==='air'?T.AdditiveBlending:T.NormalBlending})):new T.Mesh(geos[geo],(mat[kind]||mat.light).clone())
 pool[k].push(o);scene.add(o)}
 o.visible=op>.001;o.position.set(...pos);o.rotation.set(0,0,0);o.material.opacity=op;o.material.transparent=op<1||geo==='dot'||kind==='air';o.material.depthWrite=!o.material.transparent;o.material.color.set(col)
 if(Array.isArray(size))o.scale.set(...size);else o.scale.setScalar(Math.max(.0001,size))
 return o
 }
 function light(pos,c,p,r=7){if(li>=lights.length)return;let l=lights[li++];l.position.set(...pos);l.color.set(c);l.distance=r;l.intensity=p}
 function haze(pos,c,r,t=.6){return item('dot',pos,c,r,t,'air')}
 function line(a,b,w,c,t=1,form='rod',kind='light'){
 let v=new V(...b).sub(new V(...a)),len=v.length(),p=new V(...a).lerp(new V(...b),.5)
 let m=item(form,p.toArray(),c,[w,len,w],t,kind);if(len>0)m.quaternion.setFromUnitVectors(new V(0,1,0),v.normalize());return m
 }
 function ring(p,r,c,t=1,axis=0,tilt=0,arc=false){
 let o=item(arc?'arc':'hoop',p,c,r,t,'air');o.rotation.set(axis,tilt,arc?f*.156+axis*3:0,'YXZ');return o
 }
 function crack(a,b,c,k,w=.012,opacity=.9,jitter=.12,n=8){
 let p=a
 for(let i=1;i<=n;i++){let x=a.map((q,d)=>q+(b[d]-q)*i/n+(i===n?0:(rand(k*43+i*7+d+Math.floor(boltFrame/2))-.5)*jitter))
 line(p,x,w*(1.15-i/n*.7),c,opacity);p=x}
 }
 function orb(p,r,c,h=1){
 if(r<=.005)return
 let a=1+.065*sin(f*1.04);r*=a
 e.charge=Math.max(e.charge,h);light(p,c,r*10+2,Math.max(4,r*9))
 let core=item('ball',p,c,r,1,'plasma')
 if(!core.material.uniforms){
 core.material=new T.ShaderMaterial({uniforms:{time:{value:0},hue:{value:new T.Color()}},vertexShader:`varying vec3 d;varying float fres;
 void main(){d=normal;vec4 x=modelViewMatrix*vec4(position,1.);fres=abs(dot(normalize(normalMatrix*normal),-normalize(x.xyz)));gl_Position=projectionMatrix*x;}`,fragmentShader:`uniform vec3 hue;uniform float time;varying vec3 d;varying float fres;
 void main(){vec3 p=d*3.;vec3 q=p;float v=0.;for(int i=1;i<6;i++){float t=float(i);q+=.57*sin(q.yzx*t+time+.45*t)+.31*cos(q.zxy*t-time*.85);v+=sin(q.y+t*q.z+q.x*.6)/t;}
 float arcs=pow(1.-abs(sin(v*2.+q.y*.72)),6.);
 float h=pow(1.-fres,3.)*3.3+arcs*.9+pow(fres,21.)*.61;
 gl_FragColor=vec4(hue*(.74+v*.3+2.8*h)+vec3(.7,1.,1.)*h*h*.62,1.);}`})
 core.material.color=core.material.uniforms.hue.value}
 core.material.uniforms.time.value=f*.099;core.material.color.set(c)
 haze(p,c,6.6*r,.88);haze(p,c,3.4*r,1)
 for(let i=0;i<5;i++)ring(p,r*(1.04+.14*i),i%2?c:W,.92-.12*i,i*1.51+f*.09,i*.4-f*.14,true)
 for(let i=0;i<12;i++){
 let u=(rand(i+43)+f*.047)%1,theta=6.283*rand(i)+f*.072,rad=(1+(c===B?1-u:u)*1.65)*r
 let d=[cos(theta),sin(theta),sin(i*4.9)],q=p.map((x,j)=>x+d[j]*rad)
 line(q,q.map((x,j)=>x-d[j]*r*.24),r*.024,i%3?c:W,sin(u*pi),'burst')}
 if(r>.18)for(let i=0;i<3;i++)crack(p,p.map((x,j)=>x+r*2.15*sin(f*.18+i*18.11+j*1.9)),c,i,r*.023,.83,r*.5)
 }
 function boom(t,p,c=B,power=1,graphic=0){
 let d=f-t;if(d<0||d>18)return
 let u=d/18,fade=(1-u)**2
 if(fade>=e.flash){e.flash=fade;e.point=p;e.tint=c}
 if(d<2&&graphic)e.ink=Math.max(e.ink,d===0?graphic:.43*graphic)
 e.shock=Math.max(e.shock,fade);e.kick=Math.max(e.kick,fade*Math.min(power,1.4));e.blur=Math.max(e.blur,fade*.68)
 let r=(.24+2.6*(1-(1-u)**3))*power
 ring(p,r,W,fade,-.07,.12);ring(p,r*1.14,c,fade,1.36,-.6,true);ring(p,r*.95,c,fade,.78,.4,true)
 if(d<8){light(p,c,(20*power)*fade);haze(p,c,r*2.5,fade);item('ball',p,W,power*.15,fade)}
 for(let i=0;i<24;i++){
 let theta=rand(i+t)*6.28,w=(.4+rand(i+61))*r,v=[sin(theta),cos(theta),sin(12*i)*.88],a=p.map((q,j)=>q+w*v[j]),b=p.map((q,j)=>q+w*(.61+u*.33)*v[j])
 line(b,a,.028*power*(1-u),i%3?c:W,fade,'burst')}
 }
 function dust(t,p,size=1,life=55,amount=29){
 let u=(f-t)/life;if(u<0||u>=1)return
 for(let i=0;i<amount;i++){
 let th=rand(i+45)*6.28,r=(.17+rand(i+2))*(.13+u*2.9)*size,q=[p[0]+r*cos(th),p[1]+size*(4.8*rand(20+i)*u-4.25*u*u),p[2]+r*sin(th)]
 let o=item(i%3?'stone':'box',q,i%2?0x6d6473:0x393b52,(.015+.117*rand(i))*size*(1-u),1,'solid')
 o.rotation.set(i*1.3+u*14,i-u*19,th+u*8)
 if(i%2===0)item('dot',[q[0],p[1]+size*(u*1.7*rand(i)+.09),q[2]],i%4?0xb6a4a0:0x70677f,size*(.88+2.57*u),.65*(1-u),'fog')
 }
 }
 function wake(a,b,c,rad=.5){
 let dir=new V(...b).sub(new V(...a)); if(dir.length()<.15)return
 let q=new T.Quaternion().setFromUnitVectors(new V(0,0,1),dir.normalize())
 for(let i=0;i<9;i++){let d=new V(cos(i*3.5)*rad,sin(i*3.5)*rad,0).applyQuaternion(q).toArray()
 line(a.map((x,j)=>x+d[j]),b.map((x,j)=>x+d[j]*.22),.013*rad+.004,i%3?c:W,.43,'burst','air')}
 for(let i=0;i<3;i++){let o=ring(a,rad*(.8+i*.32),i===0?W:c,.68-i*.13,0,0,true);o.quaternion.copy(q);o.rotateZ(f*.12+i*4.1)}
 e.blur=Math.max(e.blur,.26)
 }
 return {init,light,item,line,ring,haze,crack,orb,boom,dust,wake}
}
