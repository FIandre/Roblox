// The Butterfly Effect • iridescent blue morphos. Two articulated surfaces,
// one body and one small optical halo per animal, in four instanced draws.
function membranes(T,side){
  const pts=[],coords=[],indices=[];
  // Endpoints of the major longitudinal veins. Each interval gets a scallop.
  const upper=[
    [.019,.133],[.078,.222],[.155,.288],[.267,.354],[.370,.390],
    [.445,.398],[.479,.359],[.484,.293],[.461,.226],[.427,.162],
    [.383,.096],[.327,.045],[.249,.005],[.156,-.024],[.060,-.037]
  ];
  const lower=[
    [.155,.04],[.310,.051],[.370,-.005],[.389,-.069],[.380,-.145],
    [.349,-.213],[.298,-.262],[.228,-.290],[.178,-.344],[.146,-.295],
    [.100,-.271],[.060,-.220],[.030,-.148],[.013,-.089]
  ];
  function lobe(edges,fore){
    const steps=[0,.24,.56,.82,1];
    const K=edges.length-1;
    for(let i=0;i<K;i++){
      const s=edges[i],e=edges[i+1];
      const prev=edges[Math.max(0,i-1)],next=edges[Math.min(K,i+2)];
      const o=pts.length/3;
      for(let j=0;j<=3;j++){
        const q=j/3, wave=Math.sin(q*Math.PI);
        const arch=fore?(i>5?.019:-.005):.028;
        function coord(k){
           const p=(e[k]-prev[k])*.48, n=(next[k]-s[k])*.48;
           return ((1-q)*(1-q)*((1+2*q)*s[k]+q*p)+q*q*((3-2*q)*e[k]+(q-1)*n))*(1-arch*wave);
        }
        const X=coord(0),Y=coord(1);
        for(let k=0;k<steps.length;k++){
          const t=steps[k],root=fore?.034:-.012;
          const x=X*t, y=root*(1-t)+Y*t+(fore?.027:-.019)*t*(1-t);
          // Camber, trailing-edge curl and corrugation between adjacent veins.
          const z=(fore?.005:-.005)+.044*Math.sin(t*Math.PI)*(X+.12)
                   -.043*t*t*(1-(i+q)/K)+.004*t*wave;
          pts.push(side*x,y,z);
          coords.push(i+q,t,fore?1:0);
          if(j<3&&k<steps.length-1){
            const a=o+j*steps.length+k, b=a+1,c=a+steps.length,d=c+1;
            if(k>0)indices.push(a,c,b);
            indices.push(c,d,b);
          }
        }
      }
    }
  }
  lobe(lower,false);lobe(upper,true);
  const geometry=new T.BufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute(pts,3));
  geometry.setAttribute('wing',new T.Float32BufferAttribute(coords,3));
  geometry.setIndex(indices);
  return geometry;
}

const wingVertex=`
attribute vec3 wing;
varying vec3 field;
varying float gleam;
void main(){
    field=wing;
    mat4 pose=modelViewMatrix*instanceMatrix;
    gleam=abs(normalize(pose[2].xyz).z);
    gl_Position=projectionMatrix*pose*vec4(position,1.);
}
`;
const wingFragment=`
varying vec3 field;
varying float gleam;
float lineInk(float d, float size){
  float aa=clamp(fwidth(d)*.65,.001,.14);
  return 1.-smoothstep(size-aa,size+aa,abs(d));
}
float jewel(vec2 q){
  float radius=length(q);
  float aa=clamp(.55*fwidth(radius),.045,.75);
  return 1.-smoothstep(1.-aa,1.+aa,radius);
}
void main(){
  float t=field.y;
  float fore=field.z;
  float segment=floor(field.x), u=fract(field.x);
  float side=field.x/(13.+fore);
  float s=sin(u*3.14159265);
  float nearTip=1.-smoothstep(.1,.36,abs(side-.38));
  float edge=t-.017*s;
  float branch=.008*sin(16.*field.x+10.*t)*t*(1.-t);
  float bend=field.x+(.075+.067*sin(field.x*1.84))*sin(5.6*t)+branch;
  float vein=abs(fract(bend+.5)-.5);
  float radial=lineInk(vein,.030+.026*(1.-t));
  float fade=1.-smoothstep(.32,1.12,fwidth(field.x));
  float ring=.39+.115*nearTip+.021*sin(3.2*field.x)+.02*fore;
  float crossline=lineInk(t-ring+.014*s,.006);
  float forkDist=abs(fract(bend+(t-.52)*1.7+.5)-.5);
  float fork=lineInk(forkDist,.018)*smoothstep(.52,.61,t);
  float skirt=smoothstep(.731,.837,edge+.062*(1.-nearTip));
  float tooth=1.-smoothstep(.022,.072,side);
  float margin=max(skirt,max(tooth,smoothstep(.898,.985,side)));
  float rim=smoothstep(.970,.985,t);
  // Cobalt near the wing root, cyan into the light, deep indigo at the edge.
  float shine=.5+.5*cos(6.25*side-3.3*t+3.9*gleam);
  float pattern=clamp(.29+.42*s+.28*shine+.18*nearTip,0.,1.);
  vec3 blue=mix(vec3(.015,.078,.685),vec3(.01,.699,1.475),pattern);
  blue=mix(blue,vec3(.29,1.62,1.95),smoothstep(.06,.42,t)*(1.-smoothstep(.56,.81,t))*(.26+.69*shine));
  blue*=.42+.58*smoothstep(.0,.32,t);
  vec3 border=mix(vec3(.008,.014,.126),vec3(.032,.115,.395),shine);
  vec3 result=mix(blue,border,margin);
  float ink=max(radial,max(.63*crossline,.53*fork));
  result=mix(result,vec3(.006,.019,.122),fade*.89*ink);
  float rimLight=lineInk(edge-.734+.044*(1.-nearTip),.011);
  result+=vec3(.06,.48,.88)*rimLight*fade;
  float scallop=.035*sin(segment*2.83);
  float dot0=jewel(vec2((u-.50)/(.15+.057*nearTip),(t-.853-scallop)/(.025+.024*nearTip)));
  float dot1=jewel(vec2((u-.56)/.083,(t-.933)/.014));
  float rootPearl=jewel(vec2((u-.5)/.072,(t-.632-.018*sin(segment))/.012));
  float spots=max(dot0,max(dot1,.85*rootPearl))*smoothstep(.057,.14,side)*(1.-smoothstep(.86,.974,side));
  result=mix(result,vec3(.86,1.87,2.15),fade*spots);
  result=mix(result,vec3(.104,.855,1.34),rim*.67);
  result=mix(result,vec3(.093,.87,1.64),.58*(1.-fade));
  gl_FragColor=vec4(result,1.);
  #include <colorspace_fragment>
}
`;

