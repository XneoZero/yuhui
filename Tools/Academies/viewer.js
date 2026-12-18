import * as T from "three"
import {OrbitControls} from "three/addons/controls/OrbitControls.js"
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js"
import {attachSashes, fitSlider, installWindowControls, windowCamera, windowShot} from "./window-controls.js"

const $ = id => document.getElementById(id)
const all = css => [...document.querySelectorAll(css)]
const canvas = $("viewport")
const centers = {Boya:[90.75,129], Chengyi:[-84.5,132.5]}
const floors = ["", "首层", "二层", "三层", "四层", "屋顶"]
const elevations = {Boya:[0,1.20,5.05,9.15,13.25], Chengyi:[0,.24,5.05,9.15,13.25]}
const views = {
  overview:{label:"西北鸟瞰"},
  plan:{label:"屋顶俯视", ortho:true},
  rooms:{label:"首层教室", ortho:true},
  west:{label:"西立面", ortho:true},
  court:{label:"中庭回廊", eye:[17,-12,10], aim:[-7,16,8.9], fov:82},
  passage:{label:"二层走廊", eye:[-18.25,-18.15,6.65], aim:[-3,-18.40,6.71], fov:80},
  classroom:{label:"二层教室", eye:[9.49,-26.78,6.76], aim:[.1,-25.40,6.51], fov:88},
  D16:{label:"南望连廊", eye:[-42.30,19.60,14.85], aim:[-42.30,-20,9.5], fov:77, context:true},
  Steps:{label:"西侧台阶", eye:[-41,5.75,4.2], aim:[-32.4,-7.6,1.75], fov:88, context:true}
}
const overviewEye = new T.Vector3(-1,.97,-1.13).normalize()
const scene = new T.Scene()
const models = new Map()
const local = ([east,north,height]) => new T.Vector3(east,height,-north)
let school, active, context, view = "overview", level = 5, revision = 0
let wing = "south"
let shot = "plan"
let renderer, camera, controls, frame = 0, viewportFit = true
const paper = new T.Color(0xEEEDE7)
let light, sky
const windows = installWindowControls(id=>{
  shot = id
  selectView("rooms")
}, complete=>{
  if (complete) renderer.shadowMap.needsUpdate = true
  draw()
})
const detailPose = ()=>view==="rooms" && windowCamera(school,wing,shot)
const pose = ()=>detailPose() || views[view]

