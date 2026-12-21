import * as T from 'three'
import {suppliedDoom} from './doom.js'
import {V,originals,size,load} from './library.js'
import {pool,U,E,L,A} from './resources.js'
import {coupling,sky} from './fittings.js'
import {initStage} from './stage.js'
import {charges} from './energy.js'
import {finish} from './finish.js'

// Court from Section 01, with only the supplied Doom geometry.
export async function setup({canvas,width,height}){
 const renderer=new T.WebGLRenderer({canvas,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 renderer.setSize(width,height,false)
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 const ids='cannon lumen control earth cable rock stone plate floor wall socket connector M2 M7 S30 S19 beam pipe pin'.split(' ')
 for(let i=0;i<ids.length;i+=5)await Promise.all(ids.slice(i,i+5).map(load))
 const frames=[]
 const doom=await suppliedDoom(),camera=new T.PerspectiveCamera(39,width/height,.055,1250),scene=new T.Scene()
 const sun=new T.DirectionalLight(),rim=new T.DirectionalLight(),fill=new T.HemisphereLight(),key=new T.PointLight()
 scene.fog=new T.FogExp2(0xfcd4bc,.012)
 sun.castShadow=true;sun.shadow.mapSize.set(2048,2048)
 Object.assign(sun.shadow.camera,{top:9,bottom:-9,left:-9,right:9,near:.1,far:175})
 sun.shadow.normalBias=.025;sun.shadow.bias=-.00029;sun.shadow.camera.updateProjectionMatrix()
 const water=new T.Group(),dome=new T.Group()
 scene.add(sun,sun.target,rim,fill,key,doom.root)
 const c={renderer,width,height,pass:finish(renderer,width,height),water,dome,sky:sky(),coupling,frames,actors:[],doom,scene,camera,sun,rim,fill,key,...pool(scene),originals,size,V,T,U,E,L,A}
 initStage(c)
 c.stage('court',210)
 const props=scene.children
 const stair=props.find(o=>o.name==='M7')
 stair.position.set(7.52,-.20,-25.3);stair.scale.setScalar(.415);stair.rotation.y=-.36
 const stones=props.filter(o=>o.name==='rock')
 for(const [i,x,z,s,yaw] of [[0,.92,-19.2,2.18,.8],[1,2.3,-20.15,3.26,1.7],[2,3.3,-19.45,1.48,3.1],[3,1.8,-18.67,1.39,2.6],[4,-.77,-19.62,1.2,1.2]]){
    stones[i].position.set(x,-.04,z);stones[i].scale.setScalar(s);stones[i].rotation.y=yaw
 }
 const cannon=props.find(o=>o.name==='cannon')
 cannon.position.x=-10
 for(const o of props){
   if(o.name==='wall'){
     o.traverse(m=>{if(m.isMesh)m.material.side=T.DoubleSide})
     o.scale.setScalar(.55);o.position.y=.012
   }
   if(o.name==='lumen')o.traverse(m=>{if(m.isMesh){m.material.alphaTest=.04;m.material.depthWrite=true;m.material.roughness=1;m.material.emissiveIntensity=.52}})
   if(o.name==='floor')o.traverse(m=>{if(m.isMesh)m.material.roughness=.94})
 }
 rim.color.set(0xb4dbff);rim.intensity=3.2;rim.position.set(18,7,-33)
 fill.groundColor.set(0x818af5);fill.color.set(0xbbd3ff);fill.intensity=1.17
 sun.position.set(-24,26,2);sun.color.set(0xffd8ad);sun.intensity=2.86

 const {root,body,b}=doom,pi=Math.PI
 c.actors=[doom]
 for (const o of props) if(o.name==='M2'&&o.position.z===-61)o.position.z=-74
 const floor=props.filter(o=>o.name==='floor')
 scene.updateMatrixWorld(true)
 const ground=(x,z)=>new T.Raycaster(V(x,4,z),V(0,-1,0)).intersectObjects(floor,true)[0].point.y
 for(const m of props.filter(m=>m.name==='M2'))m.traverse(o=>{if(o.isMesh)o.material.color.multiplyScalar(.37)})
 const rest=(ground(-.5,2)+ground(.5,2))/2
 const cape=root.getObjectByName('Handle2'),capePos=cape.geometry.attributes.position
 const base=capePos.data.array.slice()
 function drape(f,z,sway,wind){
   const a=capePos.data.array
   for(let i=0;i<a.length;i+=8){
     const x=base[i],y=base[i+1],depth=base[i+2]
     const w=E(3.72,.18,y)*E(.22,-.48,depth)
     const flap=Math.sin(f*.122+y*1.5+x*.9)
     a[i]=x+w*(wind*(-1.03+.12*flap)+.12*sway)
     a[i+1]=y+w*(.12+Math.abs(sway)*.095+wind*(.12+flap*.07))
     a[i+2]=depth-w*(.24*sway+.28*Math.abs(sway)+wind*(.45+flap*.23))
   }
   capePos.data.needsUpdate=true
 }
 sun.position.set(-19,23,14);sun.target.position.set(0,1,5);sun.intensity=3.12
 rim.color.set(0xadcbff);rim.position.set(13,9,-18);rim.intensity=2.36
 fill.color.set(0xb8d0ff);fill.groundColor.set(0x8374af);fill.intensity=1.09
 scene.fog.density=.012
 key.color.set(0x98ffda);key.distance=4;key.decay=2
 const fx={grade:'court',bloom:.18,vignette:.30}
 const shot=(pos,aim,fov,roll=0)=>{
   camera.position.fromArray(pos);camera.lookAt(...aim);camera.rotateZ(roll);camera.fov=fov;camera.updateProjectionMatrix()
 }
 const face=b.Head
 function stay(f){
   root.position.set(0,rest+.008,2);root.rotation.y=pi
   body.rotation.set(.012,0,0)
   face.rotation.set(.041-.05*E(1760,1775,f)+.034*E(1783,1799,f),.032-.21*E(1756,1778,f),-.01-.064*E(1765,1782,f),'YXZ')
   const lift=E(1623,1651,f),release=E(1663,1708,f),pull=lift-release
   b['Left Arm'].rotation.set(.06,.04,.132)
   b['Right Arm'].rotation.set(.024-.22*pull,-.04,-.122-.13*pull)
   const gust=E(1635,1665,f)-.54*E(1667,1688,f)+.51*E(1686,1704,f)-.97*E(1709,1742,f)
   drape(f,2,0,gust)
   
   key.position.set(-1.45,4.31, .35);key.intensity=1.10
   if(f<1673){
     const u=U(1620,1673,f),v=E(1620,1675,f)
     shot([5.54-1.71*u,1.15+.73*v,-1.36-.96*u],[1.76-.65*v,2.40+.86*u,1.98],36+1.7*u,.036-.031*v)
   }else if(f<1731){
     const u=U(1673,1731,f)
     shot([2.74-2.46*u,2.58+.98*u,-4.68+.85*u],[.47-.45*u,3.59+.74*u,2],47-9*u,-.01+.01*u)
   }else{
     const u=E(1731,1778,f)
     shot([-.53-.09*u,4.40+.06*u,-2.68+.34*u],[.01,4.40,1.92],34-1.35*u)
   }
 }
 // The tools and shots below reuse the original stepped court and its service lead.
 const {sin,cos,sqrt,abs}=Math,gn=0x38ff92,ember=0xffbb6e,dust=0xcc9a7a,lilac=0xba61ff
 const add=(p,x,y,z)=>[p[0]+x,p[1]+y,p[2]+z],rand=i=>T.MathUtils.euclideanModulo(sin(i*82.813+65.914)*21474.511,1)
 for(const p of props)if(p.name==='cable')p.visible=false
 Object.assign(c,pool(scene));charges(c)
 const {prop,beam,cloud,ring,shine,burst}=c
 const lead=[.27,4.82,.654],tipStart=[5.35,18.4,-12.2],axis=V(...tipStart).sub(V(...lead)).normalize()
 const point=(p,n)=>V(...p).addScaledVector(axis,n).toArray()
 const orient=(ob,vec,up=V(0,1,0))=>ob.quaternion.setFromUnitVectors(up,vec)
 for(const m of props.filter(o=>o.name==='stone'&&Math.hypot(o.position.x,o.position.z)<9))m.position.y=ground(m.position.x,m.position.z)-.012
 const pinAt=[-.6,0,-5.5]
 const house=originals.M2.clone()
 scene.add(house)
 const H=.55,chunkMatrices=new Float32Array(16*2048),chunks=new Map(),grid=new T.DataTexture(chunkMatrices,4,2048,T.RGBAFormat,T.FloatType)
 // Fracture the imported estate by grouping its actual source faces. No substitute shell.
 house.updateMatrixWorld(true)
 house.traverse(o=>{
   if(!o.isMesh)return
   o.frustumCulled=false;o.castShadow=false
   o.geometry=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone()
   const g=o.geometry,src=g.attributes.position,att=new Float32Array(src.count),pt=V(),pt1=V(),pt2=V()
   const parent=o.matrixWorld.clone()
   console.log('estate mesh',o.name,src.count)
   if(src.count<150){o.visible=false;return}
   for(let i=0;i<src.count;i+=3){
     pt.fromBufferAttribute(src,i).add(pt1.fromBufferAttribute(src,i+1)).add(pt2.fromBufferAttribute(src,i+2)).multiplyScalar(1/3).applyMatrix4(parent)
     const ix=Math.min(19,Math.max(0,Math.floor((pt.x+17.25)/1.725))),iy=Math.min(8,Math.max(0,Math.floor(pt.y/1.10))),iz=Math.min(9,Math.max(0,Math.floor((pt.z+7.41)/1.49))),idx=ix+20*iy+180*iz
     att[i]=att[i+1]=att[i+2]=idx
     if(!chunks.has(idx))chunks.set(idx,[1.725*(ix+.5)-17.25,1.10*(iy+.5),1.49*(iz+.5)-7.41])
   }
   g.setAttribute('componentId',new T.BufferAttribute(att,1))
   o.material=o.material.clone()
   o.material.color.setScalar(.74)
   o.material.side=T.DoubleSide
   o.material.onBeforeCompile=s=>{
     s.uniforms.chunkGrid={value:grid}
     s.uniforms.intoEstate={value:parent}
     s.uniforms.outEstate={value:parent.clone().invert()}
     s.vertexShader='attribute float componentId; uniform sampler2D chunkGrid; uniform mat4 intoEstate, outEstate;\n'+s.vertexShader.replace('#include <beginnormal_vertex>',`
       #include <beginnormal_vertex>
     `).replace('#include <begin_vertex>',`
       #include <begin_vertex>
       int idx=int(componentId);
       mat4 delta=outEstate*mat4(texelFetch(chunkGrid,ivec2(0,idx),0),texelFetch(chunkGrid,ivec2(1,idx),0),texelFetch(chunkGrid,ivec2(2,idx),0),texelFetch(chunkGrid,ivec2(3,idx),0))*intoEstate;
       transformed=(delta*vec4(transformed,1.)).xyz;
     `)
   }
 })
 console.log('Actual building face groups',chunks.size)
 const C=(i)=>[4+23*(rand(i+51)-.5),12+19*rand(i+10),-15+8*rand(i+70)]
 function estate(f){
   house.visible=f>=1858&&f<2280
   if(!house.visible)return
   const lift=E(2022,2111,f),drift=E(2053,2111,f)
   const rocked=E(1944,1987,f)
   house.position.set(15.7-9*drift,13.1*lift-.26,-15+.8*lift)
   house.scale.setScalar(H);house.rotation.set(.022*lift,-.81+.67*drift,.056*rocked+.012*sin(.21*f)*lift,'YXZ')
   house.updateMatrixWorld(true)
   const inv=house.matrixWorld.clone().invert(),delta=new T.Matrix4(),q=new T.Quaternion(),p=V(),ang=new T.Euler(),id=new T.Matrix4()
   for(const [i,local] of chunks){
     const a=rand(i),r=rand(i+35),off=2130+17*a+(abs(local[2])<4?23:0)
     if(f<=off){id.toArray(chunkMatrices,i*16);continue}
     const split=E(off,off+42+9*r,f),pivot=E(2227,2242,f),fly=E(2260,2302,f),fade=1-E(2338+8*a,2350+6*r,f)
     const d=C(i),eye=[lead[0]+7*(r-.5),4.76+5*a,-3.75+4*(rand(i+84)-.5)]
     p.fromArray(A(d,eye,fly*(.56+.36*r))).applyMatrix4(inv).lerp(V(...local),1-split)
     q.setFromEuler(ang.set((1.2+4*r)*split+.8*pivot,(.8+4*a)*split-.35*pivot,2*r*split))
     const scale=fade*(1-.52*split)
     delta.compose(p,q,V(scale,scale,scale)).multiply(new T.Matrix4().makeTranslation(-local[0],-local[1],-local[2]))
     delta.toArray(chunkMatrices,16*i)
   }
   grid.needsUpdate=true
   if(f<2022||f>=2140)return
   const wave=U(2022,2115,f)
   for(let j=0;j<10;j++){
     let pos=V(7*(rand(j)-.5),0,6*(rand(j+19)-.5)).applyMatrix4(house.matrixWorld).toArray()
     const fall=U(2058+j%7,2094+j%7,f)
     if(fall<1)prop('pipe',add(pos,0,-.06-.3*lift-fall*fall*14,0),.47,[1.15+fall*4,j*1.3,fall*3])
     const z=U(2024+j,2119+j,f)
     cloud([10+11*rand(j+7),.28+1.76*z,-14+7*rand(j)],2+z*6,.52*sin(z*pi),dust,j)
   }
   for(let j=0;j<54;j++){
     const k=U(2060+j%16,2100+j%16,f)
     if(k<=0||k>=1)continue
     const p=add(house.position.toArray(),11*(rand(j+3)-.5),-13*k*k,6*(rand(j+27)-.5))
     prop('plate',p,.056+.041*rand(j),[7*k,j,2*j])
     if(sin(j+10*k)>.72)shine(p,0xfcf7da,.38,.47)
   }
   if(f>=2060&&f<2108)burst(add(house.position.toArray(),0,0,1),0xb4dcff,5.3,U(2060,2108,f),27)
 }
 const right=b['Right Arm']
 function posture(f){
   const gather=E(1820,1850,f),thrust=E(1851,1859,f),settle=E(1921,1970,f),high=E(2017,2121,f),halt=E(2285,2301,f),tight=E(2319,2327,f),release=E(2346,2391,f)
   const part=gather-settle,still=halt-release
   body.rotation.set(.012-.086*part+.183*(thrust-settle)-.026*high+.026*halt,.24*part-.43*(thrust-settle)-.12*still+.17*(tight-release),-.023*part)
   face.rotation.set(.025-.068*part-.39*high+.318*halt+.13*tight-.04*release,-.178+.19*gather-.21*high+.21*halt-.22*E(2385,2403,f),-.074+.07*gather-.032*still,'YXZ')
   right.rotation.set(.024-1.06*part-.54*(thrust-settle)-1.98*still-.18*(tight-release),-.04+.16*part- .21*still,-.122-.19*part+.17*(thrust-settle)+.39*still-.15*(tight-release),'YXZ')
   b['Left Arm'].rotation.set(.06+.21*part+.09*still,.04,.132+.14*part+.05*still)
   drape(f,2,.5*part,.74*(E(1851,1862,f)-E(1873,1910,f))+.91*(E(2257,2300,f)-E(2310,2375,f)))
   root.updateMatrixWorld(true)
   return right.localToWorld(V(0,-1.89,0)).toArray()
 }
 function drop(f){
   const fall=U(1806,1816,f),bounce=U(1816,1824,f)
   const p=add(pinAt,.16*fall+.12*bounce,2.95*(1-fall*fall)+.22*sin(pi*bounce),.31*fall)
   const n=prop('pin',p,.39,[.08,.14,1.56-.73*(1-fall)+.13*sin(pi*bounce)])
   const groundLevel=ground(p[0]-.40,p[2])
   n.position.y+=groundLevel-new T.Box3().setFromObject(n,true).min.y+p[1]
   if(f>=1810){
     const m=E(1810,1829,f)
     shot([-.98,1.29-.64*m,-7.56+.33*m],[-.85+.12*m,1.79-1.62*E(1810,1817,f),-5.22],49-7*m,.03-.03*m)
   }
 }
 function screen(f){
   const locked=E(1878,1893,f),lower=E(1953,1979,f)
   if(f<1878||f>=1980)return
   for(let i=-4;i<=4;i++){
     let a=i*.241,j=locked-lower,w=E(1878+abs(i),1893,f),x=.22+3.58*sin(a),z=-8+3.58*cos(a)
     let p=[x*(1+(1-w)*1.73)+2*lower*sin(i),.44+.11*cos(i)+.19*(1-j),z-1.7*(1-w)-1.2*lower]
     p[1]=2.78-(1-j)*2.58+.11*cos(i)
     prop('plate',p,.78,[j*pi*.5,a+pi*.5,(1-j)*1.95])
   }
 }
 function blast(f,hand){
   const charge=E(1828,1854,f),fire=U(1858,1894,f),t=E(1893,1910,f),fade=1-E(1913,1929,f)
   const nose=A(hand,[.23,3.22,-4.14],fire)
   if(f<=1928){
     shine(nose,gn,1+2.5*charge,fade*(.23+.54*charge))
     if(fire>0){
       beam(hand,nose,gn,.253*fade,fade)
       ring(nose,gn,(.49+fire*1.44)*fade,.88,[1.57,-.12,0])
       ring(add(nose,0,0,.58),gn,(.33+fire*1.7)*fade,.32,[1.57,-.12,0])
     }
     if(f>=1893){
       burst(nose,gn,2.6,U(1893,1918,f),20)
       for(const sign of [-1,1]){
         const end=add(nose,sign*3.8,1.2*sign,-1.56)
         beam(nose,A(nose,end,t),gn,.135*fade,fade)
         if(f>=1910)beam(end,A(end,[sign*5.64,4+sign*1.48,-12],E(1910,1927,f)),gn,.156*fade,fade)
       }
     }
   }
   for(let j=0;j<33;j++){
     const u=U(1867+j*.63,1900+j*.63,f)
     if(u>0&&u<1)prop(j%2?'rock':'stone',[(j%2?-1:1)*(.16+5.2*u)*(.55+rand(j+11)),4*u*(1-u)*(1.6+2.8*rand(j+6)),-1.27-j*.102-3*u],.16+.36*rand(j),[u*7,j,u*4])
   }
   if(f>=1872)for(let j=0;j<8;j++){
     const v=U(1872+j,1962+j,f)
     cloud([6*cos(2.4*j)*v,1.1+v*.88,-2.18-j*.82],1.9+8*v,.43*sin(pi*v),dust,j)
   }
   if(f<1854){
     const k=U(1830,1854,f)
     shot([3.97-.82*k,2.17+.29*k,-2.38-.37*k],A(hand,[.21,4.58,1.79],.18+.17*k),41+7*k,.017)
   }else if(f<1893){
     const k=U(1854,1893,f)
     shot([6.57-2.36*k,3.61+.55*k,-.46-1.16*k],A(nose,[.24,3.22,-4.23],.07+.56*k),51+12*k,-.068*sin(k*pi))
   }else if(f<1928){
     const k=U(1893,1928,f)
     shot([2.16-2.19*k,7.34+2.94*k,4.24+1.61*k],[.22,3.03,-5.39],66+5*k,.05-.06*k)
   }else if(f<1954){
     const k=U(1928,1954,f)
     shot([3.23-.67*k,2.79-.66*k,-8.74+.16*k],[1.05,1.94-.46*k,-11.62],39+.5*k,-.028*sin(k*pi))
     if(f>=1932&&f<1947)burst([1.01,2.03,-11.59],ember,.76,U(1932,1947,f),11)
   }else{
     const k=E(1954,1980,f)
     shot([-4.12-.83*k,5.93+.69*k,5.36-.2*k],[1.72+11*k,3.35,-6.93-4.48*k],63-.6*k,.018*k)
   }
 }
 function lifting(f){
   if(f<2050){
     const progress=E(2013,2050,f)
     for(let i=0;i<13;i++){
       const a=(f-1980)*.12+i*2*pi/13,r=.71+progress*3
       const p=[1.03+r*cos(a)+3*progress,2.98+.48*sin(2*a)+.66*progress,-5.44+r*sin(a)]
       prop(i%3?'pin':'plate',p,(i%3?.19:.12)*(1-progress),[a,.35-a,.89])
       if(i%5===0)shine(p,0x9bdcff,.32*(1-progress),.56)
     }
   }
   if(f<2022){
     const p=E(1998,2022,f),u=U(1980,2022,f)
     shot([-.41+.91*u,2.39+.72*u,-2.56+.41*u],A([1.02,2.97,-5.45],[15.8,3.32,-15],p),44+8*p,-.037+.047*u)
   }else if(f<2130){
     const k=E(2022,2098,f),v=E(2022,2111,f),a=E(2102,2153,f)
     shot([2.14-10.76*k-1.4*a,2.39-.62*k+2.56*a,-3.76+14*k-.3*a],[15.65-8.8*v,3.27+11.35*v,-14.46],55+12*k,-.057*k)
   }else if(f<2227){
     const k=U(2130,2227,f),a=(.54-1.40*k)
     shot([5-30*sin(a),2.21+8.45*k,30*cos(a)-14],[5.04,14.83,-14],68+11*k,-.043+.13*k)
   }else{
     const k=E(2227,2280,f)
     shot([-1.54+1.15*k,3.66+.21*k,9.72-3*k],[3.86-1.28*k,12.38-.72*k,-12],75+2*k,-.05*k)
   }
 }
 function fracture(f){
   const shoot=U(2260,2301,f),pivot=E(2227,2242,f),ease=shoot*(.51+.49*shoot)
   const nose=A(tipStart,lead,ease)
   for(let i=0;i<168;i++){
     const j=i%4,type=['plate','beam','pipe','rock'][j]
     const born=[2155,2180,2200,2131][j]+i%9
     if(f<born)continue
     const finish=1-E(2339+i%9,2354+i%8,f)
     if(finish<.002)continue
     const a=2.39996*i,r=4+sqrt(rand(i))*11,fan=E(born,Math.min(born+39,2227),f)
     const dest=[4.1+r*cos(a),16.2+.65*r*sin(a),-13+8*rand(i+21)]
     const origin=[6.7+8*sin(a),13.44+rand(i+3)*3,-15+3.53*cos(a)]
     const to=[3*cos(a),6.15+2.41*sin(a),-1.81-1.34*rand(i+14)]
     const p=A(A(origin,dest,fan),to,ease*(.38+.52*rand(21+i)))
     if(f>=2280&&p[0]>-1.8&&p[0]<9.8)continue
     const edge=V(...p).sub(V(...lead)).normalize(),angle=[Math.acos(edge.y),Math.atan2(edge.x,edge.z),0]
     if(j===0)angle[0]-=pi*.5
     const m=prop(type,p,[.49,.78,.89,.71][j]*(.69+.62*rand(i+77))*Math.min(1,fan*6)*finish,A([a+fan*2.4,a*.37,1.7*fan],angle,pivot))
     if(j===2)m.quaternion.slerp(new T.Quaternion().setFromUnitVectors(V(1,0,0),edge),pivot)
     if(f>=2320&&f<2353&&i%5===0){
       const h=U(2321+i%12,2348,f)
       if(h>0)beam(p,V(...p).addScaledVector(edge,2.7*h).toArray(),gn,.044*finish,.69)
     }
   }
   if(f>=2180&&f<2350){
     const length=1-E(2342,2350,f)
     const b=prop('beam',nose,[.53*length,.92*length,.53*length],[.16,.33,.6])
     b.quaternion.slerp(new T.Quaternion().setFromUnitVectors(V(0,1,0),axis),pivot)
     if(f>=2260&&f<2301){
       beam(nose,point(nose,3.54),ember,.045,.47)
       fx.blur=.25*U(2260,2280,f)
     }
     if(f>=2301&&f<2320)shine(add(nose,.096,0,-.18),gn,.56,.53)
     if(f>=2320){
       let p=nose
       const cap=U(2320,2337,f)
       for(let j=1;j<10;j++){
         let z=add(point(nose,j*.59*cap),.19*cos(3*j)+.12,.17*sin(3*j),-.133)
         beam(p,z,gn,.06,.94);p=z
       }
       shine(p,gn,1.33,.88)
       if(f<2334)burst(nose,gn,.96,U(2320,2334,f),14)
     }
   }
   if(f>=2280&&f<2301){
     const a=E(2280,2301,f)
     shot(add(nose,3.65-.93*a,2.8-1.83*a,-4.65+1.54*a),A(nose,lead,.32),63-19*a,-.081+.08*a)
   }else if(f>=2301&&f<2350){
     const a=E(2316,2350,f)
     shot([2.72+1.6*a,5.61-.79*a,-2.065-3.55*a],[.44+.08*a,4.62+.79*a,1.175-.89*a],42+12*a,.035*a)
   }else if(f>=2350){
     const k=E(2350,2378,f),q=E(2374,2400,f)
     if(f<2364)burst([.24,5,-.31],gn,2.76,U(2350,2364,f),24)
     let d=U(2350,2394,f)
     if(d<1)for(let j=0;j<7;j++)cloud([.27+(j-3)*(1+1.32*d),4+.57*sin(j)+d,-.84+d],2.91+2.51*d,.83*(1-d),dust,.4*j)
     shot([4.32-3.34*k-2.8*q,4.82-.34*k-.08*q,-5.615+2.49*k-.32*q],[.45-.29*k+.37*q,5.41-.79*k+.07*q,.285+1.49*k+.35*q],54-14*k+8*q,.035-.035*k-.06*q)
     if(f>=2394){
       let flash=U(2394,2405,f),spot=[1.64,4.62,3.18]
       burst(spot,lilac,1.68,flash,16);shine(spot,lilac,3.71,.96)
       ring(spot,lilac,.47+1.39*flash,.75,[pi*.5,0,0])
       cloud(spot,1.65+2.94*flash,.87,0x994aff,2*flash)
     }
   }
 }
 return {draw(f){
   c.reset();c.best=0;fx.blur=0
   stay(f);estate(f)
   if(f>=1830)c.cable(E(1932,1947,f))
   const hand=f>1811?posture(f):null
   if(f<1830)drop(f)
   else if(f<1980){screen(f);blast(f,hand)}
   else{
     if(f<2280)lifting(f)
     if(f>=2130)fracture(f)
   }
   renderer.setRenderTarget(c.pass.target);renderer.render(scene,camera);c.pass.show(fx)
 }}
}
