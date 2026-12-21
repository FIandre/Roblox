import * as T from './three.js'

// Roof access in the terrace's local metre coordinates. Step n has its
// leading edge at z0 + .36*n and its tread at floor + .18*(n+1).
export function stair(sb){
 const group=new T.Group();group.name='Shibuya • observation stairs';sb.add(group)
 const batches=new Map(),box=new T.BoxGeometry(),pipe=new T.CylinderGeometry(1,1,1,12)
 const stone=new T.MeshPhongMaterial({specular:0x2f3c45,shininess:21})
 const metal=new T.MeshPhongMaterial({specular:0xaccadb,shininess:47})
 const glass=new T.MeshPhongMaterial({transparent:true,opacity:.27,depthWrite:false,side:T.DoubleSide,specular:0xbcf6ff,shininess:60})
 const strip=new T.MeshBasicMaterial({color:new T.Color(1.16,1.63,1.94)})
 const zinc=0xa1bac6,frame=0x41566b,grip=0x1a2836,sky=0x75d4ef,amber=0xf3b63e
 const z0=-15.16,floor=-3.78,N=21,ang=-Math.atan(.5),length=Math.hypot(7.56,3.78)
 function put(m,x,y,z,w,h,d,c,tilt=0){
  let q=new T.Matrix4().makeRotationX(tilt)
  q.scale(new T.Vector3(w,h,d));q.setPosition(x,y,z)
  if(!batches.has(m))batches.set(m,[])
  batches.get(m).push([q,new T.Color(c)])
 }
 const rods=[]
 function rod(x,y,z,v,w,r,c){
  let q=new T.Matrix4().makeRotationX(Math.atan2(w,v))
  q.scale(new T.Vector3(r,Math.hypot(v,w)+.002,r));q.setPosition(x,y+v*.5,z+w*.5)
  rods.push([q,new T.Color(c)])
 }
 // Arrival apron and anti-slip finishing strips
 put(stone,.75,floor-1.84,-19.08,9,3.6,7.84,frame)
 for(let i=0;i<12;i++)for(let j=0;j<10;j++)
  put(stone,-3.375+i*.75,floor-.02,-22.608+j*.784,.745,.04,.779,[0x94a2ac,0x96a7b1,0x9facb5][(i+2*j*j)%3])
 put(stone,1.1,floor-1.78,-11.38,6.92,3.53,7.56,frame)
 for(let i=0;i<N;i++){
  const z=z0+.36*i,y=floor+.18*(i+1)
  put(stone,-.05,(floor+y)/2-.04,z+.18,4.3,y-floor-.08,.36,0x7992a4)
  put(stone,-.05,y-.045,z+.173,4.3,.09,.371,i%2?0xc0ced3:0xbccbd2)
  put(metal,-.05,y-.021,z-.013,4.29,.018,.01,frame)
  for(let k=0;k<2;k++)put(stone,-.05,y+.001,z+.022+.023*k,4.26,.002,.013,k?0x647886:0x455a70)
  for(let x of [-1.45,-.07,1.34])put(stone,x,y+.0002,z+.21,.004,.001,.29,0x7c8f9c)
  if(i%3===0)for(let x of [-1.93,1.83])put(strip,x,y-.084,z-.003,.154,.025,.008,0xffffff)
  put(stone,3.27,(floor+y)/2-.01,z+.18,1.34,y-floor+.02,.36,grip)
  for(let k=0;k<36;k++)put(metal,2.648+k*.0356,y+.002,z+.18,.016,.005,.352,0x344758)
  put(stone,3.27,y+.004,z+.013,1.3,.01,.024,amber)
  for(let x of [2.634,3.906])put(stone,x,y+.004,z+.18,.028,.01,.36,amber)
 }
 // Glass stringers, belt return drums and comb plates
 for(let x of [2.39,4.15]){
  put(metal,x,-1.97,-11.38,.418,.43,length,frame,ang)
  put(metal,x,-1.76,-11.38,.412,.03,length,zinc,ang)
  put(glass,x,-1.274,-11.38,.03,.814,length,sky,ang)
  put(metal,x,-.829,-11.38,.162,.072,length,grip,ang)
  put(metal,x,-.878,-11.38,.138,.026,length,0x9caeb9,ang)
  for(let s of [-1,1]){
   let y=s===1?0:floor,z=s===1?-7.6:z0
   put(metal,x,y+.077,z+s*.229,.39,.16,.59,frame)
   put(glass,x,y+.582,z+s*.264,.033,.926,.529,sky)
   put(metal,x,y+1.06,z+s*.242,.162,.072,.514,grip)
   for(let i=0;i<16;i++){
    let a=(i+.5)*Math.PI/16,yy=y+.63+.43*Math.cos(a),zz=z+s*(.49+.43*Math.sin(a))
    put(metal,x,yy,zz,.16,.074,.092,grip,s*a)
    put(glass,x,yy,z+s*(.49+.215*Math.sin(a)),.031,.086*Math.sin(a)+.002,.43*Math.sin(a),sky)
   }
  }
 }
 for(let [y,z] of [[floor,z0-.34],[0,-7.25]]){
  put(metal,3.27,y+.015,z,1.34,.03,.672,frame)
  for(let i=0;i<28;i++)put(metal,2.64+i*.047,y+.035,z,.022,.013,.63,zinc)
 }
 // A narrow reflective panel. Intersect the reflected view with the
 // incline, so the mirrored step pattern follows the camera during ascent.
 let mirror=new T.ShaderMaterial({
  transparent:true,depthWrite:false,side:T.DoubleSide,
  vertexShader:`varying vec3 localP;
   void main(){vec4 p=instanceMatrix*vec4(position,1.);localP=p.xyz;gl_Position=projectionMatrix*modelViewMatrix*p;}`,
  fragmentShader:`varying vec3 localP;
   void main(){
    vec3 p=localP,V=normalize(p-cameraPosition);V.x=-V.x;
    float d=p.y-.5*(p.z+7.6), t=(d-.09)/max(.01,V.z*.5-V.y);vec3 h=p+t*V;
    float valid=step(0.,t)*step(h.x,2.1)*step(-2.40,h.x)*step(-15.16,h.z)*step(h.z,-7.6);
    float groove=1.-smoothstep(.032,.11,abs(fract((h.z+15.16)/.36)-.5));
    vec3 tint=mix(vec3(.034,.083,.135),vec3(.145,.28,.36),clamp(d*.6,0.,1.));
    vec3 c=mix(tint,vec3(.17,.31,.43)*(1.-.62*groove),valid);
    gl_FragColor=vec4(c,.24+.43*valid);
   }`
 })
 put(mirror,-2.365,-1.21,-11.38,.013,1.65,length,0xffffff,ang)
 for(let x of [-2.35,4.56]){
  put(metal,x,-1.91,-11.38,.161,.47,length,frame,ang)
  if(x>0)put(glass,x,-1.21,-11.38,.022,1.65,length,sky,ang)
  put(metal,x,-.29,-11.38,.064,.064,length,zinc,ang)
  for(let i=0;i<=7;i++)put(metal,x,floor+.54*i+.71,z0+1.08*i,.035,1.78,.049,frame)
 }
 for(let x of [-2.08,2.065]){
  let dir=x<0?-1:1
  rod(x,floor+1.051,z0,3.78,7.56,.044,zinc)
  for(let i=0;i<=5;i++){
   let z=z0+.18+i*1.44,y=floor+.18+i*.72
   rod(x,y,z,.961,0,.028,frame)
   put(metal,x,y+.016,z,.119,.032,.119,zinc)
   put(strip,x+dir*.041,y+.96,z,.009,.014,.054,0xffffff)
  }
 }
 for(let x of [-3.715,5.215]){
  put(glass,x,floor+.736,-19.08,.025,1.47,7.82,sky)
  for(let i=0;i<=5;i++)put(metal,x,floor+.745,-22.97+1.555*i,.04,1.49,.046,frame)
  put(metal,x,floor+.08,-19.08,.07,.16,7.84,frame)
  rod(x,floor+1.49,-23,0,7.84,.034,zinc)
 }
 put(glass,.75,floor+.735,-22.973,8.94,1.47,.02,sky)
 put(metal,.75,floor+1.49,-22.973,8.97,.048,.05,zinc)
 for(let x of [-2.17,-.66,.85,2.36,3.87])put(metal,x,floor+.745,-22.973,.044,1.49,.045,frame)
 for(let [l,r] of [[-3.75,-2.34],[4.58,5.25]]){
  put(glass,(l+r)*.5,floor+.735,z0,r-l,1.47,.025,sky)
  put(metal,(l+r)*.5,floor+1.49,z0,r-l,.05,.05,zinc)
 }
 function bake(mesh,material,list){
  const o=new T.InstancedMesh(mesh,material,list.length)
  list.forEach(([q,c],i)=>{o.setMatrixAt(i,q);if(material!==mirror)o.setColorAt(i,c)})
  o.receiveShadow=o.castShadow=!material.transparent&&material!==strip
  o.name=mesh===pipe?'Brushed rail':material===mirror?'Reflected treads':material===glass?'Laminated glass':material===metal?'Stringers and ribbing':material===strip?'Riser lights':'Treads and landing'
  group.add(o)
 }
 for(const [m,list] of batches)bake(box,m,list)
 bake(pipe,metal,rods)
 return group
}