// 仅在网页中建立可隐藏的标注层。使用校园米制坐标，保持深度检测和原模型的遮挡关系。
function makeGuides() {
  const group = new T.Group()
  group.position.set(-centers.Boya[0],0,centers.Boya[1])
  const blue=[],red=[],yellow=[],redEdge=[],yellowEdge=[]
  function rect(out,x0,x1,n0,n1,z0,z1) {
    const a=[x0,z0,-n0], b=[x1,z0,-n0], c=[x1,z0,-n1], d=[x0,z0,-n1]
    if (x0===x1) { b[1]=z1; c[1]=z1 }
    if (n0===n1) { c[1]=z1; d[1]=z1 }
    out.push(...a,...b,...c,...a,...c,...d)
  }
  function frame(plane,a,b,lo,hi,north=false) {
    const band=(l,r,h,k)=>north ? rect(blue,l,r,plane,plane,h,k) : rect(blue,plane,plane,l,r,h,k)
    const w=lo>4 ? .19 : .10
    band(a,b,lo,lo+w)
    band(a,b,hi-w,hi)
    band(a,a+w,lo+w,hi-w)
    band(b-w,b,lo+w,hi-w)
  }
  // 玻璃入口和三跨架空通道，框线在柱面外侧。
  frame(58.01,127.65,130.67,1.22,3.81)
  for (const [a,b] of [[107.43,112.67],[113.13,116.91],[117.37,124.39]]) frame(57.86,a,b,1.22,4.49)
  frame(57.44,106.88,111.12,5.07,8.55)
  frame(36.84,106.90,111.10,7.52,11.07)
  frame(121.40,30.25,34.85,7.52,11.07,true)

  // 每级分别贴合水平踏面与竖向踢面，避免彩色平面穿过楼梯。
  function deck(a,b,c,d,h,tint=yellow,edge=yellowEdge) {
    rect(tint,a,b,c,d,h+.016)
    rect(edge,a,b,c,c+.085,h+.021)
    rect(edge,a,b,d-.085,d,h+.021)
  }
  for(let i=0;i<8;i++){
    const x=52.31+.46*i, h=.15*(i+1)
    deck(x,x+.46,117,135,h,red,redEdge)
    rect(red,x-.011,x-.011,117,135,h-.15,h)
    rect(redEdge,x,x+.038,117,135,h+.022)
  }
  // 弘毅楼东桥的两段平桥和中间十五级踏步。
  deck(36.15,44.40,107.51,110.49,7.50)
  deck(50.10,58.35,107.51,110.49,5.05)
  for(let i=0;i<15;i++){
    const x=50.10-.38*i, h=5.05+2.45*(i+1)/15
    deck(x-.38,x,107.51,110.49,h)
    rect(yellow,x+.011,x+.011,107.51,110.49,h-2.45/15,h)
  }
  // 图书馆东折桥和博雅桥下的首层折道。
  deck(30.45,34.65,121.15,129.41,7.50)
  deck(22.50,30.45,125.20,129.41,7.50)
  deck(52.99,58.35,107.20,110,1.2)
  deck(56.18,58.35,110,116.53,1.2)
  deck(36.15,55.81,113.52,116.53,.026)
  for(let i=0;i<8;i++){
    const n=110+.44*i, h=1.20-.15*i
    rect(yellow,52.97,55.80,n,n+.44,h+.017)
    rect(yellow,52.97,55.80,n+.451,n+.451,h-.15,h)
    for(const x of [52.97,55.72]) rect(yellowEdge,x,x+.08,n,n+.44,h+.022)
  }
  for(const [pts,color,opacity] of [[yellow,0xffd325,.51],[red,0xff3630,.36],
      [yellowEdge,0xffd51c,.98],[redEdge,0xff4641,.88],[blue,0x218aff,.98]]) {
    const geometry = new T.BufferGeometry()
    geometry.setAttribute("position",new T.Float32BufferAttribute(pts,3))
    const material = new T.MeshBasicMaterial({color,transparent:true,opacity,side:T.DoubleSide,
      depthWrite:false,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1})
    material.forceSinglePass = true
    const mesh = new T.Mesh(geometry,material)
    mesh.renderOrder = 20+group.children.length
    group.add(mesh)
  }
  return group
}
let guides
function mark(on) {
  $("mark").hidden = !context
  $("mark").setAttribute("aria-pressed",on)
  $("legend").hidden = !on
  $("note").hidden = on
  if (on && !guides) {
    guides = makeGuides()
    scene.add(guides)
  }
  if (guides) guides.visible = on
  draw()
}
$("mark").onclick = ()=>mark(!!context && !guides?.visible)

