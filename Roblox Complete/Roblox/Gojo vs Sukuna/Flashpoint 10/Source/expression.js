import * as T from './three.js'

// R6 face swaps. Keep every UV and the hair islands of the original cast.
// No per-frame artwork redraw, geometry changes, or shared atlas writes.
const states=new WeakMap()
// The verified P02 face occupies x=774..890 and y=136..248 (top down).
// Remap that rectangle in the sampler. The eight other parts keep their atlas.
const faceRect={x:774,y:136,w:116,h:112}
export async function loadFace(actor){
 const mesh=actor.head.getObjectByName('Face'),base=mesh.material
 const original=base.map,source=await new T.TextureLoader().loadAsync('./15543957823.png')
 if(mesh.geometry.attributes.uv.count!==4752||original.image.width!==1024||original.image.height!==512||
    source.image.width!==1024||source.image.height!==1024||!original.flipY)throw Error('Unexpected Meguna face binding')
 const {x,y,w,h}=faceRect
 source.colorSpace=original.colorSpace
 source.anisotropy=original.anisotropy
 source.repeat.set(original.image.width/w,original.image.height/h)
 source.offset.set(-x/w,(y+h-original.image.height)/h)
 source.updateMatrix()
 mesh.material=base.clone()
 mesh.material.map=mesh.material.emissiveMap=source
 mesh.material.userData.nativeFace=true
}
function face(mesh,id,scale,draw){
 let bank=states.get(mesh)
 if(!bank){bank=new Map([['original',mesh.material]]);states.set(mesh,bank)}
 if(!bank.has(id)){
  let base=bank.get('original'),source=base.map.image,material=base.clone()
  function sheet(){
   let page=document.createElement('canvas')
   page.width=source.width*scale;page.height=source.height*scale
   let ctx=page.getContext('2d')
   ctx.scale(scale,scale);ctx.imageSmoothingQuality='high'
   ctx.drawImage(source,0,0)
   // Overlay the same expression paths at native resolution, in sheet coordinates.
   if(base.userData.nativeFace){
    const {x,y,w,h}=faceRect
    ctx.scale(source.width/w,source.height/h)
    ctx.translate(-x,-y)
   }
   return ctx
  }
  function texture(ctx){
   let map=new T.CanvasTexture(ctx.canvas)
   map.colorSpace=base.map.colorSpace;map.flipY=base.map.flipY
   map.wrapS=base.map.wrapS;map.wrapT=base.map.wrapT;map.anisotropy=base.map.anisotropy
   if(base.userData.nativeFace){
    map.repeat.copy(base.map.repeat)
    map.offset.copy(base.map.offset)
    map.updateMatrix()
   }
   return map
  }
  const ctx=sheet(),light=sheet()
  draw(ctx,light,material)
  material.map=texture(ctx);material.emissiveMap=texture(light)
  material.name=mesh.name+' • '+id
  bank.set(id,material)
 }
 mesh.material=bank.get(id)
}
function fill(c,path,colour){c.fillStyle=colour;c.fill(new Path2D(path))}
function ellipse(c,x,y,a,b,colour){
 c.fillStyle=colour;c.beginPath();c.ellipse(x,y,a,b,0,0,2*Math.PI);c.fill()
}
function reflection(c){
 c.fillStyle='#0c090c';c.fillRect(0,0,c.canvas.width,c.canvas.height)
}
// Ceremony face is the lower right atlas square, centered on texel 864.
// Retain the imported cyan irises at full extension and light only the eyes.
function focus(c,light,m,level){
 let skin='#e4b394'
 reflection(light)
 m.emissive.setRGB(1,1,1)
 c.fillStyle=skin;c.fillRect(753,1015,219,79)
 fill(c,'M790 1047 Q852 1035 929 1041 L949 1037 Q908 1048 787 1050Z','#452636')
 fill(c,'M827 1060 Q860 1064 895 1056 Q867 1076 827 1060','#a26c57')
 for(let side of [1,-1]){
  for(let x of [c,light]){x.save();x.translate(864,0);x.scale(side,1)}
  let h=[878,855,834,820][level]
  if(level<3){
   fill(c,'M-237 791 Q-164 785 -55 815 L-41 851 L-73 '+(h+4)+' Q-125 '+(h+4)+' -218 '+(h-18)+'Z',skin)
   c.save();c.translate(0,h)
   fill(c,'M-220 -25 Q-161 -24 -77 0 L-60 9 Q-147 13 -221 -15Z','#ac7362')
   fill(c,'M-222 -21 Q-146 -31 -72 1 L-54 8 Q-144 -12 -212 -10Z','#402e4a')
   fill(c,'M-231 -34 L-208 -27 L-217 -37 L-176 -26 Q-111 -21 -73 -2 L-58 7 Q-144 -17 -229 -15 L-212 -23Z','#d1c9ed')
   fill(c,'M-219 -17 Q-138 -22 -71 0 Q-141 -14 -203 -10Z','#302133')
   c.restore()
  }
  let bloom=light.createRadialGradient(-114,864,6,-114,864,level===3?43:24)
  bloom.addColorStop(0,level===3?'#61edff':'#006ca3')
  bloom.addColorStop(.6,level===3?'#0f9cff':'#003653')
  bloom.addColorStop(1,'#0c090c')
  light.fillStyle=bloom;light.fillRect(-164,h+1,100,905-h)
  ellipse(light,-114,865,level===3?5:6,6,'#070817')
  c.restore();light.restore()
 }
}
// Keep the existing smirk and guard paths in their original sheet coordinates.
function warning(c,light,m,brace){
 let skin='#e9b890',ink='#271823'
 c.fillStyle=skin;c.fillRect(811,213,43,11)
 if(!brace){
  fill(c,'M812 215 Q831 220 844 215 L852 211 Q843 223 821 219Z',ink)
  fill(c,'M817 216.7 Q835 220 848 214.3 Q838 221 822 218.5Z','#fff6e8')
  fill(c,'M825 222 L839 221 Q831 224 825 222','#a46a58')
  return
 }
 fill(c,'M817 218 Q828 214 845 217 Q837 217 818 219Z',ink)
 fill(c,'M825 221 Q830 220 838 221 Q829 223 825 221','#ae6a52')
 reflection(light);m.emissive.setRGB(1,1,1)
 for(let side of [1,-1]){
  for(let x of [c,light]){x.save();x.translate(832,0);x.scale(side,1)}
  fill(c,'M-36 174 L-24 175 L-9 178 L-6 188 L-20 191 L-30 188Z',skin)
  const lid='M-35 176 Q-20 174 -9 182 L-7 187 Q-27 195 -35 176Z'
  const eye='M-33 177 Q-20 176 -10 182 L-8 186 Q-27 193 -33 177Z'
  fill(c,lid,ink)
  fill(c,eye,'#f6ebec')
  fill(c,'M-33 177 Q-20 176 -10 182 Q-19 179 -30 180Z','#ab91a7')
  fill(c,'M-22 190 L-8 188 Q-14 191 -22 190Z','#8c5142')
  ellipse(c,-19,182.7,3.75,3.8,'#23182b')
  ellipse(c,-19,182.7,2.94,3.04,'#c73943')
  ellipse(c,-19,182.7,1.68,2.35,'#140818')
  ellipse(c,-17.25,181.4,.91,.88,'#ffffff')
  fill(light,eye,'#504462')
  ellipse(light,-19,182.7,3.77,3.81,'#0c080e')
  ellipse(light,-19,182.7,2.9,2.98,'#a21322')
  ellipse(light,-19,182.7,1.6,2.25,'#080609')
  ellipse(light,-17.25,181.4,.9,.88,'#e8ccff')
  c.restore();light.restore()
 }
}
export function expression(actors,f){
 const gojo=actors.Ceremony, sukuna=actors.Meguna
 if(gojo.root.visible){
  let level=f<1086?0:f<1090?1:f<1094?2:3
  face(gojo.head.getObjectByName('hair and face'),f<858?'original':'focus-'+level,1,
       (c,l,m)=>focus(c,l,m,level))
 }
 if(sukuna.root.visible){
  const brace=f>=1440
  face(sukuna.head.getObjectByName('Face'),brace?'guard':'smirk',1,
       (c,l,m)=>warning(c,l,m,brace))
 }
}
