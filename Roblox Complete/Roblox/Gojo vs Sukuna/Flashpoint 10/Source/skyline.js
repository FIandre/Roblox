import {windDamage} from './crosswind.js'
import {splitWall} from './facade.js'
import * as T from './three.js'
import {stair} from './stair.js'
export async function install(scene,place){
 const [m,b]=await Promise.all([fetch('district.json').then(x=>x.json()),fetch('district.bin').then(x=>x.arrayBuffer())])
 const root=new T.Group(),north=new T.Group(),sb=scene.getObjectByName('Shibuya'),sj=scene.getObjectByName('Shinjuku'),j=new T.Matrix4().set(...m.sj),s=new T.Matrix4().set(...m.s)
 scene.add(root);place('roof',0)
 sb.visible=true;root.add(sb,north);north.add(sj);j.decompose(north.position,north.quaternion,north.scale)
 const inv=j.clone().invert()
 let survey=sb.getObjectByName('Shibuya • registered city')
 survey.rotation.y=169.61*Math.PI/180
 survey.position.set(-45,-54.35,129).applyQuaternion(survey.quaternion)
 stair(sb)
 for(let [k,[ofs,n]] of Object.entries(m.parts)){
 let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(b,ofs,n*3),3));g.applyMatrix4(s);g.computeVertexNormals()
 let mat=new T.MeshLambertMaterial({side:T.DoubleSide,color:{city:0x9aacc1,street:0x505665,frn:0x384355,tree:0x345942}[k]})
 if(k==='city')mat.onBeforeCompile=a=>{
 a.vertexShader='varying vec3 geop;\n'+a.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ngeop=position;')
 a.fragmentShader='varying vec3 geop;\n'+a.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 vec2 xy=vec2(geop.x+geop.z,geop.y);
 vec2 mask=abs(fract(xy/vec2(2.9,3.84))-.5);
 float stripe=(1.-smoothstep(.24,.33,mask.y))*(1.-smoothstep(.27,.38,mask.x));
 float wall=1.-abs(dot(normalize(cross(dFdx(geop),dFdy(geop))),vec3(0,1,0)));
 diffuseColor.rgb*=.93-.55*wall*stripe-.28*fract(sin(dot(floor(xy*.038),vec2(12.,18.)))*34.);`)
 }
 let o=new T.Mesh(g,mat);o.name='Registered '+k;root.add(o)
 }
 root.updateMatrixWorld(true)
 let effect=(await import('./trench.js')).trench(root,scene)
 const shear=splitWall(scene),damage=windDamage(sj)
 return (f,index)=>{shear(index);damage(index,scene);if(index>=2052){root.visible=false;scene.add(sj);place('street',610);effect(index);return}if((f>=610&&f<858)||f>=1440)inv.decompose(root.position,root.quaternion,root.scale);else{root.position.set(0,0,0);root.rotation.set(0,0,0)}
 root.updateMatrixWorld(true);effect(index)}
}