// 只在交互和视口变动时绘图。太阳和建筑静止时重复使用阴影贴图。
function draw() {
  if (frame || !camera) return
  frame = requestAnimationFrame(() => {
    frame = 0
    // 鸟瞰拉远时同步放大近裁面，保留地砖、分缝及阴影底板之间的深度精度。
    if (view==="overview") {
      camera.near = T.MathUtils.clamp(controls.getDistance()/100,.035,6)
      camera.updateProjectionMatrix()
    }
    renderer.render(scene, camera)
    const yaw = controls.getAzimuthalAngle()
    $("needle").style.transform = "rotate("+yaw+"rad)"
    $("needle").lastElementChild.style.transform = "rotate("+(-yaw)+"rad)"
    $("scale").hidden = !camera.isOrthographicCamera
    if (camera.isOrthographicCamera) {
      const px = canvas.clientWidth * camera.zoom / (camera.right - camera.left)
      const meters = [100,50,20,10,5,2,1,.5,.2,.1,.05].find(length => length*px < 145) || .01
      $("scale").style.width = meters * px + "px"
      $("scale").firstElementChild.textContent = meters+" m"
    }
  })
}
function setup() {
  renderer = new T.WebGLRenderer({canvas,antialias:true,alpha:false})
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  renderer.toneMapping = T.NeutralToneMapping
  renderer.shadowMap.enabled = true
  renderer.shadowMap.autoUpdate = false
  renderer.shadowMap.type = T.PCFShadowMap
  const gradient = document.createElement("canvas")
  gradient.width = 8
  gradient.height = 256
  const backdrop = gradient.getContext("2d")
  const tint = backdrop.createLinearGradient(0,0,0,140)
  tint.addColorStop(0,"#c4ddeb")
  tint.addColorStop(1,"#f5f3ed")
  backdrop.fillStyle = tint
  backdrop.fillRect(0,0,8,256)
  sky = new T.CanvasTexture(gradient)
  sky.colorSpace = T.SRGBColorSpace
  light = new T.DirectionalLight(0xfff2da, 2.52)
  light.position.set(-80,95,19)
  light.castShadow = true
  light.shadow.mapSize.set(3072,3072)
  Object.assign(light.shadow.camera, {left:-56,right:56,top:56,bottom:-56,near:22,far:215})
  light.shadow.normalBias = .02
  light.shadow.bias = -.0001
  light.shadow.radius = 1.85
  const fill = new T.DirectionalLight(0xe0efff,.47)
  fill.position.set(.7,.5,.6)
  scene.add(light,light.target,fill,new T.HemisphereLight(0xf3fbff,0xffebcd,1.75))
  // 无外部贴图。底板接收真阴影，以浅色线条提供五米间隔的水平参照。
  const plane = new T.PlaneGeometry(1200,1200)
  const grid = document.createElement("canvas")
  grid.width = grid.height = 2048
  const ctx = grid.getContext("2d")
  ctx.fillStyle = "#eeede7"
  ctx.fillRect(0,0,2048,2048)
  const pattern = ctx.createRadialGradient(1024,1024,510,1024,1024,1000)
  pattern.addColorStop(0, "#68786f39")
  pattern.addColorStop(1, "#68786f00")
  ctx.strokeStyle = pattern
  ctx.lineWidth = 1.3
  for (let i=64;i<2048;i+=64) {
    ctx.beginPath()
    ctx.moveTo(i,0);ctx.lineTo(i,2048)
    ctx.moveTo(0,i);ctx.lineTo(2048,i)
    ctx.stroke()
  }
  const surface = new T.CanvasTexture(grid)
  surface.colorSpace = T.SRGBColorSpace
  surface.repeat.setScalar(1200/160)
  surface.offset.setScalar((1-1200/160)/2)
  const ground = new T.Mesh(plane, new T.MeshBasicMaterial({map:surface,toneMapped:false}))
  ground.rotation.x = -Math.PI/2
  ground.position.y = -.035
  const shadow = new T.Mesh(plane, new T.ShadowMaterial({color:0x243238,opacity:.21}))
  shadow.position.y = ground.position.y
  shadow.rotation.x = -Math.PI/2
  shadow.receiveShadow = true
  scene.add(ground,shadow)
  new ResizeObserver(resize).observe(canvas)
}

