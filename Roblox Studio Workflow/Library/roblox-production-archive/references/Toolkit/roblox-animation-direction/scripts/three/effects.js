// Harbor light effects. Stateless particle times allow rendering out of order.
// All light sources, streaks and shock fronts share three instanced draws.
export function makeEffects(T,scene) {
  const root=new T.Group();
  root.name='Harbor • transient light';
  scene.add(root);
  const vert=`
    attribute vec4 tint;
    varying vec4 colorPass;
    varying vec2 uvPass;
    void main(){
      colorPass=tint;
      uvPass=position.xy;
      #if defined(STREAK)
        vec4 P=modelViewMatrix*vec4(instanceMatrix[3].xyz,1.);
        vec4 Q=modelViewMatrix*vec4(instanceMatrix[0].xyz,1.);
        vec2 dir=Q.xy*P.z-P.xy*Q.z;
        float len=length(dir);
        vec2 side=len>.000001?vec2(-dir.y,dir.x)/len:vec2(0.,1.);
        vec4 vertex=mix(P,Q,.5+position.x);
        vertex.xy+=side*position.y*instanceMatrix[1].x*3.45;
        gl_Position=projectionMatrix*vertex;
      #elif defined(RING)
        gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
      #else
        vec4 vertex=modelViewMatrix*vec4(instanceMatrix[3].xyz,1.);
        vertex.xy+=position.xy*instanceMatrix[0].x;
        gl_Position=projectionMatrix*vertex;
      #endif
    }
  `;
  const frag=`
    varying vec4 colorPass;
    varying vec2 uvPass;
    void main(){
      float a;
      vec3 color=colorPass.rgb;
      #if defined(STREAK)
        float d=abs(uvPass.y*2.);
        float ends=(1.-smoothstep(.39,.5,abs(uvPass.x)));
        float core=exp(-25.*d*d);
        a=(.7*core+.32*exp(-4.*d*d))*ends;
        color=mix(color,vec3(1.),core*.24);
      #elif defined(RING)
        float dist=length(uvPass)*2.32;
        float aa=min(.08,max(.002,fwidth(dist)));
        float offset=dist-1.;
        float band=1.-smoothstep(.008-aa,.013+aa,abs(offset));
        float echo=1.-smoothstep(.002-aa,.006+aa,abs(offset+.079));
        a=.89*band+.28*exp(-301.*offset*offset)+.2*echo;
        a+=.115*smoothstep(.72,1.,dist)*(1.-smoothstep(1.,1.034,dist));
        color=mix(color,vec3(1.),.39*band);
      #else
        vec2 uv=2.*uvPass;
        float r=dot(uv,uv);
        float core=exp(-80.*r);
        a=(.58*core+.35*exp(-14.*r)+.24*exp(-4.5*r))*(1.-smoothstep(.72,1.,r));
        color=mix(color,vec3(1.),core*.29);
      #endif
      gl_FragColor=vec4(color,clamp(colorPass.a*a,0.,1.));
      #include <colorspace_fragment>
    }
  `;
  function pool(name,kind,capacity) {
    const geo=new T.PlaneGeometry(1,1);
    const tone=new T.InstancedBufferAttribute(new Float32Array(capacity*4),4);
    geo.setAttribute('tint',tone);
    const mat=new T.ShaderMaterial({defines:{[kind]:1},
       vertexShader:vert,fragmentShader:frag,
       depthWrite:false,depthTest:true,transparent:true,blending:T.AdditiveBlending,
       side:T.DoubleSide,toneMapped:false,forceSinglePass:true});
    const mesh=new T.InstancedMesh(geo,mat,capacity);
    mesh.name=name; mesh.frustumCulled=false;mesh.count=0;
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
    tone.setUsage(T.DynamicDrawUsage);
    root.add(mesh);
    return {mesh,tone,capacity,count:0};
  }
  const lights=pool('Light and embers','BILLBOARD',2400),
        sparks=pool('Motion and sparks','STREAK',3600),
        circles=pool('Shock fronts','RING',120);
  const batches=[lights,sparks,circles];
  const matrix=new T.Matrix4(),rgb=new T.Color(),colorTable=new Map();
  function put(pool,color,opacity) {
    if(pool.count>=pool.capacity||!(opacity>0))return;
    let tint=colorTable.get(color);
    if(!tint){
      rgb.setHex(color);
      tint=[rgb.r,rgb.g,rgb.b];
      if(colorTable.size<256)colorTable.set(color,tint);
    }
    const n=pool.count++;
    pool.mesh.setMatrixAt(n,matrix);
    pool.tone.setXYZW(n,tint[0],tint[1],tint[2],opacity);
  }
  function start(t){
    for(const batch of batches)batch.count=0;
  }
  function finish(){
    for(const {mesh,tone,count} of batches){
      mesh.visible=count>0;mesh.count=count;
      if(!count)continue;
      mesh.instanceMatrix.needsUpdate=true;tone.needsUpdate=true;
    }
  }
  function glow([x,y,z],color,diameter,opacity=1) {
    if(!(diameter>0&&opacity>0))return;
    matrix.makeScale(diameter,diameter,diameter).setPosition(x,y,z);
    put(lights,color,opacity);
  }
  function trail([x,y,z],[xx,yy,zz],color,width=.06,opacity=1){
    if(!(width>0&&opacity>0))return;
    // These columns contain the end point, width and start point for the shader.
    matrix.set(xx,width,0,x, yy,1,0,y, zz,0,1,z, 0,0,0,1);
    put(sparks,color,opacity);
  }
  function ring([x,y,z],color,radius,opacity=1,vertical=false){
    if(!(radius>0&&opacity>0))return;
    const d=radius*2.32;
    if(vertical)matrix.makeScale(d,d,d);
    else matrix.set(d,0,0,0, 0,0,-d,0, 0,d,0,0, 0,0,0,1);
    matrix.setPosition(x,y,z);
    put(circles,color,opacity);
  }
  const tip=[0,0,0],tail=[0,0,0],tau=2*Math.PI;
  function burst(origin,color,age,radius=5,count=32){
    if(!(age>=0&&age<.85&&radius>0&&count>0))return;
    const [x,y,z]=origin, clock=age/.85;
    const flash=Math.exp(-age*15);
    glow(origin,color,radius*(.62+1.1*clock),2.9*flash);
    let seed=(color^0x2f17d75^Math.imul(count,127))>>>0;
    function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
    for(let i=0;i<Math.min(count,1800);i++){
      const a=tau*random(),up=1.77*random()-.77;
      const horizontal=Math.sqrt(Math.max(0,1-up*up));
      const speed=radius*(.28+.72*random()),life=.55+.45*random(),shine=.59+.41*random();
      const k=clock/life;
      if(k>=1)continue;
      const u=1-(1-k)*(1-k), lag=.025+.092*(1-k), b=Math.max(0,k-lag);
      const xb=Math.cos(a)*horizontal*speed, yb=up*speed,zb=Math.sin(a)*horizontal*speed;
      const v=b*(2.-b), fall=radius*.46;
      tip[0]=x+xb*u;tip[1]=y+yb*u-fall*k*k;tip[2]=z+zb*u;
      tail[0]=x+xb*v;tail[1]=y+yb*v-fall*b*b;tail[2]=z+zb*v;
      const fade=Math.min(1,(1.-k)*1.85)*shine;
      trail(tail,tip,color,radius*(.004+.009*shine)*(1-.65*k),fade);
      glow(tip,color,radius*(.034+.068*shine)*(1-.44*k),fade*.96);
    }
  }
  return {start,finish,glow,burst,ring,trail,group:root};
}
