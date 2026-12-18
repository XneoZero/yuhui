import * as T from "three"
import { OrbitControls } from "three/addons/controls/OrbitControls.js"
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js"

const el=id=>document.getElementById(id)
const {views,photos,model,frames}=JSON.parse(el("data").textContent)
const groups=["三至五层","北翼二层","整体","中庭与教室","中厅挑空","两翼与楼梯","门厅与缓坡","正投影","楼内与连廊"]
for(const item of views){
  if(["B3","insideE","insideW","overviewDoor","courtyardFloors","gallery","galleryW","B3close","finsE","finsW","wingFront","room","eastHall","westHall"].includes(item.id))
    item.group="中庭与教室"
}
const order=groups.flatMap(group=>views.filter(v=>v.group===group))
const num=v=>String(views.indexOf(v)+1).padStart(2,"0")
const compare={filmSouth:"00:00.87",filmSE:"00:09.87",upperFromCourt:"B3",upperHall:"B3",upperSE:"00:09.87",upperGlass:"00:00.87",northOblique:"D19",northFromYard:"D19",northEast:"D16",northGallery:"D19",northBack:"D16",courtyardFloors:"B3",B3close:"B3",insideW:"B3",insideE:"D19",gallery:"B3",galleryW:"B3",finsW:"D18",finsE:"D16",facade:"D17",entry:"D29",oblique:"DCS_4608",lobby:"A3",A3:"00:12.16",down:"DCS_4608",
  court:"D19",B3:"B3",door:"B3",slope:"B3",screen:"B4",ping:"C6",arcade:"C5",study:"C8",link:"D16",
  east:"D16",west:"D18",south:"南门实景",hero:"南门实景",section:"A3",behind:"DCS_4608"}