async function parse(name) {
  const encoded = $(name).textContent
  const raw = Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded) : Uint8Array.from(atob(encoded), c=>c.charCodeAt(0))
  const stream = new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"))
  const glb = await new Response(stream).arrayBuffer()
  const {scene:root} = await new GLTFLoader().parseAsync(glb,"")
  const [x,n] = centers[name==="Context"?"Boya":name]
  root.position.set(-x,0,n)
  const parts = []
  root.traverse(obj => {
    const match = /^F([0-5])_/.exec(obj.name)
    if (match) parts.push([obj, Number(match[1])])
    if (!obj.isMesh) return
    // 首层的灯具随上方楼板一起隐藏，俯看时可以直接核对座位、窗台和门洞。
    if (obj.material.name==="Lamp" && obj.parent.name.startsWith("F1_")) parts.push([obj,2])
    obj.receiveShadow = true
    obj.castShadow = !obj.material.transparent
    if (obj.material.transparent) obj.material.depthWrite = false
  })
  if (name!=="Context" && new Set(parts.map(([,floor])=>floor)).size < 5) throw new Error("未找到书院楼层分组")
  return {root, parts, sashes:attachSashes(root)}
}
function fail(error) {
  console.error(error)
  $("busy").classList.add("failed")
  $("busy").hidden = false
  $("busy").textContent = "模型载入失败。请使用已启用硬件加速的新版 Edge 或 Chrome 打开本页。"
}
function load(name) {
  if (!models.has(name)) models.set(name,parse(name).catch(error=>{
    models.delete(name)
    throw error
  }))
  return models.get(name)
}
async function choose(name, id) {
  const request = ++revision
  const environment = views[id].context
  for (const button of all("[data-school]")) {
    const selected = button.dataset.school === name
    button.setAttribute("aria-pressed",selected)
    if (selected) document.title = button.textContent+" · 玉林市育辉高级中学"
  }
  $("busy").classList.remove("failed")
  $("busy").hidden = false
  $("busy").textContent = environment ? "正在载入连廊与弘毅楼…" : "正在载入"+(name==="Boya"?"博雅":"诚意")+"书院…"
  try {
    const [model, nearby] = await Promise.all([load(name),environment?load("Context"):null])
    if (request !== revision) return
    if (active) scene.remove(active.root)
    if (context) scene.remove(context.root)
    school = name
    active = model
    context = nearby
    view = id
    mark(false)
    if (views[view].eye) level = 5
    if (view==="rooms") level = shot==="plan" ? 1 : 5
    for (const item of all(".context")) item.hidden = school!=="Boya"
    scene.add(active.root)
    if (context) scene.add(context.root)
    // 两个环境视角的阴影框沿桥面向西移动，避免书院与弘毅楼之间的光照断层。
    light.target.position.set(environment?-35:0,0,environment?17:0)
    light.position.set(-80,95,19).add(light.target.position)
    const extent = environment?76:65
    Object.assign(light.shadow.camera, {left:-extent,right:extent,top:extent,bottom:-extent})
    light.shadow.camera.updateProjectionMatrix()
    applyLevel()
    place()
    $("busy").hidden = true
  } catch (error) {
    if (request === revision) fail(error)
  }
}
function updateLabels() {
  for (const button of all("[data-level]")) button.setAttribute("aria-pressed",+button.dataset.level===level)
  for (const button of all("[data-view]")) button.setAttribute("aria-pressed",button.dataset.view===view)
  const detail = view==="rooms"
  const closeUp = detailPose()
  if (!context) {
    const hash = "#"+school+(detail?"/"+wing:"")+(closeUp?"/"+shot:"")
    if (hash!==location.hash) history.replaceState(null,"",hash)
  }
  windows.show(active.sashes,detail,shot)
  for (const b of all("[data-wing]")) b.setAttribute("aria-pressed",b.dataset.wing===wing)
  canvas.classList.toggle("detail",detail)
  $("title").textContent = closeUp ? closeUp.title : detail ? "首层"+(wing==="south"?"南翼":"北翼")+"教室" :
    view==="plan" ? floors[level]+"俯视" : views[view].label
  $("number").textContent = String(Object.keys(views).indexOf(view)+1).padStart(2,"0")
  const boya = school==="Boya"
  canvas.classList.toggle("close",!!pose().eye)
  canvas.classList.toggle("window",!!closeUp)
  const notes = {
    overview: boya ? "西侧两座连廊分接行知书院和弘毅楼" : "从操场一侧看竖匾、退廊与低看台",
    plan: "选择楼层可隐藏上方结构",
    west: boya ? "深色竖向遮阳片与横向百叶" : "低看台北面的入口通向内院",
    court: "从东南角看临院走廊与转角平台",
    passage: "沿南翼向东看，左侧为中庭",
    classroom: "朝西看讲台，课桌与座位布局为示意",
    D16: "D16　左侧为博雅书院，右前方为弘毅楼",
    Steps: "从楼间通道望向博雅书院首层入口"
  }
  $("note").textContent = closeUp ? closeUp.note : detail ? "内廊装推拉窗，外侧设横向百叶" : level === 5 ? notes[view] :
    floors[level]+"楼面标高约 "+elevations[school][level].toFixed(2)+" m　·　上方结构已隐藏"
}
function applyLevel() {
  for (const [obj,floor] of active.parts) obj.visible = floor <= level
  renderer.shadowMap.needsUpdate = true
  updateLabels()
  draw()
}
function place() {
  if (!active) return
  controls?.dispose()
  const preset = pose()
  camera = preset.ortho ? new T.OrthographicCamera(-1,1,1,-1,.05,900) : new T.PerspectiveCamera(35,1,.035,900)
  controls = new OrbitControls(camera,canvas)
  const interior = !!preset.eye
  scene.background = interior ? sky : paper
  controls.minDistance = .1
  controls.maxDistance = 650
  controls.minZoom = .3
  controls.maxZoom = 65
  controls.maxPolarAngle = interior ? Math.PI-.01 : Math.PI/2
  controls.zoomToCursor = !interior
  if (interior) {
    camera.position.copy(local(preset.eye))
    // 靠近眼点旋转，走廊内转头时不穿过身后墙壁。
    const reach = (view === "court" || preset.context) ? 6 : .48
    controls.target.copy(local(preset.aim)).sub(camera.position).setLength(reach).add(camera.position)
    controls.rotateSpeed = -.55
    controls.panSpeed = reach>1 ? 1 : 6
    controls.enableZoom = false
  } else if (view==="rooms") {
    const sign = wing==="south" ? -1 : 1
    controls.target.copy(local([0,sign*25.2,elevations[school][1]+1.65]))
    camera.position.copy(local([15,sign*48,58])).add(controls.target)
  } else {
    const shift = view==="plan" ? (school==="Boya" ? -10 : 3) : (school==="Boya" ? -5 : 1)
    controls.target.set(view==="west"?0:shift,view==="plan"?0:9.5,0)
    if (view==="plan") camera.position.set(shift,120,.001)
    else if (view==="west") camera.position.set(-120,9.5,0)
    else camera.position.copy(overviewEye).multiplyScalar(160).add(controls.target)
  }
  viewportFit = true
  controls.addEventListener("start",()=>viewportFit=false)
  controls.addEventListener("change",draw)
  controls.update()
  resize()
  updateLabels()
}
function resize() {
  if (!camera) return
  const w=canvas.clientWidth, h=canvas.clientHeight
  if (!w || !h) return
  renderer.setSize(w,h,false)
  const mobile = matchMedia("(max-width:810px) and (min-height:571px),(max-width:740px) and (orientation:portrait)").matches
  const short = matchMedia("(max-height:570px) and (orientation:landscape)").matches
  let offset = mobile ? (view==="rooms"?24:43) : view==="overview" ? h*.06 : short ? 14 : 22
  // 保留工具栏及楼层按钮的空间，竖屏按模型实际宽度退远。
  const usableWidth = w-(mobile?24:short?132:200)
  const usableHeight = h-(mobile?248:short?82:146)
  const ratio = w/h
  if (camera.isOrthographicCamera) {
    const width = view==="rooms" ? (mobile?13:18) : view==="plan" ? (school==="Boya"?95:91) : 78
    const height = view==="rooms" ? 15.5 : view==="plan"?73:31
    const px = Math.max(.5,Math.min(usableWidth/width,usableHeight/height))
    Object.assign(camera, {left:-w/(2*px),right:w/(2*px),top:h/(2*px),bottom:-h/(2*px)})
  } else {
    camera.aspect = ratio
    const preset = pose()
    if (view==="rooms" && shot==="slider") {
      offset = fitSlider(canvas,camera)
    } else if (preset.eye) {
      const hfov = T.MathUtils.degToRad(preset.fov)
      const minAspect = view==="rooms" ? .35 : preset.context ? .6 : .88
      camera.fov = T.MathUtils.radToDeg(2*Math.atan(Math.tan(hfov*.5)/T.MathUtils.clamp(ratio,minAspect,1.93)))
    } else {
      // 竖屏按可用宽度调整视场。
      camera.fov = T.MathUtils.radToDeg(2*Math.atan(.30/Math.min(ratio,1.25)))
      if (viewportFit) {
        const focal = .5*h/Math.tan(T.MathUtils.degToRad(camera.fov/2))
        const distance = focal * Math.max(117/Math.max(100,usableWidth),78/Math.max(100,usableHeight))
        camera.position.copy(overviewEye).multiplyScalar(distance).add(controls.target)
      }
    }
  }
  camera.setViewOffset(w,h,0,offset,w,h)
  controls.update()
  draw()
}
function zoom(scale) {
  if (!camera) return
  viewportFit = false
  if (pose().eye || camera.isOrthographicCamera) {
    camera.zoom = T.MathUtils.clamp(camera.zoom*scale, pose().eye ? .65 : .3, pose().eye ? 4 : 65)
    camera.updateProjectionMatrix()
  } else {
    camera.position.lerp(controls.target,1-1/scale)
  }
  controls.update()
  draw()
}
canvas.addEventListener("wheel",event=>{
  if (!pose().eye) return
  event.preventDefault()
  zoom(Math.exp(-Math.sign(event.deltaY)*.10))
},{passive:false})
// 近景旋转半径很小，双指缩放改用镜头焦距以免穿墙。
let span = 0
const separation = ([a,b]) => Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)
canvas.addEventListener("touchstart",e=>{
  span = e.touches.length===2 ? separation(e.touches) : 0
},{passive:true})
canvas.addEventListener("touchmove",e=>{
  if (span && e.touches.length===2 && pose().eye) {
    const next = separation(e.touches)
    zoom(next/span)
    span = next
  }
},{passive:true})
const caster = new T.Raycaster()
canvas.addEventListener("dblclick",event=>{
  if (!active || !camera) return
  const rect = canvas.getBoundingClientRect()
  const ndc = new T.Vector2((event.clientX-rect.left)*2/rect.width-1,1-(event.clientY-rect.top)*2/rect.height)
  caster.setFromCamera(ndc,camera)
  const visible = []
  active.root.traverseVisible(obj=>{ if (obj.isMesh) visible.push(obj) })
  context?.root.traverseVisible(obj=>{ if (obj.isMesh) visible.push(obj) })
  const hit = caster.intersectObjects(visible,false)[0]
  if (!hit) return
  viewportFit = false
  if (camera.isOrthographicCamera) {
    camera.position.add(hit.point).sub(controls.target)
    camera.zoom = Math.min(65,camera.zoom*1.65)
    camera.updateProjectionMatrix()
  } else camera.position.lerp(hit.point,.37)
  controls.target.copy(hit.point)
  controls.update()
  draw()
})
function selectView(id) {
  if (id==="rooms") level = shot==="plan" ? 1 : 5
  if (views[id].context || context) {
    history.replaceState(null,"","#"+(views[id].context?id:school))
    choose(school,id)
    return
  }
  view = id
  if (view==="rooms" || (views[view].eye && level!==5)) {
    if (views[view].eye) level = 5
    applyLevel()
  }
  place()
}
for (const button of all("[data-view]")) button.onclick = ()=>{
  shot = "plan"
  selectView(button.dataset.view)
}
for (const button of all("[data-wing]")) button.onclick = ()=>{
  wing = button.dataset.wing
  selectView("rooms")
}
for (const button of all("[data-level]")) button.onclick = ()=>{
  level = Number(button.dataset.level)
  applyLevel()
  if ((level!==5 && views[view].eye) || view==="rooms") selectView("plan")
}
for (const button of all("[data-school]")) button.onclick = ()=>{
  const id = button.dataset.school
  if (id !== school || context || !$("busy").hidden) location.hash = id
}
function route() {
  const start = location.hash || document.documentElement.dataset.start || ""
  const [hash,side,detail] = start.toLowerCase().split("/")
  if (hash==="#d16" || hash==="#steps") choose("Boya",hash==="#d16"?"D16":"Steps")
  else if (side==="south" || side==="north") {
    wing = side
    shot = windowShot(detail)
    choose(hash==="#chengyi"?"Chengyi":"Boya","rooms")
  }
  else choose(hash==="#chengyi"?"Chengyi":"Boya",context?"overview":view)
}
window.addEventListener("hashchange",route)
$("plus").onclick = ()=>zoom(1.28)
$("minus").onclick = ()=>zoom(1/1.28)
$("home").onclick = ()=>{
  if (!active) return
  windows.reset()
  shot = "plan"
  level = 5
  applyLevel()
  selectView("overview")
}
$("screen").hidden = !document.fullscreenEnabled
$("screen").onclick = ()=>document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
try { setup(); route() } catch (error) { fail(error) }
