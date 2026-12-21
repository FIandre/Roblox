import * as T from './three.js'
import {trace,current} from './current09.js'
export function finish(renderer,w,h){
 const plate=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:2}), glow=new T.WebGLRenderTarget(w>>2,h>>2,{type:T.HalfFloatType,depthBuffer:false})
 plate.depthTexture=new T.DepthTexture(w,h,T.UnsignedIntType)
 const screen=new T.Scene, eye=new T.Camera(), uniforms={radius:{value:0},impactFov:{value:0},nearClip:{value:.09},negative:{value:0},star:{value:0},detonate:{value:0},sun:{value:0},pan:{value:0},aura:{value:0},depth:{value:plate.depthTexture},focus:{value:0},style:{value:0},pic:{value:plate.texture},halo:{value:glow.texture},px:{value:new T.Vector2(1/w,1/h)},shock:{value:0},blur:{value:0},origin:{value:new T.Vector2(.5,.5)},ink:{value:0},flash:{value:0},moment:{value:0},tone:{value:new T.Color()},fade:{value:0},white:{value:0}}
 const vs='varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}'
 const head='uniform sampler2D pic;uniform vec2 px;varying vec2 q;'
 function mat(fragmentShader){return new T.ShaderMaterial({vertexShader:vs,uniforms,fragmentShader:head+fragmentShader,depthTest:false,depthWrite:false})}
 let glowmat=mat(`
 void main(){vec3 s=vec3(0.);
 for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
 vec3 a=texture2D(pic,q+px*vec2(i,j)*3.).rgb;
 s+=min(a,vec3(5.))*smoothstep(.68,2.1,max(a.r,max(a.g,a.b)));}gl_FragColor=vec4(s/25.,1.);}`)
 const exposeSpirit=trace(renderer,w,h,uniforms)
 let grade=mat(`
 uniform sampler2D depth;uniform float radius,impactFov;uniform float nearClip,focus,style,pan,aura,sun,star,negative,detonate; uniform sampler2D halo;uniform float shock,blur,ink,flash,moment,white,fade;uniform vec2 origin;uniform vec3 tone;
 float hash(vec2 p){vec3 x=fract(vec3(p.xyx)*.1031);x+=dot(x,x.yzx+33.33);return fract((x.x+x.y)*x.z);}
 ${current}
 vec3 g(vec2 p){return sqrt(max(vec3(.0),min(texture2D(pic,p).rgb,vec3(3.))));}
 float l(vec3 c){return dot(c,vec3(.245,.64,.115));}
 void main(){
 vec2 d=q-origin,s=d*vec2(.5625,1.);float dist=length(s),gr=hash(gl_FragCoord.xy+floor(moment+.5));
 float z=nearClip/(1.-texture2D(depth,q).x*(1.-nearClip/8000.));float coc=clamp((1.-focus/z)*min(.016,.010/max(.31,focus*.38)),0.,.013);vec3 c=g(q),edge=c;float hi=l(c),lo=hi;vec3 mn=c;
 vec2 dd=px*clamp(.0011/px.y,1.0,1.85);
 for(int i=0;i<8;i++){float a=float(i)*.78539816;vec3 o=g(q+vec2(cos(a),sin(a))*dd);mn=min(mn,o);hi=max(hi,l(o));lo=min(lo,l(o));edge+=o;}
 float line=smoothstep(.095,.44,hi-lo);
 c=mix(c,mix(mn,c,.18),.46*line);c=mix(c,edge/9.,.493);
 vec3 silk=vec3(0.);
 for(int i=0;i<12;i++){float a=2.4*float(i);silk+=g(q+dd*(.54+.73*sqrt(float(i)))*vec2(cos(a),sin(a)));}
 c=mix(c,silk/12.,.199+.079*smoothstep(.35,1.,l(c))); if(coc>.0004){vec3 sc=vec3(0.);float count=0.;for(int j=0;j<18;j++){float an=float(j)*2.39996;vec2 uv=q+vec2(1.77778*cos(an),sin(an))*sqrt(float(j)/18.)*coc;float w=step(.9*focus,nearClip/(1.-texture2D(depth,uv).x*(1.-nearClip/8000.)));sc+=g(uv)*w;count+=w;}c=mix(c,sc/max(count,1.),smoothstep(.0004,.002,coc)*.935);}
 if(pan>.001){vec3 sw=vec3(0.);for(int i=0;i<21;i++){float k=(float(i)+gr)/21.-.5;sw+=g(q+vec2(.36,.035)*k*pan);} c=mix(c,sw/21.,min(.98,pan*2.));}
 if(blur>.001){vec3 streak=vec3(0.);for(int i=0;i<10;i++){float k=(float(i)+gr)/10.;streak+=g(q-d*k*blur*.205);}
 c=mix(c,streak*.1,.76*smoothstep(.04,.39,dist)*min(blur*4.,1.));}
 // Defocus and a high-key double image resolve independently after the beam.
 if(moment>=610.&&moment<662.){
   float lag=1.-smoothstep(620.,656.,moment);
   float blurRadius=.002+.022*lag*lag;
   vec2 shift=lag*vec2(.142+.025*sin(.29*moment),-.056);
   vec3 eye=vec3(0.),ghost=vec3(0.);
   for(int i=0;i<27;i++){
     float a=2.4*float(i);
     vec2 o=vec2(1.77778*cos(a),sin(a))*blurRadius*sqrt((float(i)+.5)/27.);
     eye+=g(q+o);
     ghost+=g(q+shift+.43*o);
   }
   eye*=vec3(.84,.94,1.12)/27.;ghost*=vec3(1.15,.93,.81)/27.;
   vec3 back=mix(eye,ghost,.455*lag);
   c=mix(c,back,lag);c+=.25*lag*max(0.,l(ghost)-l(eye))*vec3(.2,.8,1.);
 }
 if(moment>69.&&moment<94.){
  float gust=exp(-pow(abs(moment-81.)/5.,2.));
  float ray=atan(s.y,s.x)*56.;
  float j=hash(vec2(floor(ray),floor(moment*.24)));
  float w=1.-smoothstep(.008,.078,abs(fract(ray)-.5));
  float t=fract(j+moment*.093);
  c+=vec3(.8,.94,1.)*gust*smoothstep(.09,.49,dist)*w*step(.63,j)*exp(-abs(dist-t*.65)*12.)*.78;
 }
 vec3 b=vec3(0.);for(int i=0;i<16;i++){float a=float(i)*2.39996;vec2 uv=q+vec2(cos(a),sin(a))*sqrt(float(i))*.005*vec2(1.78,1.);b+=texture2D(halo,uv).rgb;}
 c+=min(b/16.,vec3(2.))*.202; c=(c-.40)*1.115+.40; c=mix(vec3(l(c)),c,1.205);
 float shade=1.-smoothstep(.10,.58,l(c));
 c+=vec3(.018,.032,.078)*shade;
 c=mix(c,c*vec3(.87,.923,.992),.74*shade);
 c=max(c,vec3(.008,.012,.026));
 c=c/(.87+max(c-.56,vec3(0.))*.5);
 c*=1.-(.23+.48*shock)*smoothstep(.14,.7,length((q-.5)*vec2(.945,1.)));
 c=mix(c,c*vec3(1.02,.72,1.19)+vec3(.014,0.,.03),aura);
 c=chargeEdge(c);
 // Draw down the light around the roof. Keep blue fire, the seal and
 // the centre of the composition readable as the ceremony takes over.
 if(moment>=360.&&moment<591.){
  float deep=smoothstep(360.,504.,moment)*(1.-smoothstep(515.,591.,moment));
  float edgeShade=smoothstep(.095,.635,length((q-.5)*vec2(.99,1.)));
  float guard=smoothstep(.39,1.15,max(c.g,c.b)*.88-min(c.r,c.g)*.54);
  c*=mix(vec3(1.),vec3(.13,.16,.24),deep*edgeShade*(1.-.72*guard));
 }
 c+=flash*(.18+tone*.45)*exp(-dist*4.);
 if(ink>0.){
 float a=atan(s.y,s.x);float ray=hash(vec2(floor(290.*a),moment));float ring=abs(dist-(ink>.8?.18:.278));
 float whiteEdge=smoothstep(.22,.56,hi-lo)*.97+smoothstep(.88,1.4,hi)*.85;
 float rays=smoothstep(.944,.999,ray)*smoothstep(.05,.38,dist);
 vec3 neg=vec3(.004,.008,.016)+vec3(.99,1.,1.)*(whiteEdge+1.-smoothstep(.002,.006,ring)+rays+exp(-dist*60.));
 c=mix(c,neg+tone*(1.-ink)*.5,ink);}
 if(style>0.001){
 vec3 mono=mix(vec3(.046,.013,.11),vec3(1.,.966,1.),smoothstep(.10,.82,l(c)));
 c=mix(c,mono*(1.-smoothstep(.095,.64,hi-lo)*.7),style);}
 if(sun>.001){
 vec2 dv=(q-origin)*vec2(.5625,1.);float rad=length(dv);
 c+=sun*vec3(.87,.97,1.)*(exp(-rad*6.)*.83+exp(-rad*33.)+exp(-abs(dv.y)*175.-rad*3.)*.37);
 for(int j=1;j<5;j++){float m=float(j);vec2 a=dv-(vec2(.5)-origin)*vec2(.5625,1.)*(.8+m*.46);float d2=length(a);
 c+=sun*mix(vec3(.67,.79,1.),vec3(.52,1.,.82),.5+.5*cos(m*1.9))*.139*(1.-smoothstep(.017*m,.021*m,d2));}
 }
 if(detonate>0.){
  float a=atan(s.y,s.x);
  // Irregular, travelling ridges of light break up the rim.
  float phase=moment-1584.;
  float arc=a+.111*sin(3.*a+.055*phase)+.037*sin(8.*a-.11*phase);
  float wave=1.+.032*sin(9.*arc+phase*.14)+.019*sin(27.*a-phase*.126+2.1*sin(11.*arc+.14*phase))+.016*cos(4.*a-.08*phase);
  float reach=dist/(wave*detonate);
  float flare=exp(-abs(s.x)*26.-dist*3.)*.56+exp(-abs(s.y)*110.-dist*5.)*.49;
  float wings=pow(max(0.,sin(11.*arc+.043*moment)+.22*cos(43.*a)),9.)*.12;
  // Closer facades retain their local value as the dome swells behind them.
  vec3 face=g(q);
  float shadows=1.-smoothstep(.57,.87,min(face.r,min(face.g,face.b)));
  float towers=(1.-smoothstep(.84,.96,z/focus))*shadows;
  // Translucent dust in front of the shell must not replace the sphere with
  // an opaque disc. Read geometry from depth, independently of sprite colour.
  float rad=nearClip/(1.-texture2D(depth,q).x*(1.-nearClip/8000.));
  float side=dist/.5625*2.*tan(radians(impactFov)*.5)*.5625;
  float delta=focus*focus-(1.+side*side)*(focus*focus-radius*radius);
  if(delta>0.){
    float frontZ=(focus-sqrt(delta))/(1.+side*side);
    towers*=1.-smoothstep(frontZ-3.,frontZ-.3,rad);
  }
  float front=1.-smoothstep(.02,.21,abs(reach-1.05));
  float outside=smoothstep(.86,2.48,reach);
  vec3 city=c*mix(vec3(1.16,.47,1.),vec3(.35,.27,.49),outside);
  c=city+vec3(1.,.004,.54)*(.73*flare+exp(-reach*reach*1.49)*1.19+wings*exp(-reach)+.11*front);
  c+=vec3(1.18,1.04,1.16)*(1.-smoothstep(.56,1.03,reach))*.94;
  c=mix(c,min(city,vec3(.47,.14,.41))+vec3(.075,.009,.10)*exp(-reach),.98*towers*(1.-smoothstep(1641.,1733.,moment)*.71));
 }
 if(star>.001){
  float tilt=.40*negative;vec2 a=abs(mat2(cos(tilt),sin(tilt),-sin(tilt),cos(tilt))*s);
  a.x*=1.16;
  a*=1.+.89*negative;
  float y=length(a);
  
  float rr=(a.x*a.y*139.+y*1.18)/star;
  float strength=1.-smoothstep(.19,.43,rr);
  float trail=exp(-rr*4.);
  if(negative>0.){
    vec3 reversed=vec3(1.025,1.06,.88)-clamp(c,0.,1.)*vec3(1.23,.67,.97);
    reversed=mix(reversed,reversed.ggg*vec3(.22,1.,.75),.14);
    float front=.097+.031*(moment-1770.);
    reversed*=1.-.28*exp(-abs(dist-front)*52.);
    reversed=mix(reversed,vec3(0.,.08,.28),clamp(2.5*trail+strength*.54,0.,1.));
    reversed=mix(reversed,vec3(.004,.002,.022),strength);
    c=mix(c,reversed,negative);
  }else{
    c=mix(c,vec3(.52,.18,.39),.34)+vec3(.89,.1,.56)*exp(-dist*12.)*.55;
    c+=vec3(1.,.37,.61)*trail*2.24+vec3(1.,.92,.93)*strength;
  }
 }
 // Carry the underside of the incoming viaduct across the camera cut.
 // Its trailing edge drops out of frame while the next street moves in.
 if(moment>240.&&moment<248.){
   float opening=(moment-241.)/6.;
   float edgeAt=1.21-opening*1.55-.13*q.x-.14*opening*q.x;
   float loss=1.-smoothstep(edgeAt-.065,edgeAt+.065,q.y);
   vec3 soffit=vec3(.112,.111,.275)+.022*(1.-dist);
   c=mix(c,soffit,loss);
 }
 c+=(gr-.5)*.020;gl_FragColor=vec4(mix(c,vec3(1.),white)*(1.-fade),1.);
 }`)
 const plane=new T.Mesh(new T.PlaneGeometry(2,2),grade);plane.frustumCulled=false;screen.add(plane)
 // Integrate the shutter in a separate half-float buffer. Each sample
 // includes moving geometry and a fresh depth and lighting pass.
 let sampleBuffer,sumBuffer,add,resolve
 function exposureBuffers(){
  const opts={type:T.HalfFloatType,depthBuffer:false}
  sampleBuffer=new T.WebGLRenderTarget(w,h,opts)
  sumBuffer=new T.WebGLRenderTarget(w,h,opts)
  add=new T.ShaderMaterial({vertexShader:vs,depthTest:false,depthWrite:false,
   transparent:true,blending:T.AdditiveBlending,
   uniforms:{src:{value:sampleBuffer.texture},weight:{value:1}},
   fragmentShader:`varying vec2 q;uniform sampler2D src;uniform float weight;
   void main(){vec3 c=clamp(texture2D(src,q).rgb,0.,1.);gl_FragColor=vec4(c*c*weight,1.);}`})
  resolve=new T.ShaderMaterial({vertexShader:vs,depthTest:false,depthWrite:false,
   uniforms:{src:{value:sumBuffer.texture}},
   fragmentShader:`varying vec2 q;uniform sampler2D src;
   void main(){gl_FragColor=vec4(sqrt(max(texture2D(src,q).rgb,vec3(0.))),1.);}`})
 }
 return (scene,cam,e,sample)=>{
 renderer.setRenderTarget(plate);renderer.render(scene,cam)
 exposeSpirit(scene,cam,e)
 uniforms.radius.value=e.impact?.[3]||0; uniforms.impactFov.value=cam.fov; uniforms.nearClip.value=cam.near; uniforms.star.value=e.star||0; uniforms.negative.value=e.negative||0;uniforms.detonate.value=e.detonate||0;uniforms.sun.value=e.sun||0;uniforms.pan.value=e.pan||0;uniforms.aura.value=e.aura||0;uniforms.focus.value=e.focus;uniforms.style.value=e.style||0;uniforms.fade.value=e.fade||0;let p=new T.Vector3(...e.point).project(cam)
 uniforms.origin.value.set(.5+(e.flash||e.sun||e.negative?Math.max(-.38,Math.min(.38,.5*p.x)):0),.5+(e.flash||e.sun||e.negative?Math.max(-.38,Math.min(.38,.5*p.y)):0))
 for(let k of ['shock','ink','blur','white','flash','moment'])uniforms[k].value=e[k]
 uniforms.tone.value.set(e.tint)
 renderer.setRenderTarget(glow);plane.material=glowmat;renderer.render(screen,eye)
 if(sample&&!sampleBuffer)exposureBuffers()
 renderer.setRenderTarget(sample?sampleBuffer:null);plane.material=grade;renderer.render(screen,eye)
 if(!sample)return
 renderer.setRenderTarget(sumBuffer)
 renderer.autoClear=false
 if(sample.first)renderer.clear()
 add.uniforms.weight.value=sample.weight
 plane.material=add;renderer.render(screen,eye)
 renderer.autoClear=true
 if(sample.last){
  renderer.setRenderTarget(null);plane.material=resolve;renderer.render(screen,eye)
 }
 }
}
