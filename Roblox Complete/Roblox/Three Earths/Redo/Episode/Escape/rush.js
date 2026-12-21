import * as T from 'three'
import {V,load} from './library.js'
import {clone} from 'three/addons/utils/SkeletonUtils.js'
import {keys} from './keys.js'
import {stage,S,M,D} from './stage-ny.js'

// The light is measured in the plane of the imported lens. The flare is additive
// on the viewport only. No mesh in the city is substituted or resized.
function discharge(ctx){
 const {r,cam}=ctx,screen=new T.Scene(),flat=new T.OrthographicCamera(-1,1,1,-1,0,2)
 const uniforms={inv:{value:cam.projectionMatrixInverse},eye:{value:cam.matrixWorld},
   gain:{value:0},flash:{value:0},time:{value:0},wash:{value:0},fog:{value:0},lens:{value:0}}
 const mat=new T.ShaderMaterial({depthTest:false,depthWrite:false,transparent:true,blending:T.AdditiveBlending,uniforms,
 vertexShader:`varying vec2 u;void main(){u=position.xy;gl_Position=vec4(u,0.,1.);}`,
 fragmentShader:`
 varying vec2 u;uniform mat4 inv,eye;uniform float time,gain,flash,wash,fog,lens;
 void main(){
   vec3 d=normalize(mat3(eye)*(inv*vec4(u,1.,1.)).xyz);
   vec3 a=normalize(vec3(0.,.9981315136,.06110192835));
   vec3 w=eye[3].xyz-vec3(-.00162869,33.47753,.39708);
   float b=dot(d,a),h=dot(w,a),p=(b*h-dot(w,d))/max(.0001,1.-b*b);
   float y=h+p*b,r=length(w+p*d-y*a);
   float flashSize=3.0+flash*1.5+.32*sin(time*1.71)+.13*sin(y*1.5-time*4.);
   float x=r/flashSize;
   float core=(1.-smoothstep(.51,1.02,x))*(1.1+.13*sin(r*16.+time-2.*y));
   float tail=exp(-x*x*.48);
   float fringe=exp(-90.*(x-1.18)*(x-1.18))*.62+exp(-160.*(x-1.35)*(x-1.35))*.37;
   float base=smoothstep(-.43,1.,y);
   if(b<-.0001&&h>0.){
     float rad=length(w-d*h/b);
     base=max(base,1.-smoothstep(3.45,4.15,rad));
   }
   vec3 c=gain*step(0.,p)*base*(vec3(1.,1.,.96)*core+vec3(1.,.62,.028)*(tail+fringe));
   float dist=length(w-d*dot(w,d));
   float forward=step(dot(w,d),0.);
   c+=forward*vec3(1.,.66,.035)*((lens+gain*.39)*exp(-dist*dist*.018)+flash*exp(-dist*dist*.002)*.68);
   c+=vec3(1.,.83,.44)*flash*.165;
   float rays=.76+.21*u.y+.08*sin(u.x*2.6+u.y*.8);
   c+=vec3(1.0,.766,.114)*wash*rays+vec3(.87,.80,.68)*fog*(.84+.12*u.y);
   gl_FragColor=vec4(c,1.);
 }`})
 screen.add(new T.Mesh(new T.PlaneGeometry(2,2),mat))
 return (time,gain,flash,wash,fog,lens)=>{
   for(const [k,v] of Object.entries({time,gain,flash,wash,fog,lens}))uniforms[k].value=v
   if(gain+flash+wash+fog+lens>0){r.autoClear=false;r.render(screen,flat);r.autoClear=true}
 }
}
function fire(ctx,f){
 const {cam,at,key,glint,bounce,set,rings,place,plant,ground,pose}=ctx
 const t=f-4308,dt=t-12,hit=dt<0?0:Math.exp(-dt*.31)
 const surge=S(4308,4319,f)
 rings.power(990+2.2*t+.034*t*t)
 const bands=set.cannon.getObjectByName('Object_3').material
 bands[1].emissiveIntensity=.84+.46*surge+.35*hit
 bands[2].emissiveIntensity=1.22+.38*surge+.45*hit
 set.lens.material.emissiveIntensity=1.6+.72*surge+1.3*hit
 place(1.15,ground(1.15,16.7),16.7,1,6,0,2.8)
 pose([[11,2,-3],[-16,18,7],[-60,-8,-12],[6,5,12],[0,0,-3],[0,0,4]])
 rootUpdate()
 function rootUpdate(){ctx.root.updateMatrixWorld(true);plant()}
 const [x,y,z,aim,fov,roll]=keys([
   [4306,-9,50,16,32.18,52,-6],[4314,-13,46,22,32.8,51,-3],
   [4319,-15.7,43.4,26,33.6,51,-1],[4322,-18,42.7,30,36.24,55,1],
   [4334,-26.6,41.35,41.1,40.3,53,3]],f)
 at([x+.25*hit*Math.sin(dt*2),y+.47*hit*Math.cos(dt*2.5),z],[0,aim+.3*hit,.51],fov,roll*D)
 bounce.position.set(2,36,3);bounce.intensity=27+48*surge+155*hit
 glint(-2,34,5,70+61*surge+290*hit)
 key.intensity=55;key.position.set(-7,30,6)
 return [dt,dt>=0?1:0,hit,0,0,.12+.15*surge]
}
export async function setup(opts){
 const shot=new URLSearchParams(location.search).get('shot')
 const ctx=await stage(opts),{r,scene,cam}=ctx,light=discharge(ctx)
 const run=shot==='Escape'?await flight(ctx):null
 return {draw(f){
   let fx
   if(shot==='Fire'&&f>=4308&&f<=4331)fx=fire(ctx,f)
   else if(shot==='Escape'&&f>=3360&&f<=3539)fx=run(f)
   else throw Error('Wrong range')
   r.render(scene,cam);light(...fx)
 }}
}

