// Displaced sea, breaking sheets, spray, spindrift and runoff from the M6 jaws.
// Absolute film time drives all motion, including when rendering isolated shots.
const shared=`
uniform sampler2D waterNoise;
uniform vec4 life; // seconds, intensity, emergence, visibility
uniform vec2 level; // surface height offset and world scale
float field(vec2 p){return texture2D(waterNoise,p).r;}
float coast(float depth){return 1.-exp(-.000016*depth*depth);}
`;
const swellVert=shared+`
varying vec3 local;
varying vec4 wave;
void main(){
  vec2 p=position.xz;
  float t=life.x;
  vec2 flow=p*vec2(.04,.077)+vec2(-.015,.028)*t;
  float cap=field(flow);
  float ripple=field(p*vec2(.089,.20)+vec2(.039,-.047)*t);
  float speed=3.55*t;
  float distance0=length(vec2(1.,1.25)*p);
  float radius=distance0+3.5*(cap-.5)+1.28*(ripple-.5);
  float envelope=(1.-smoothstep(5.,21.,distance0))*life.w;
  float shoulder=1.-smoothstep(2.,11.,distance0);
  float band=.5+.5*sin(1.53*radius-speed+.73*sin(.33*p.x+1.3*t));
  float crest=pow(band,4.5);
  float broken=.5+.5*cos(.72*p.x+3.18*p.y+5.2*t+6.1*ripple);
  float lift=mix(.23,1.45,smoothstep(.22,.66,cap+.21*(ripple-.5)));
  float peak=(.15*band+.60*crest+.38*broken*broken)*lift;
  float wall=shoulder*pow(.39+.81*ripple,4.)*(.86+life.z*1.56);
  float height=(.043+peak*(.26+life.y)+wall)*envelope;
  local=vec3(p.x,height,p.y);
  vec4 world=modelMatrix*vec4(local,1.);
  world.y+=level.x;
  wave=vec4(envelope,crest,shoulder,world.z);
  gl_Position=projectionMatrix*viewMatrix*world;
}`;
const swellFrag=shared+`
varying vec3 local;
varying vec4 wave;
void main(){
  float t=life.x;
  vec2 flow=local.xz*vec2(.05,.16)+vec2(.017,-.03)*t;
  float grain=field(flow*3.75+.24*field(flow));
  float froth=field(flow*1.5-.09*t+.035*grain);
  float web=field(flow*6.3+.02*t+.03*froth);
  float rough=.50*froth+.35*grain+.15*web;
  vec3 n=normalize(cross(dFdx(local),dFdy(local)));
  n*=n.y<0.?-1.:1.;
  float top=smoothstep(.31,.95,wave.y);
  float foam=smoothstep(.55,.80,rough+.18*top+.142*wave.z);
  float rim=smoothstep(.71,.9,wave.y+.19*(grain-.5))*smoothstep(.36,.64,froth);
  float streak=.28*(1.-smoothstep(.004,.038,abs(froth-.5)))*top;
  float silver=clamp(foam+.51*rim+streak,0.,1.);
  float facing=max(0.,dot(n,normalize(vec3(-.44,.45,.86))));
  vec3 c=mix(vec3(.009,.058,.136),vec3(.045,.27,.435),.45*top+.55*facing);
  c=mix(c,mix(vec3(.13,.38,.55),vec3(.74,.96,1.18),.67*facing+.33*web),silver);
  float alpha=wave.x*clamp(.24+.94*silver+.18*top+.16*wave.z,0.,1.);
  alpha*=1.-smoothstep(-16.,-13.1,wave.w);
  gl_FragColor=vec4(c,alpha);
  #include <colorspace_fragment>
}`;
const sprayVert=shared+`
attribute vec4 seed;
attribute vec4 launch;
uniform vec3 jaws[3];
varying vec2 q;
varying vec4 tint;
varying vec2 tex;
void main(){
  float t=life.x;
  vec3 center;
  vec2 size;
  float alpha=1.;
  float angle=0.;
  float water=level.x/level.y;
  float u=fract(t*(.64+.28*seed.z)+seed.y);
  float gust=.65+.35*sin(t*3.42+launch.x*8.23);
  vec2 dir=vec2(cos(launch.x),sin(launch.x));
  vec2 flatPos=dir*(launch.y+launch.z*u);
  float sparkle=.5+.5*sin(seed.x*245.+t*8.);
  #if defined(DRIP)
    int index=int(launch.x);
    vec3 origin=jaws[index];
    float lateral=launch.y;
    origin.x+=lateral*(index==1?2.12:1.35);
    origin.z+=launch.z-2.05;
    origin.y-=1.29+launch.w;
    float drop=u*u;
    center=origin;
    center.y=mix(origin.y,water-.32,drop);
    center.x+=u*(lateral*.85+.39*sin(seed.y*7.+t*1.25));
    center.z+=u*(.18+seed.z);
    size=vec2(.024+.062*seed.z,.19+u*.93)*(.66+seed.w);
    angle=.17*sin(seed.x*26.+t*1.92);
    alpha=smoothstep(.0,.23,u)*(1.-smoothstep(.88,1.,u))*
       smoothstep(.05,2.2,origin.y-water)*(.03+.78*life.z);
  #elif defined(HAZE)
    float spread=1.54+3.6*seed.w;
    center=vec3(flatPos.x,water+.12+u*(.5+life.y)*launch.w,flatPos.y*.69);
    size=vec2(spread*1.55,spread*(.49+.21*life.y));
    alpha=sin(u*3.14159)*(.07+.14*life.y)*gust;
  #else
    float power=(.21+.64*life.y+.69*life.z)*gust;
    float height=4.*u*(1.-u)*launch.w*power;
    center=vec3(flatPos.x+.42*sin(seed.x*t),water+.12+height,flatPos.y*.73);
    float peak=.066+.13*seed.z;
    size=vec2(peak*.60,peak*(.71+.96*abs(2.*u-1.)));
    angle=dir.x*(2.*u-1.)*1.17;
    alpha=smoothstep(0.,.09,u)*(1.-smoothstep(.82,1.,u))*(.38+.56*seed.w);
  #endif
  vec4 world=modelMatrix*vec4(center,1.);
  vec4 eye=viewMatrix*world;
  alpha*=life.w*(1.-smoothstep(-15.8,-13.,world.z));
  vec2 offset=position.xy*size*level.y;
  float cs=cos(angle),sn=sin(angle);
  eye.xy+=mat2(cs,sn,-sn,cs)*offset;
  gl_Position=projectionMatrix*eye;
  q=position.xy*2.;
  tex=position.xy*.46+seed.xy+vec2(t*.017,-t*.054);
  vec3 shade=mix(vec3(.23,.50,.73),vec3(.84,1.10,1.29),.23+.45*seed.w+.32*sparkle);
  tint=vec4(mix(shade,vec3(.068,.13,.25),coast(-eye.z)*.82),alpha);
}`;
const sprayFrag=shared+`
varying vec2 q;
varying vec4 tint;
varying vec2 tex;
void main(){
  float v=dot(q,q);
  #if defined(HAZE)
    float mask=(1.-smoothstep(.0,.95,v))*smoothstep(.18,.76,field(tex)+.23*(field(tex*3.)-.5));
  #else
    float mask=1.-smoothstep(.07,.91,v);
  #endif
  gl_FragColor=vec4(tint.rgb,tint.a*mask);
  #include <colorspace_fragment>
}`;
export function makeSurge(T,scene){
  const group=new T.Group();
  group.name='Sea Dweller • broken water'; group.visible=false;scene.add(group);
  const life=new T.Vector4(),level=new T.Vector2(0,1);
  const jaws=[new T.Vector3(),new T.Vector3(),new T.Vector3()];
  const ocean=scene.getObjectByName('Sea and reflection');
  let monster=scene.getObjectByName('Vorath · M6 · Sea Dweller 388890327');
  let state=212167;
  const rand=()=>((state=Math.imul(state,1664525)+1013904223>>>0)/4294967296);
  let atlas=ocean?.material.uniforms?.atlas.value;
  if(!atlas){
    const b=Uint8Array.from({length:128*128},()=>rand()*255);
    atlas=new T.DataTexture(b,128,128,T.RedFormat);
    atlas.magFilter=atlas.minFilter=T.LinearFilter;atlas.wrapS=atlas.wrapT=T.RepeatWrapping;atlas.needsUpdate=true;
  }
  const uniforms={life:{value:life},level:{value:level},jaws:{value:jaws},waterNoise:{value:atlas}};
  function surface(name,geometry,vertexShader,fragmentShader,order,defines={}){
    const mat=new T.ShaderMaterial({uniforms,defines,vertexShader,fragmentShader,
      transparent:true,depthWrite:false,depthTest:true,side:T.DoubleSide,forceSinglePass:true,toneMapped:false});
    const m=new T.Mesh(geometry,mat);m.name=name;
    m.frustumCulled=false;m.renderOrder=order;
    m.onBeforeRender=()=>{level.x=(ocean?.position.y??group.position.y)-group.position.y;};
    group.add(m);
  }
  surface('Wave crests',new T.PlaneGeometry(43,36,180,152).rotateX(-Math.PI/2),swellVert,swellFrag,-8);
  function field(mode,n,order){
    const g=new T.InstancedBufferGeometry(),quad=new T.PlaneGeometry(1,1);
    g.index=quad.index;g.setAttribute('position',quad.getAttribute('position'));
    const seeds=new Float32Array(n*4),launch=new Float32Array(n*4);
    for(let i=0;i<n;i++){
      seeds.set([rand(),rand(),rand(),rand()],4*i);
      const fan=(i%17)+1;
      const side=i%2===0?-1:1;
      const a=side>0?0:Math.PI;
      const phi=a+Math.sin(fan*7.89)*1.16+.54*(rand()-.5);
      const h=.53+3.77*rand()**1.44*(.66+.34*Math.cos(fan*2.71));
      if(mode==='DRIP')launch.set([i%3,Math.sin(fan*6.76)+.14*(rand()-.5),1.5*rand(),rand()*.62],4*i);
      else launch.set([phi,1.3+5.4*rand(),2.5+6.3*rand(),h],4*i);
    }
    g.setAttribute('seed',new T.InstancedBufferAttribute(seeds,4));
    g.setAttribute('launch',new T.InstancedBufferAttribute(launch,4));
    g.instanceCount=n;
    surface(mode,g,sprayVert,sprayFrag,order,{[mode]:1});
  }
  field('HAZE',100,-7);field('SPRAY',2450,-6);field('DRIP',850,-5);
  function update(t,x,y=-1,z=0,s=1,rise=1,rage=0,jaw=.15,flinch=0,die=0){
    group.visible=x!==undefined&&s>0;
    if(!group.visible)return;
    const step=(a,b,v)=>{const u=Math.max(0,Math.min(1,(v-a)/(b-a)));return u*u*(3-2*u)};
    const spray=step(.16,.68,rise)*(1-step(.78,1,rise));
    const swell=step(.025,.59,rise)*(1-step(.77,1,die));
    const dive=Math.sin(die*Math.PI);
    const power=.24+.36*rage+.18*jaw+.41*flinch+.62*spray+.83*dive;
    const center=-3.9+2.65*(1-rise)+1.7*rage*jaw;
    group.scale.setScalar(s);group.position.set(x,y,z+s*center);
    life.set(t,power,spray,swell);
    level.set((ocean?.position.y??y)-y,s);
    if(!monster)monster=scene.getObjectByName('Vorath · M6 · Sea Dweller 388890327');
    for(let i=0;i<3;i++){
      const pos=jaws[i];
      if(monster?.userData.mouth)monster.userData.mouth(i-1,pos).applyQuaternion(monster.quaternion);
      else pos.set((i-1)*9.2,(i===1?15:9)-28*(1-rise),i===1?10:5);
      pos.z-=center;
    }
  }
  update.group=group;
  return update;
}
