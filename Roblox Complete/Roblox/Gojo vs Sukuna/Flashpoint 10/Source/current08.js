// Cursed energy is traced from the visible actor on each exposure. Keep the
// aura separate from the seal and the projectile, with their own world lights.
import * as T from './three.js'
export function trace(renderer,w,h,uniforms){
 const mask=new T.WebGLRenderTarget(w,h)
 mask.depthTexture=new T.DepthTexture(mask.width,mask.height,T.UnsignedIntType)
 const material=new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide})
 const black=new T.Color(0),p=new T.Vector3()
 Object.assign(uniforms,{figure:{value:mask.texture},figureZ:{value:mask.depthTexture},
   spirit:{value:new T.Vector4()},orbShield:{value:new T.Vector4()}})
 return (scene,cam,e)=>{
  const v=uniforms.spirit.value
  if(!e.spirit){v.set(0,0,0,0);return}
  const actor=e.lead,s=e.spirit
  actor.traverse(o=>o.layers.enable(11))
  const bg=scene.background,oldMask=cam.layers.mask,oldMat=scene.overrideMaterial
  const auto=renderer.shadowMap.autoUpdate
  scene.background=black;cam.layers.set(11);scene.overrideMaterial=material
  renderer.shadowMap.autoUpdate=false
  renderer.setRenderTarget(mask);renderer.render(scene,cam)
  renderer.shadowMap.autoUpdate=auto
  scene.background=bg;cam.layers.mask=oldMask;scene.overrideMaterial=oldMat
  p.set(...s.p)
  const scale=1.08/(p.distanceTo(cam.position)*Math.tan(cam.fov*Math.PI/360))
  p.project(cam)
  v.set(.5+.5*p.x,.5+.5*p.y,Math.max(.057,Math.min(.86,scale)),s.level)
  const block=uniforms.orbShield.value
  block.set(0,0,0,0)
  if(e.protect){
   p.set(...e.point).applyMatrix4(cam.matrixWorldInverse)
   const d=-p.z,rad=e.protect
   if(d>rad){
    p.applyMatrix4(cam.projectionMatrix)
    block.set(.5+.5*p.x,.5+.5*p.y,.5*rad/(Math.sqrt(d*d-rad*rad)*Math.tan(cam.fov*Math.PI/360)),d-rad*.63)
   }
  }
 }
}
export const current=`
uniform sampler2D figure,figureZ;
uniform vec4 spirit,orbShield;
float flowNoise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
float coverage(vec2 uv){
 vec2 edge=min(uv,1.-uv);
 float valid=step(.0,min(edge.x,edge.y));
 return texture2D(figure,uv).r*valid;
}
vec3 chargeEdge(vec3 c){
 if(spirit.w<.001)return c;
 vec2 aspect=vec2(1.77778,1.);
 vec2 pos=(q-spirit.xy)/(spirit.z*aspect);
 if(max(abs(pos.x),abs(pos.y))>1.1)return c;
 float zd=nearClip/(1.-texture2D(depth,q).x*(1.-nearClip/8000.));
 float zf=nearClip/(1.-texture2D(figureZ,q).x*(1.-nearClip/8000.));
 float front=1.-smoothstep(.018,.123,zf-zd)*texture2D(figure,q).r;
 if(orbShield.z>.00001){
  float rr=length((q-orbShield.xy)/aspect)/orbShield.z;
  front*=1.-(1.-smoothstep(1.02,1.65,rr))*smoothstep(orbShield.w-.25,orbShield.w-.06,zd);
 }
 if(front<.001)return c;
 vec3 plate=c;
 float t=moment*.035;
 vec2 uv=pos*vec2(9.,5.)-vec2(.19,1.7)*t;
 float wave=flowNoise(uv+flowNoise(uv*.67+t)*1.6);
 float small=flowNoise(uv*2.73-vec2(t*.45,1.9*t)+wave);
 float ribbon=.68*wave+.32*small;
 float size=.044+.105*smoothstep(.29,.79,ribbon);
 vec2 curl=vec2((wave-.5)*.072,(.61-ribbon)*.15);
 float actor=coverage(q),outer=0.,inner=0.;
 // Shift the plume away from its attachment, retaining an unbroken fine edge.
 for(int j=0;j<24;j++){
  float a=float(j)*2.39996,rad=sqrt((float(j)+.45)/24.);
  vec2 offset=vec2(sin(a),cos(a))*rad;
  vec2 d=offset*size*vec2(.8,1.44)+vec2(.0,-.042)+curl;
  outer+=coverage(q+spirit.z*aspect*d);
  if(j<10)inner+=coverage(q+spirit.z*aspect*(.026*offset+.057*curl));
 }
 float plume=smoothstep(.01,.39,outer/24.)*(1.-actor);
 float rim=smoothstep(.018,.39,inner/10.)*(1.-actor);
 float inside=actor*(1.-smoothstep(.53,.99,inner/10.));
 float ember=smoothstep(.13,.34,outer/24.)*(1.-smoothstep(.29,.49,outer/24.));
 float power=min(1.,spirit.w);
 vec3 flame=mix(vec3(.012,.027,.095),vec3(.01,.245,.84),smoothstep(.31,.72,ribbon));
 flame+=vec3(.012,.245,.40)*ember;
 c=mix(c,flame,plume*power*.89);
 c+=vec3(.018,.53,1.04)*(rim*.78+inside*.39)*power;
 c+=vec3(.009,.078,.20)*plume*spirit.w;
 return mix(plate,c,front);
}
`