const details={
  filmSouth:"航拍约 0.87 秒 · 中央三跨宽窗，两侧各一跨窄窗，转角高窗外有竖向遮阳片。",
  filmSE:"航拍约 9.87 秒 · 南面转角的深色窗带延伸到东立面，屋顶在中庭处开口。",
  upperHall:"南翼教室向北开门，沿中庭回廊通往东西两翼。走廊宽度暂按 3.60 米。",
  upperSE:"东南平台只有梯井开洞。外沿用窗和实墙围合，护栏沿梯井布置。",
  upperNW:"北梯上行先向北，在靠外墙的半层平台转向南。",
  upperWide:"南翼中段按航拍的三个宽开间暂分三间教室，门朝中庭。",
  upperTurn:"南梯上行先向南，再转向北。东西两边对称。",
  upperExit:"五层为顶层。东北梯朝南出梯，右转接中庭回廊。",
  upperClass:"桌椅与黑板用来核对空间尺度，座位布局暂估。",
  upper4:"四层与三层沿用相同的四处梯井，回廊在中庭一侧连续贯通。",
  upper5:"五层为顶层，保留下行梯口。四个角部平台外侧以窗墙封闭。"
}
const hints={
  "三至五层":"四角平台外侧设窗墙，只有梯井开洞。南翼暂排三间教室，门朝中庭。",
  "北翼二层":"四间教室居中相连，北侧实墙两端接连廊。北梯先向北上，再折返向南。",
  "整体":"五层综合楼 · 尺寸为模型估值",
  "中庭与教室":"二至五楼门前走廊临中庭，教室靠外墙。两翼每层暂按各四间。",
  "中厅挑空":"二层南侧不设走廊，沿校徽墙背后通行。中厅顶为三层楼板。",
  "两翼与楼梯":"教室靠外墙，走廊临中庭。两翼各暂分四间。",
  "门厅与缓坡":"门内水平，玻璃门外向北缓降至中庭。坡长暂取 11.8 米。",
  "正投影":"正交投影 · 俯视时上北下南",
  "楼内与连廊":"仅显示弘毅楼和相接的桥头。"
}
const stairs=["pair","stair","return","westStair","southVoid"]
const modeNames=["three","photo"]
// 此分支仅编入本机实景校对页。
if(__WITH_REFERENCES__){
  modeNames.push("compare")
  el("modes").insertAdjacentHTML("beforeend",'<button id="compare">实景对照</button>')
  el("still").insertAdjacentHTML("beforeend",'<small id="tag" hidden>模型</small>')
  el("stage").insertAdjacentHTML("beforeend",'<div id="reference" hidden><img id="ref" alt="本机参考照片"><small id="refname"></small></div>')
  el("ref").onerror=()=>el("refname").textContent="对照照片请在原工程目录中查看"
}
const vec=([east,north,up])=>new T.Vector3(east,up,-north)
const toggles={links:k=>k.startsWith("连廊"),roof:k=>k.startsWith("屋顶"),trees:k=>k.includes("乔木")}
const setPressed=(id,val)=>el(id).setAttribute("aria-pressed",String(val))
let v=views.find(t=>t.id===location.hash.slice(1))||order[0],mode="photo"
let renderer,scene,camera,controls,parts=[],pin,pointText="",root,available=true
const host=el("viewport")
const canvas=el("canvas")
const btnMap=new Map()
let frame=0
function draw(){
  if(frame || !renderer || !camera || mode!=="three")return
  frame=requestAnimationFrame(()=>{
    frame=0
    if(pin?.visible)pin.scale.setScalar(camera.isOrthographicCamera?32*2*camera.top/camera.zoom/host.clientHeight:64*Math.tan(T.MathUtils.degToRad(camera.fov/2))/host.clientHeight)
    renderer.render(scene,camera)
  })
}
function fit(){
  if(!camera || !host.clientWidth || !host.clientHeight || mode!=="three")return
  const width=host.clientWidth,height=host.clientHeight,ratio=width/height
  renderer.setSize(width,height,false)
  if(camera.isPerspectiveCamera){
    camera.aspect=ratio
    camera.fov=2*Math.atan(18/v.lens/Math.min(ratio,1.6))*180/Math.PI
  }else{
    const half=v.span/2*Math.max(1,ratio/1.6)
    Object.assign(camera,{left:-half,right:half,top:half/ratio,bottom:-half/ratio})
  }
  camera.updateProjectionMatrix()
  draw()
}
function clearPick(){
  if(pin) pin.visible=false
  el("pick").hidden=true
}
function place(){
  if(!root)return
  clearPick()
  controls?.dispose()
  camera=v.lens ? new T.PerspectiveCamera(50,1,.05,850) : new T.OrthographicCamera(-1,1,1,-1,.05,850)
  controls=new OrbitControls(camera,canvas)
  camera.position.copy(vec(v.eye))
  // 正俯视从北端向上定向，避免轨道控制器在垂直轴上选取任意方位。
  if(v.eye[0]===v.target[0]&&v.eye[1]===v.target[1])camera.position.z+=.001
  controls.target.copy(vec(v.target))
  controls.minDistance=.14
  controls.maxDistance=380
  controls.maxPolarAngle=Math.PI*.98
  controls.maxZoom=55
  controls.minZoom=.42
  controls.addEventListener("change",draw)
  controls.update()
  for(const [obj,key] of parts) obj.visible=!(v.hide||[]).some(prefix=>key.startsWith(prefix))
  for(const [id,matches] of Object.entries(toggles))setPressed(id,parts.some(([o,k])=>matches(k)&&o.visible))
  el("cut").value=27.5
  clip()
  fit()
}
function clip(){
  if(!renderer)return
  const height=+el("cut").value
  renderer.clippingPlanes=height>=27.5?[]:[new T.Plane(new T.Vector3(0,-1,0),height)]
  el("out").textContent=height>=27.5?"完整":height.toFixed(1)+" m"
  clearPick()
  draw()
}
el("cut").oninput=clip
for(const [id,matches] of Object.entries(toggles))el(id).onclick=()=>{
  const visible=el(id).getAttribute("aria-pressed")!=="true"
  for(const [obj,key] of parts)if(matches(key))obj.visible=visible
  setPressed(id,visible);clearPick();draw()
}
el("reset").onclick=place
el("full").onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
document.onfullscreenchange=()=>el("full").textContent=document.fullscreenElement?"退出全屏":"全屏"
function changeMode(next){
  if(next==="three"&&!root)return
  if(__WITH_REFERENCES__&&next==="compare"&&!compare[v.id])next="photo"
  mode=next
  for(const id of modeNames)setPressed(id,id===mode)
  host.hidden=el("tools").hidden=mode!=="three"
  el("still").hidden=mode==="three"
  el("help").textContent=mode==="three"?"拖动旋转 · 右键平移 · 滚轮缩放 · 单击定位 · 双击聚焦":"←  →  切换视角"
  if(!available)el("help").textContent="当前浏览器未启用三维显示，可查看渲染图。"
  if(__WITH_REFERENCES__){
    el("tag").hidden=el("reference").hidden=mode!=="compare"
    el("compare").disabled=!compare[v.id]
    if(mode==="compare"){
      const ref=compare[v.id]
      el("refname").textContent=(frames[ref]?"影片 · ":"实景 · ")+ref
      el("ref").src=frames[ref] || (ref==="DCS_4608"?"../../information/photos/弘毅楼/DCS_4608.jpg":
        "../../References/"+(ref.startsWith("D")?"工程与实景/":"镜头定位/")+ref+".jpg")
    }
  }
  fit()
}
for(const id of modeNames)el(id).onclick=()=>changeMode(id)
function choose(next){
  const moved=v.group!==next.group
  v=next
  location.hash=v.id
  el("heading").textContent=v.name
  el("plan").value=Array.from(el("plan").options).some(o=>o.value===v.id)?v.id:""
  el("step").textContent=num(v)
  el("note").textContent=details[v.id]||(stairs.includes(v.id)?"东西两梯对称。首跑向南，转折后向北到达二层。":hints[v.group])
  el("image").src=photos[views.indexOf(v)]
  el("image").alt=v.name
  for(const [g,b] of btnMap)b.setAttribute("aria-pressed",g===v.group)
  if(moved||!el("list").childElementCount){
    el("list").replaceChildren(...order.filter(item=>item.group===v.group).map(item=>{
      const b=document.createElement("button")
      b.innerHTML='<img alt=""><span><b>'+num(item)+'</b>'+item.name+'</span>'
      b.querySelector("img").src=photos[views.indexOf(item)]
      b.dataset.id=item.id
      b.onclick=()=>choose(item)
      return b
    }))
  }
  for(const b of el("list").children){
    const on=b.dataset.id===v.id
    b.setAttribute("aria-pressed",on)
    if(on)b.scrollIntoView({block:"nearest",inline:"nearest"})
  }
  changeMode(mode)
  place()
}
el("plan").onchange=()=>choose(views.find(t=>t.id===el("plan").value))
function cycle(delta){choose(order[(order.indexOf(v)+order.length+delta)%order.length])}
el("prev").onclick=()=>cycle(-1)
el("next").onclick=()=>cycle(1)
for(const group of groups){
  const button=document.createElement("button")
  button.textContent=group
  button.onclick=()=>choose(order.find(item=>item.group===group))
  el("nav").append(button)
  btnMap.set(group,button)
}
window.addEventListener("hashchange",()=>{
  const item=order.find(x=>x.id===location.hash.slice(1))
  if(item&&item!==v)choose(item)
})
window.addEventListener("keydown",e=>{
  if(["INPUT","SELECT"].includes(e.target.tagName))return
  if(e.key==="ArrowLeft")cycle(-1)
  if(e.key==="ArrowRight")cycle(1)
  if(e.key==="Escape"){clearPick();draw()}
})
const caster=new T.Raycaster()
function hit(e){
  const box=canvas.getBoundingClientRect()
  caster.setFromCamera(new T.Vector2((e.clientX-box.left)/box.width*2-1,1-(e.clientY-box.top)/box.height*2),camera)
  return caster.intersectObjects(parts.filter(([o])=>o.visible).map(([o])=>o),true)
    .find(h=>h.point.y<=+el("cut").value+.0001)
}
let start
canvas.addEventListener("pointerdown",e=>start=[e.clientX,e.clientY])
canvas.addEventListener("pointerup",e=>{
  if(!start||e.button!==0||Math.hypot(start[0]-e.clientX,start[1]-e.clientY)>4)return
  const found=hit(e)
  if(!found){clearPick();draw();return}
  let obj=found.object
  while(obj&&!obj.userData.part)obj=obj.parent
  const p=found.point
  pin.position.copy(p)
  pin.visible=true
  pointText="弘毅楼 "+num(v)+" "+v.name+" · "+(obj?.userData.part||"构件")+" 　X "+p.x.toFixed(2)+"　Y "+p.y.toFixed(2)+"　Z "+(-p.z).toFixed(2)+" m"
  el("coords").textContent=pointText;el("pick").hidden=false
  el("copy").textContent="复制位置"
  draw()
})
canvas.ondblclick=e=>{
  const found=hit(e)
  if(!found)return
  controls.target.copy(found.point)
  if(v.lens)camera.position.lerp(found.point,.32)
  else{camera.position.copy(found.point).add(camera.getWorldDirection(new T.Vector3()).multiplyScalar(-120));camera.zoom=Math.min(45,camera.zoom*1.6)}
  controls.update();fit()
}
el("close").onclick=()=>{clearPick();draw()}
el("copy").onclick=async()=>{
  try{await navigator.clipboard.writeText(pointText);el("copy").textContent="已复制"}
  catch{const range=document.createRange();range.selectNodeContents(el("coords"));getSelection().removeAllRanges();getSelection().addRange(range);el("copy").textContent="按 Ctrl+C"}
}
async function init(){
  el("three").disabled=true
  choose(v)
  const raw=Uint8Array.from(atob(model),s=>s.charCodeAt(0))
  const bytes=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()
  root=(await new GLTFLoader().parseAsync(bytes,"")).scene
  renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false})
  renderer.setPixelRatio(Math.min(devicePixelRatio,2))
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFShadowMap
  scene=new T.Scene()
  scene.background=new T.Color(0xebeae8)
  scene.add(root)
  root.traverse(obj=>{
    if(obj.userData.part)parts.push([obj,obj.userData.part])
    if(obj.isMesh){
      obj.castShadow=!obj.material.transparent;obj.receiveShadow=true
      obj.material.side=T.DoubleSide
      if(obj.material.transparent) obj.material.depthWrite=false
    }
  })
  const key=new T.DirectionalLight(0xfff4df,2.12)
  key.position.set(-40,95,-36);key.target.position.set(0,0,-82)
  key.castShadow=true
  key.shadow.mapSize.set(2048,2048)
  Object.assign(key.shadow.camera,{left:-65,right:65,bottom:-65,top:65,near:5,far:210})
  key.shadow.normalBias=.031
  key.shadow.bias=-.00013
  scene.add(key,key.target,new T.HemisphereLight(0xf5fbff,0xffefd9,1.96))
  const fill=new T.DirectionalLight(0xd7eafe,.59);fill.position.set(1.4,.56,-1)
  scene.add(fill)
  const ground=new T.Mesh(new T.PlaneGeometry(340,340),new T.ShadowMaterial({opacity:.12}))
  ground.rotation.x=-Math.PI/2;ground.position.set(0,-.02,-83);ground.receiveShadow=true;scene.add(ground)
  const pixels=document.createElement("canvas")
  pixels.width=pixels.height=64
  const ctx=pixels.getContext("2d")
  ctx.beginPath();ctx.arc(32,32,20,0,2*Math.PI);ctx.fillStyle="#f35227";ctx.fill()
  ctx.lineWidth=6;ctx.strokeStyle="#fff";ctx.stroke()
  pin=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(pixels),depthTest:false,sizeAttenuation:false}))
  pin.renderOrder=999;pin.visible=false;scene.add(pin)
  new ResizeObserver(fit).observe(host)
  el("three").disabled=false
  place()
  if(mode==="photo")changeMode("three")
}
init().catch(error=>{console.error(error);available=false;el("three").disabled=true;changeMode("photo")})
