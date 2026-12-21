import * as T from './three.js'
import {end} from './actors.js'
const {cos,sin,PI}=Math, w=0xfff4ff,lilac=0xf197ff,violet=0x8318ff,teal=0x21fcf8
let bolt,screen
const noise=`
float grow(vec3 p){
 float n=0.,a=1.;
 for(int j=0;j<5;j++){
 p+=sin(p.zxy*1.47+age*.064)+.53*cos(p.yzx*2.64-age*.107);
 n+=a*sin(p.x+sin(p.y*1.8+.08*age)+p.z);a*=.52;p=1.67*p.zxy;}
 return n;}
`
function mat(frag,transparent=false){
 return new T.ShaderMaterial({side:T.DoubleSide,transparent,blending:transparent?T.AdditiveBlending:T.NormalBlending,depthWrite:!transparent, uniforms:{age:{value:0},density:{value:0}},vertexShader:`
 varying vec3 d;varying float edge;uniform float age;
 void main(){d=position;vec4 p=modelViewMatrix*vec4(position,1.);edge=abs(dot(normalize(-p.xyz),normalize(normalMatrix*normal)));gl_Position=projectionMatrix*p;}
 `,fragmentShader:`uniform float age,density;varying vec3 d;varying float edge;`+noise+frag})
}
export function setup({scene,f,fx,e}){
 if(!bolt){
 let sphere=new T.SphereGeometry(1,72,48)
 bolt=new T.Mesh(sphere,mat(`
 void main(){
 float a=grow(d*2.+age*.014);
 float strands=pow(.5+.5*cos(a*6.+d.x*d.z*15.+age*.14),9.);
 float mass=smoothstep(.05,.72,edge+.18*a);
 float arc=pow(1.-edge,3.);
 vec3 c=mix(vec3(.121,.002,1.5),vec3(.87,.009,.83),smoothstep(-1.,1.,a));
 c+=vec3(.77,1.22,1.5)*(strands*.59+arc*.46+pow(mass,3.)*.86);
 if(age>=858.&&age<1152.){
  // A white seed behind strands of purple plasma, seen through the shell.
  float caustic=pow(max(.0,edge+.042*a),7.);
  vec3 amethyst=mix(vec3(.14,.001,.77),vec3(.59,.012,1.29),smoothstep(-.7,.94,a));
  amethyst+=vec3(.68,.31,.78)*(strands*.84+arc*.78)+vec3(1.7,1.9,2.1)*caustic;
  c=mix(c,amethyst,1.-smoothstep(1074.,1152.,age));
 }
 gl_FragColor=vec4(c,1.);}`))
 screen=new T.Mesh(sphere,mat(`
 void main(){
 float z=grow(d*3.);
 float sweep=pow(max(0.,1.-abs(d.y-density)*9.),1.85);
 float threads=pow(.5+.5*sin(z*5.+d.y*34.),19.);
 float rim=pow(1.-edge,4.);float opacity=smoothstep(d.y-.085,d.y+.05,density);
 gl_FragColor=vec4(vec3(.018,.95,1.1)*(.047+.2*threads+.64*rim+1.54*sweep),opacity*(age<160.?1.:(.22+.08*sin(age*.12))*(1.-smoothstep(318.,328.,age))));}`,true))
 scene.add(bolt,screen)}
 bolt.visible=screen.visible=false
 return {purple(p,r,h=.74){
 if(r<.005)return
 e.charge=Math.max(e.charge,h);bolt.visible=true;bolt.position.set(...p);bolt.scale.setScalar(r);bolt.material.uniforms.age.value=f
 // Keep the fingers in violet half-light so the hot core separates
 // from both hands. Hand back to the travel lighting before release.
 const focus=f>=858&&f<1152?Math.min(1,(1152-f)/72):0
 fx.light(p,focus?new T.Color(lilac).lerp(new T.Color(0x995dff),focus):lilac,(6.1*r+1.19)*(1-.52*focus)*(f>465&&f<480?.44:1),r*8+3)
 if(focus)fx.haze(p,0x7318ff,r*8.2,.6*focus)
 fx.haze(p,violet,r*8.7,.67-.29*focus);fx.haze(p,0xfe64f7,r*4.2,.38-.31*focus)
 for(let i=0;i<9;i++){
 if(f>=1575&&f<1593)break
 let prev,an=f*.16+i*2.33
 for(let j=0;j<=15;j++){
 let t=j/15,theta=an+t*(1.44+i*.051),rr=r*(1.06+.14*(i%3)+.23*t+.09*sin(i*13+f*.31+theta*6))
 let q=[rr*cos(theta),rr*sin(theta),.17*rr*sin(4*theta+i)]
 let v=new T.Vector3(...q).applyEuler(new T.Euler(i*.69+f*.017,i*1.47-f*.023,i*.8))
 q=v.add(bolt.position).toArray()
 if(prev){fx.line(prev,q,r*(i%3?.016:.052)*(.02+sin(t*PI)),i%3?lilac:violet,.96,'rod','air');if(i%3===0)fx.line(prev,q,r*.012*sin(t*PI),w,.89)}
 prev=q}}
 for(let i=0;i<13;i++){
 let u=(i*.618+f*.036)%1,t=i*11.735+f*.044
 let q=p.map((x,j)=>x+[cos(t),sin(t),cos(i*24)][j]*(1.06+u*1.45)*r)
 fx.haze(q,lilac,(i%4+.45)*.16*r,.75*(1-u))
 if(i%4===0&&!(f>=1575&&f<1593))fx.crack(p,q,i%2?w:lilac,i,r*.013,.78,r*.35,10)}
 },veil(p,r,h){
 screen.visible=true;screen.position.set(...p);screen.scale.setScalar(r);screen.material.uniforms.age.value=f;screen.material.uniforms.density.value=h
 let q=[p[0],p[1]+h*r,p[2]]
 let rr=r*Math.sqrt(Math.max(0,1-h*h))
 if(rr>.03)for(let i=0;i<3;i++)fx.ring(q,rr+i*.068,i?w:teal,.75,PI/2,0,!!i)
 }}
}
// Only the anatomical left wrist is affected. A thin line of light
// follows the restoring surface. The stripes remain registered to the shoulders.
export function restore(ctx,s,reach,healing=false){
 const {fx,f}=ctx
 const o=s.la
 let mesh=o.children.find(x=>x.isMesh)
 if(!mesh)return
 if(!mesh.userData.damage){
 const base=mesh.geometry.attributes.position.array.slice()
 mesh.userData.damage={base,uv:mesh.geometry.attributes.uv.array.slice()}
 }
 let {base,uv}=mesh.userData.damage
 let attr=mesh.geometry.attributes.position,tx=mesh.geometry.attributes.uv
 const len=Math.min(1,reach),cut=.30-2*len
 for(let i=0;i<attr.count;i++){
 const y=base[i*3+1],clipped=Math.max(y,cut);attr.setY(i,clipped)
 if(y<cut){
 let tst=i,dist=1e4
 for(let j=0;j<attr.count;j++){
 if(base[3*j+1]<=cut)continue
 let m=(base[i*3]-base[j*3])**2+(base[i*3+2]-base[j*3+2])**2+((uv[2*i]-uv[2*j])**2+(uv[2*i+1]-uv[2*j+1])**2)*.18
 if(m<dist){tst=j;dist=m}}
 let t=(cut-y)/Math.max(.00001,base[3*tst+1]-y)
 tx.setXY(i,uv[i*2]*(1-t)+uv[tst*2]*t,uv[i*2+1]*(1-t)+uv[tst*2+1]*t)}
 else tx.setXY(i,uv[i*2],uv[i*2+1])}
 attr.needsUpdate=tx.needsUpdate=true
 if(len>=.999)return
 let col=healing?0xa9fff1:0xff5f7d
 let a=o.localToWorld(new T.Vector3(0,cut,0)).toArray()
 let cap=fx.item('box',a,healing?0xddffff:0x210e24,[.347,.019,.347]);o.getWorldQuaternion(cap.quaternion)
 fx.haze(a,col,healing?.9:.42,healing?.56:.22)
 for(let j=0;j<21;j++){
 let v=(f*.032+j*.273)%1,theta=j*42+v*2
 let q=a.map((p,k)=>p+[cos(theta)*(.19+.11*v),v*(healing?-.48:.41),sin(theta)*(.19+.11*v)][k])
 fx.item('spray',q,j%4?col:w,.018*(1-v),.86,'air')
 if(j%4==0)fx.item('dot',q,healing?0xb6eee7:0x271830,.13+v*.17,.42*(1-v),'fog')
 }
}