function insect(T){
  const points=[],rgb=[],faces=[];
  function tube(rings,count=7){
    let base=points.length/3;
    rings.forEach(([x,y,z,r,color],i)=>{
      for(let j=0;j<count;j++){
        const theta=2*Math.PI*j/count, light=.51+.49*Math.cos(theta-.19);
        points.push(x+r*Math.sin(theta),y,z+r*Math.cos(theta));
        for(const tint of color)rgb.push(tint*(.47+.53*light));
        if(i){
          const a=base+(i-1)*count+j,b=base+(i-1)*count+(j+1)%count;
          faces.push(a,b,b+count, a,b+count,a+count);
        }
      }
    });
  }
  const blue=[.015,.052,.168], ice=[.19,1.16,1.35],night=[.004,.01,.044];
  tube([[0,-.218,.017,0,ice],[0,-.188,.014,.011,blue],
        [0,-.113,.017,.015,blue],[0,-.103,.018,.016,ice],[0,-.092,.018,.016,blue],
        [0,-.051,.024,.019,night],[0,.016,.024,.028,blue],[0,.063,.026,.024,night],
        [0,.078,.029,.012,ice],[0,.099,.029,.023,blue],[0,.116,.029,.020,night],
        [0,.126,.029,0,blue]]);
  for(const k of [-1,1]){
    tube([[.006*k,.112,.030,.003,night],[.014*k,.145,.045,.0027,blue],
          [.036*k,.183,.064,.0025,blue],[.060*k,.206,.068,.0023,blue],
          [.067*k,.217,.07,.005,ice],[.070*k,.225,.07,0,ice]],4);
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(points,3));
  g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  g.setIndex(faces);return g;
}

export function makeWings(T,scene){
  const group=new T.Group();group.name='Nixon • the butterfly effect';
  scene.add(group);
  function batch(geometry,material,label){
    const mesh=new T.InstancedMesh(geometry,material,400);
    mesh.name=label;mesh.frustumCulled=false;mesh.count=0;
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);group.add(mesh);
    return mesh;
  }
  const flight=new T.ShaderMaterial({vertexShader:wingVertex,fragmentShader:wingFragment,side:T.DoubleSide,toneMapped:false});
  const left=batch(membranes(T,-1),flight,'Left forewing and hindwing');
  const right=batch(membranes(T,1),flight,'Right forewing and hindwing');
  const body=batch(insect(T),new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,toneMapped:false}),'Body and antennae');
  const glow=batch(new T.PlaneGeometry(1.85,1.85),new T.ShaderMaterial({
    transparent:true,depthWrite:false,toneMapped:false,blending:T.AdditiveBlending,
    vertexShader:`
      varying vec2 q;
      void main(){
        q=position.xy;
        mat4 basis=modelViewMatrix*instanceMatrix;
        vec4 origin=basis[3];
        float width=length(basis[0].xyz);
        origin.xy+=position.xy*width;
        origin.z-=.076*width;
        gl_Position=projectionMatrix*origin;
      }`,
    fragmentShader:`
      varying vec2 q;
      void main(){
        float r2=dot(q,q);
        float a=.22*exp(-8.*r2)+.07*exp(-4.3*r2);
        gl_FragColor=vec4(.018,.573,.996,a*smoothstep(.0,.30,.825-r2));
      }`
  }),'Wing glow');
  const p=new T.Vector3(),v=new T.Vector3(),q=new T.Quaternion(),e=new T.Euler();
  const model=new T.Matrix4(),hinge=new T.Matrix4(),w=new T.Matrix4();
  function draw(t,list=[]){
    const n=Math.min(400,list.length);group.visible=n>0;
    for(const mesh of group.children)mesh.count=n;
    if(!n)return;
    for(let i=0;i<n;i++){
      const [x=0,y=0,z=0,size=1,yaw=0,pitch=0,roll=0,phase=0,override]=list[i];
      p.set(x,y,z);q.setFromEuler(e.set(pitch,yaw,roll,'YXZ'));v.setScalar(size);
      model.compose(p,q,v);
      body.setMatrixAt(i,model);glow.setMatrixAt(i,model);
      const stroke=6*Math.PI*t+phase;
      const fold=override??(.609+.677*Math.sin(stroke)-.093*Math.sin(2*stroke+.45));
      hinge.makeRotationY(fold).setPosition(-.014,0,0);
      left.setMatrixAt(i,w.multiplyMatrices(model,hinge));
      hinge.makeRotationY(-fold).setPosition(.014,0,0);
      right.setMatrixAt(i,w.multiplyMatrices(model,hinge));
    }
    for(const mesh of group.children)mesh.instanceMatrix.needsUpdate=true;
  }
  draw.group=group;
  return draw;
}