// S19 is the existing white spray used in the basin. Keep the skinned meshes
// intact, using the thin edges of the spray for the hatch and impact vapor.
async function plumes(scene){
 const template=await load('S19')
 const cloud=Array.from({length:9},(_,i)=>{
   const obj=clone(template),materials=[]
   obj.traverse(m=>{
     if(!m.isMesh)return
     const mat=m.material=m.material.clone()
     Object.assign(mat,{transparent:true,depthWrite:false,side:T.DoubleSide,forceSinglePass:true})
     if(mat.emissive)mat.emissive.setRGB(.31,.25,.185)
     mat.alphaTest=.002;m.frustumCulled=false;m.castShadow=m.receiveShadow=false
     materials.push(mat)
   })
   scene.add(obj)
   return (pos,dir,h,spin,opacity)=>{
     obj.visible=opacity>.002
     if(!obj.visible)return
     obj.position.copy(pos);obj.scale.setScalar(h/11.278)
     obj.quaternion.setFromUnitVectors(V(0,1,0),dir.normalize());obj.rotateY(spin)
     for(const m of materials)m.opacity=opacity
   }
 })
 return f=>{
   for(let i=0;i<cloud.length;i++){
     const a=i*2.39996,dx=Math.cos(a),dz=Math.sin(a)
     if(f<3470){
       const t=((f-3360)*.026+i*.283)%1,h=Math.sin(t*Math.PI)
       const density=(1-S(3395,3407,f))*.185+S(3439,3448,f)*(1-S(3451,3465,f))*.085
       const dir=V(.62*dx,.64+.46*dz,1.1-.46*dz)
       const p=V(.81*dx,11.95+.8*dz,11.99).addScaledVector(dir,.64*t)
       cloud[i](p,dir,1.4+4.25*t,a+t,h*density)
     }else{
       const t=M(0,1,S(3470,3488+i%3,f))
       const p=V(1.15+dx*(.84+1.75*t),.28,16.7+dz*(.48+t))
       cloud[i](p,V(dx,.095+.28*t,dz),.76+1.56*t,a+t*.23,.26*(1-t))
     }
   }
 }
}
async function flight(ctx){
 const {r,scene,cam,set,rings,pose,place,root,b,head,plant,ground,at,key,bounce,glint,lights,data}=ctx
 const deck=ground(1.15,16.7),air=await plumes(scene)
 const power=ctx.point(0xffa008,2.18)
 const start=root.position.clone(),bands=set.cannon.getObjectByName('Object_3').material
 const unlit=scene.fog?.density
 const wave={value:8}
 data.support.traverse(m=>{
   if(!m.isMesh)return
   const mat=m.material=m.material.clone()
   mat.onBeforeCompile=sh=>{
     sh.uniforms.wave=wave
     sh.vertexShader="varying float lineZ;\n"+sh.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      lineZ=(modelMatrix*vec4(transformed,1.)).z;`)
     sh.fragmentShader="varying float lineZ;uniform float wave;\n"+sh.fragmentShader.replace('#include <emissivemap_fragment>',`
      #include <emissivemap_fragment>
      float diff=lineZ-wave;
      totalEmissiveRadiance+=vec3(1.,.5,.013)*(.65*(1.-smoothstep(-.31,.03,diff))+1.21*exp(-128.*diff*diff));`)
   }
   mat.customProgramCacheKey=()=>'NYCableHeat'
 })
 function run(f){
   const [z,twist,lean,tilt,look,turn,spread]=keys([
    [3360,9.688,-20,  8,-4, 12,-25, 7],
    [3378,9.688,-19, 12,-3,  8,-22, 8],
    [3387,9.688,-15,  4, 5,-31, 20,16],
    [3394,9.688, -9,-10, 7,-15, 38,13],
    [3401,9.688,  4,  6, 1, -7, 10,11],
    [3406,9.69,   6, 27,-5,-20,  9,22],
    [3411,9.837,  9, 19,-2,-20,  2,12],
    [3420,10.24,  7, 15, 3,-18,-18, 8],
    [3427,10.585,12, 19, 0,-20,  7,11],
    [3435,10.965,19, 16,-2,-23, -3,15],
    [3439,11.11, 24, 31,-8,-38, -7,31],
    [3440,11.14, 24, 39,-8,-44, -9,35]
   ],f)
   let x=keys([[9.64,-.853],[9.688,start.x],[10.12,-.79],[10.42,-.742],[10.79,-.666],[10.95,-.62],[11.15,-.526],[11.29,-.385]],z)[0]
   const hit=new T.Raycaster(V(x,11.65,z),V(0,-1,0)).intersectObject(data.support,true)[0]
   if(!hit)throw Error('Cable path '+f)
   const stance=S(3402,3409,f),phase=(z-9.688)*Math.PI/.293
   const swing=Math.cos(phase)*stance,winding=S(3435,3440,f)
   const arms=swing*(1-winding),wind=28*winding
   pose([[lean,twist*.04+8*arms,tilt-4*arms],[look,-5*arms+turn,-.46*tilt],
     [M(-12,51*arms-10,stance)+wind,-6,-spread],[M(-5,-54*arms-9,stance)+wind,7,spread],
     [M(0,-10-43*swing,stance),0,-2], [M(0,5+38*swing,stance),0,2]])
   const jump=.043*stance*(1-winding)*Math.sin(phase)**2
   place(x,hit.point.y+jump,z,.1,twist,0,1.5*arms);plant()
   const z0=keys([[3360,8.36],[3405,8.98],[3415,9.54],[3428,10.33],[3439,10.96],[3447,11.7]],f)[0]
   wave.value=z0;power.position.set(x-.02,11.64,z0);power.intensity=.02+.78*S(3399,3417,f)+.41*S(3428,3440,f)
   lights.key.position.set(x-.12,12.07,z+.38)
   lights.fill.position.set(x+.25,11.61,z+.2);lights.fill.intensity=.12
   lights.rim.position.set(x+.1,11.94,z-.48)
   if(f<3407){
     const [a,c,d,u,v,w,l,bank]=keys([
      [3356,-10.8,55,13, 0,33.5,.39,48,-8],
      [3368,-7.4,49,18.7, 0,32.55,1.3,48,-4],
      [3376,-5,41.9,23.4, 0,28.8,3.2,47,-1],
      [3384,-2.1,27,26.9, 0,17.3,7.7,50,4],
      [3391, .85,15.7,22.6, .26,12.48,11.27,54,3],
      [3398, .52,12.2,16.33, -.21,11.99,11.28,61,0],
      [3403,-.13,11.98,13.55,-.65,11.79,10.32,63,-1],
      [3407,-.43,11.81,12.72,-.72,11.68,9.74,62,-2]
     ],f)
     at([a,c,d],[u,v,w],l,bank*D,.012)
   }else{
     const t=S(3407,3440,f),y=11.62+.018*Math.cos(2*phase)
     at([x+.22-.11*t,11.714-.17*t+.009*Math.cos(phase),z+1.09-.17*t],
       [x+.055,y, z+.046],52+6*t,(-2+4*t+.86*Math.sin(phase))*D,.009)
   }
 }
 function dive(f){
   const [x,y,z,yaw,pitch,bank,chest,neck,reach,away,drag,kick]=keys([
     [3440,-.534,11.53,11.145,24, 0,-3,39,-44, 16,34,22,-22],
     [3442,-.454,11.69,11.35,21,22,-7,32,-50,-33,51,32,  2],
     [3446,-.221,11.96,12.04,12,60,-9,12,-54,-103,36,22,7],
     [3450, .042,12.12,12.96,11,70,-13,5,-52,-119,33,12,2],
     [3453, .275,12.06,13.72,12,61,-16,9,-50,-95,43,13,8],
     [3456, .571,11.65,14.6, 16,43,-12,9,-39,-64,58,19,-12],
     [3460, .902,10.25,15.66,17,19,-8,10,-18,-21,61,23,-38],
     [3464,1.071, 7.79,16.29,14, 6,-4, 4,12,17,55,14,-32],
     [3468,1.144, 4.18,16.672,7, 0, 1, 5,19,25,35,2,-13],
     [3470,1.15,deck+1.97,16.7,6,0,2.8,13,10,12,28,-3,3],
     [3472,1.15,deck+.1,16.7,6,0,2.8,30,11,3,24,-3,3]
   ],f)
   const size=.1+.9*S(3453,3463,f)
   pose([[chest,-6,bank*.1],[neck,-8,3],[reach-4,7,-away],[reach+12,-4,away*.93],[drag-5,-3,-3],[kick+4,6,4]])
   place(x,y,z,size,yaw,pitch,bank)
   root.position.add(V(x,y,z).sub(b.Torso.getWorldPosition(V())));root.updateMatrixWorld(true)
   lights.key.intensity=.23*(1-S(3440,3448,f));lights.rim.intensity=1.25*(1-S(3440,3448,f))
   power.position.set(-.24,11.84,11.38);power.intensity=1.3+S(3441,3452,f)*8;wave.value=11.55
   const [cx,cy,cz,ax,ay,az,fov,roll]=keys([
     [3439,-.45,11.53,11.98,-.502,11.61,11.12,58,2],
     [3441,-.387,11.597,12.18,-.433,11.69,11.33,59,2],
     [3446,.056,12.07,13.43,-.154,12.02,12.23,61,3],
     [3451, .84,12.56,15.82, .168,12.18,13.29,61,5],
     [3454,1.67,12.45,17.21,.418,12.17,14.23,59,6],
     [3458,3.17,10.14,21.17,.694,11.41,15.24,57,4],
     [3461,3.84, 7.62,24.47,.827,10.17,15.77,55,2],
     [3465,4.1,  4.33,26.72,1.01,7.42,16.3,52,-2],
     [3469,3.86,2.17,27.46,1.12,3.87,16.68,50,-3],
     [3471,3.76,1.64,27.59,1.15,2.04,16.7,50,-2]
   ],f)
   at([cx,cy,cz],[ax,ay,az],fov,roll*D,.009)
   glint(x-1.5*size,y+1.3*size,z+size*1.7,size*size*(6+31*Math.exp(-((f-3457)**2)/9)))
   bounce.position.set(x+.58*size,y+.97*size,z+1.65*size);bounce.intensity=5*size*size
 }
 function land(f){
   const [lean,turn,roll,nod,gaze,cant,ra,la,spread]=keys([
     [3470,13,-6,0,10,-8,3, 8,24,28],
     [3472,43,-9,-7, 8,-11, 6,-14,14,37],
     [3474,55,-14,-11,4,-6,6,-43,-21,25],
     [3477,47,-12,-7,-12,4,4,-51,-35,14],
     [3482,27,-6,-2,-14,12,-1,-26,-19,10],
     [3486,22,-3,2,-8,7,-2,-9,1,9],
     [3490,24, 1,4,-18,27,-7,-6,1,7],
     [3495, 9,11,0,-17,36,-9,-4,-7,10],
     [3499, 2,14,-2,-11,33,-7,-11,-12,8],
     [3504, 5,12,-2,-2,28,-5,-25,-20,16],
     [3509,-3,10,-4,-8,34,-11,-42,-35,28],
     [3513,-6, 9,-4,-3,35,-12,-36,-29,29],
     [3519, 6,10, 0, 7,21,-2,-10,-9,11],
     [3522, 8, 9, 1, 3,24, 3, 1, 4, 8],
     [3525, 5, 7, 3,-17,8, 7, 6, 5,10],
     [3530,-9,-2, 5,-27,-18,10,-27,1,17],
     [3535,-13,-8,3,-25,-23,7,-69,-12,25],
     [3541,-11,-7,-1,-18,-26,2,-92,-17,18]
   ],f)
   pose([[lean,turn,roll],[nod,gaze,cant],[ra,-7,-spread],[la,8,spread*.92],[0,0,-3],[0,0,4]])
   place(1.15,deck,16.7,1,6,0,2.8);plant()
   const shock=Math.exp(-(f-3470)*.34)
   const [x,y,z,ax,ay,az,angle,bank]=keys([
     [3468,3.94,2.48,27.4,1.09,4.75,16.62,50,-3],
     [3470,3.79,1.91,27.54,1.13,2.94,16.7,50,-2],
     [3473,3.56,1.57,27.23,1.13,2.19,17.48,50,-1],
     [3478,3.11,1.92,26.7,1.07,2.47,17.76,48,1],
     [3486,2.3,2.77,25.74,1.08,3.47,17.47,47,1.3],
     [3498,1.37,3.61,24.47,1.4,4.01,16.9,44,.2],
     [3510,.59,3.91,24,1.58,4.18,16.78,42,0],
     [3522,.03,3.95,23.58,1.38,4.19,16.93,41,-1],
     [3532,-.68,3.69,23.08,1.05,4.27,16.65,42,-3],
     [3541,-.97,3.32,22.62,.97,4.4,16.64,43,-5]
   ],f)
   at([x+.14*shock*Math.sin(f*2),y-.27*shock*Math.cos((f-3470)*2.8),z],[ax,ay+.18*shock*Math.sin(f*2.2),az],angle,(bank+shock*1.25)*D)
   const bright=S(3522,3538,f),spot=head()
   glint(spot.x+2.3-4.7*bright,spot.y+.7,spot.z+2.56,9+84*bright)
   bounce.position.set(1.44,6.54,15.46);bounce.intensity=11+65*bright
   key.intensity=9+4*S(3480,3498,f)
 }
 return f=>{
   const t=f-3360,early=1-S(3360,3372,f)
   rings.power(970+1.76*t+.009*t*t)
   bands[1].emissiveIntensity=.89+.27*S(3360,3375,f)
   bands[2].emissiveIntensity=1.29+.29*S(3360,3375,f)
   set.lens.material.emissiveIntensity=1.65
   if(unlit!=null)scene.fog.density=unlit+.037*early
   air(f)
   if(f<3441)run(f)
   else if(f<3470)dive(f)
   else land(f)
   const wash=1.19*S(3522,3539,f)
   return [t,0,0,wash,.59*early,.19*(1-S(3375,3387,f))]
 }
}
