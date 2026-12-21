// Particles originate on the actual Studio meshes in their posed world positions.
export function makeDust(T,scene){
 const batch=[]
 let active=0,seed=62719
 const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 const count=1750
 function newDust(){
  const geom=new T.BufferGeometry()
  const pos=new T.BufferAttribute(new Float32Array(count*3),3),noise=new T.BufferAttribute(new Float32Array(count*4),4)
  for(let i=0;i<count;i++)noise.setXYZW(i,rand(),rand(),rand(),rand())
  geom.setAttribute('position',pos);geom.setAttribute('noise',noise)
  const uniforms={tint:{value:new T.Color()},time:{value:0},height:{value:1280}}
  const mat=new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,vertexShader:`
   attribute vec4 noise;uniform float time,height;varying float a,smoke;
   void main(){
    float f=clamp((time-noise.x*.115)/1.37,0.,1.);
    float ang=6.28318*noise.y, climb=2.*noise.z-.68;
    float speed=1.25+noise.w*4.8,rad=speed*(1.-pow(1.-f,4.));
    vec3 p=position+vec3(cos(ang),climb,sin(ang))*rad*vec3(.91,.62,.82);
    p+=vec3(-1.9*f*f+sin(ang+7.*f)*f,2.3*f*f+f*.35*sin(ang*2.+f*8.),0.);
    p.y=max(.05,p.y);
    smoke=step(.91,noise.x);
    a=(1.-smoothstep(.23+.3*noise.z,1.,f))*mix(.88,.11,smoke);
    vec4 q=modelViewMatrix*vec4(p,1.);
    gl_Position=projectionMatrix*q;
    gl_PointSize=max(1.,height*projectionMatrix[1][1]*mix(.027+.065*noise.z,.54+.85*f,smoke)*(1.-.46*f)/max(.1,-q.z));
   }`,fragmentShader:`
   uniform vec3 tint;varying float a,smoke;
   void main(){
    float d=length(gl_PointCoord-.5)*2.;
    float edge=1.-smoothstep(mix(.35,0.,smoke),1.,d);
    gl_FragColor=vec4(tint*(1.65-.84*smoke)+vec3(.08)*(1.-smoke),edge*edge*a);
    #include <colorspace_fragment>
   }`})
  let obj=new T.Points(geom,mat)
  obj.frustumCulled=false;obj.renderOrder=3;scene.add(obj)
  return {obj,pos,uniforms}
 }
 function dust(root,tint,age){
  if(age<0)return
  root.visible=false
  if(age>1.5)return
  const {obj,pos,uniforms}=batch[active]??(batch[active]=newDust())
  obj.visible=true;uniforms.tint.value.set(tint);uniforms.time.value=age
  active++
  let parts=[]
  root.updateMatrixWorld(true)
  root.traverse(o=>{if(o.isMesh)parts.push(o)})
  const p=new T.Vector3(),v=new T.Vector3(),w=new T.Vector3()
  seed=14693
  for(let i=0;i<count;i++){
   let m=parts[Math.floor(rand()*parts.length)],g=m.geometry.attributes.position
   let j=3*Math.floor(rand()*g.count/3),a=Math.sqrt(rand()),b=rand()
   p.fromBufferAttribute(g,j);v.fromBufferAttribute(g,j+1);w.fromBufferAttribute(g,j+2)
   p.multiplyScalar(1-a).addScaledVector(v,a*(1-b)).addScaledVector(w,a*b).applyMatrix4(m.matrixWorld);pos.setXYZ(i,p.x,p.y,p.z)
  }
  pos.needsUpdate=true
 }
 return {dust,clearDust:h=>{active=0;batch.forEach(({obj,uniforms})=>{obj.visible=false;uniforms.height.value=h})}}
}
