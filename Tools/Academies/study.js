import * as T from "three"
import {OrbitControls} from "three/addons/controls/OrbitControls.js"
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js"
import {attachSashes, fitSlider, installWindowControls, windowCamera, windowShot} from "./window-controls.js"

const $ = id => document.getElementById(id)
const all = css => [...document.querySelectorAll(css)]
const canvas = $("viewport")
const centers = {Boya:[90.75,129], Chengyi:[-84.5,132.5]}
const views = {
  hall: "梯厅鸟瞰",
  overview: "全层鸟瞰",
  plan: "首层正俯视",
  stairs: "梯口",
  door: "玻璃门",
  classroom: "北翼中间教室",
  south: "南翼教室外窗",
  north: "北翼教室外窗"
}
const scene = new T.Scene()
const models = new Map()
const paper = new T.Color(0xEEEDE7)
const local = ([x,n,h]) => new T.Vector3(x,h,-n)
let renderer, camera, controls, light, sky, active, school, pose
let view = "hall", revision = 0, frame = 0, viewportFit = true
let shot = "plan"
const wingView = id=>id==="south" || id==="north"
const windows = installWindowControls(id=>{
  if (!wingView(view)) view = "north"
  shot = id
  place()
}, complete=>{
  if (complete) renderer.shadowMap.needsUpdate = true
  draw()
})
function viewpoint() {
  const boya = school==="Boya"
  const direction = boya ? -1 : 1
  const y = boya ? 1.20 : .24
  const side = boya ? "西" : "东"
  const reverse = boya ? "东" : "西"
  const presets = {
    hall: {eye:[7*direction,-6,22+y], aim:[25.0*direction,8,1.2+y], span:31.5,
      note:side+"翼开放平台，横向双跑梯靠北侧"},
    overview: {eye:[85*direction,-100,142], aim:[0,0,2.0], span:109,
      note:"首层标高约 +"+y.toFixed(2)+" 米，楼梯通往二层"},
    plan: {aim:[0,0,0], note:"南北两翼正中各设一间教室"},
    stairs: {eye:[21.8*direction,8.6,1.65+y], aim:[27.0*direction,13.2,1.78+y], fov:98,
      note:"从南排向"+side+"上楼，转身向"+reverse+"到二层"},
    door: {eye:[(boya?31.04:30.79)*direction,-.75,1.65+y], aim:[24.2*direction,6.9,1.46+y], fov:101,
      note:"从"+side+"侧入口看开敞梯厅和中庭"},
    classroom: {eye:[3.35,26.9,1.65+y], aim:[-3.84,24.76,1.65+y], fov:95,
      note:"朝西看黑板，门开向南侧的中庭走廊"},
    south: {eye:[6,-46,13+y], aim:[0,-26,1.5+y], span:24, rise:15,
      note:"内廊装推拉窗，外侧设横向百叶"},
    north: {eye:[6,46,13+y], aim:[0,26,1.5+y], span:24, rise:15,
      note:"内廊装推拉窗，外侧设横向百叶"}
  }
  return windowCamera(school, view, shot) || presets[view]
}

// 只在交互和视口变动时绘图。太阳和建筑静止时重复使用阴影贴图。
function draw() {
  if (frame || !camera) return
  frame = requestAnimationFrame(() => {
    frame = 0
    // 鸟瞰拉远时同步放大近裁面，保留地砖、分缝及阴影底板之间的深度精度。
    if (!pose.fov && camera.isPerspectiveCamera) {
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
  light = new T.DirectionalLight(0xfff4df, 2.33)
  light.position.set(-80,95,19)
  light.castShadow = true
  light.shadow.mapSize.set(3072,3072)
  Object.assign(light.shadow.camera, {left:-56,right:56,top:56,bottom:-56,near:22,far:215})
  light.shadow.normalBias = .02
  light.shadow.bias = -.0001
  light.shadow.radius = 1.85
  const fill = new T.DirectionalLight(0xe0efff,.62)
  fill.position.set(.7,.5,.6)
  scene.add(light,light.target,fill,new T.HemisphereLight(0xf3fbff,0xfdf0dc,1.83))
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
  const [x,n] = centers[name]
  root.position.set(-x,0,n)
  const parts = []
  root.traverse(obj => {
    const match = /^F([0-3])_/.exec(obj.name)
    if (match) parts.push([obj, Number(match[1])])
    if (!obj.isMesh) return
    obj.receiveShadow = true
    obj.castShadow = !obj.material.transparent
    if (obj.material.transparent) obj.material.depthWrite = false
  })
  if (![1,2].every(i=>parts.some(([,floor])=>floor===i))) throw new Error("未找到书院楼层分组")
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
async function choose(name) {
  const request = ++revision
  for (const button of all("[data-school]")) {
    const selected = button.dataset.school===name
    button.setAttribute("aria-pressed", selected)
    if (selected) document.title = button.textContent+" · 首层模型"
  }
  $("busy").classList.remove("failed")
  $("busy").hidden = false
  $("busy").textContent = "正在载入"+(name==="Boya"?"博雅":"诚意")+"书院…"
  try {
    const model = await load(name)
    if (request !== revision) return
    if (active) scene.remove(active.root)
    school = name
    active = model
    scene.add(model.root)
    // 两侧采用对称的斜射光，保证台阶级差和镂空栏杆在俯视与近景均可辨。
    light.position.set(name==="Boya"?56:-56,100,72)
    place()
    $("busy").hidden = true
  } catch (error) {
    if (request===revision) fail(error)
  }
}
function layers() {
  if (!active) return
  for (const [part, layer] of active.parts) {
    part.visible = layer===2 ? $("roof").checked : layer===3 ? $("trees").checked : true
  }
  renderer.shadowMap.needsUpdate = true
  draw()
}
function place() {
  if (!active) return
  controls?.dispose()
  pose = viewpoint()
  const hash = "#"+school+(view==="hall"?"":"/"+view)+(shot==="plan"?"":"/"+shot)
  if (hash!==location.hash) history.replaceState(null,"",hash)
  const interior = !!pose.fov
  scene.background = interior ? sky : paper
  canvas.classList.toggle("close",interior)
  $("roof").checked = interior
  $("trees").parentElement.hidden = !active.parts.some(([,layer])=>layer===3)
  $("title").textContent = pose.title || views[view]
  windows.show(active.sashes,wingView(view) || view==="classroom",shot)
  canvas.classList.toggle("window",shot!=="plan")
  $("note").textContent = pose.note
  $("number").textContent = String(Object.keys(views).indexOf(view)+1).padStart(2,"0")
  for (const b of all("[data-view]")) b.setAttribute("aria-pressed",b.dataset.view===view)
  camera = view==="plan" ? new T.OrthographicCamera(-1,1,1,-1,.04,900)
                         : new T.PerspectiveCamera(35,1,.035,900)
  controls = new OrbitControls(camera,canvas)
  controls.minDistance = .10
  controls.maxDistance = 520
  controls.minZoom = .30
  controls.maxZoom = 55
  controls.maxPolarAngle = interior ? Math.PI-.02 : Math.PI/2
  controls.zoomToCursor = !interior
  controls.target.copy(local(pose.aim))
  if (view==="plan") camera.position.set(0,115,.001)
  else camera.position.copy(local(pose.eye))
  if (interior) {
    controls.target.sub(camera.position).setLength(.3).add(camera.position)
    controls.rotateSpeed = -.50
    controls.panSpeed = 9
    controls.enableZoom = false
  }
  viewportFit = true
  controls.addEventListener("start",()=>viewportFit=false)
  controls.addEventListener("change",draw)
  controls.update()
  layers()
  resize()
}
function resize() {
  if (!camera) return
  const w=canvas.clientWidth,h=canvas.clientHeight
  if (!w || !h) return
  renderer.setSize(w,h,false)
  const portrait = matchMedia("(max-width:740px) and (orientation:portrait)").matches
  const short = matchMedia("(max-height:575px) and (orientation:landscape)").matches
  const ratio = w/h
  let offset = portrait?-12:short?12:18
  const availableX = Math.max(120,w-(portrait?20:short?72:142))
  const availableY = Math.max(96,h-(portrait?213:short?78:134))
  if (camera.isOrthographicCamera) {
    const px = Math.min(availableX/101,availableY/74)
    Object.assign(camera, {left:-w/(2*px),right:w/(2*px),top:h/(2*px),bottom:-h/(2*px)})
  } else {
    camera.aspect=ratio
    if (shot==="slider") {
      offset = fitSlider(canvas,camera)
    } else if (pose.fov) {
      const hfov = T.MathUtils.degToRad(pose.fov)
      camera.fov = T.MathUtils.radToDeg(2*Math.atan(Math.tan(hfov*.5)/T.MathUtils.clamp(ratio,shot==="plan" ? .72 : .35,2.00)))
    } else {
      const wide = view==="overview"
      if(wide && !portrait) offset += h*.045
      camera.fov = T.MathUtils.radToDeg(2*Math.atan((wide ? .30 : .355)/Math.min(ratio,1.30)))
      if (viewportFit) {
        const focal = .5*h/Math.tan(T.MathUtils.degToRad(camera.fov/2))
        const distance = wide ? focal*Math.max(pose.span/availableX,77/availableY)
          : focal*Math.max(pose.span/w,(pose.rise || 18)/h)
        camera.position.copy(local(pose.eye)).sub(controls.target).setLength(distance).add(controls.target)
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
  if (pose?.fov || camera.isOrthographicCamera) {
    camera.zoom = T.MathUtils.clamp(camera.zoom*scale, pose?.fov ? .65 : .3, pose?.fov ? 4 : 65)
    camera.updateProjectionMatrix()
  } else {
    camera.position.lerp(controls.target,1-1/scale)
  }
  controls.update()
  draw()
}
canvas.addEventListener("wheel",event=>{
  if (!pose?.fov) return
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
  if (span && e.touches.length===2 && pose?.fov) {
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
for (const checkbox of all("#layers input")) checkbox.onchange = layers
for (const b of all("[data-view]")) b.onclick=()=>{
  view=b.dataset.view
  if (!wingView(view)) shot = "plan"
  place()
}
for (const b of all("[data-school]")) b.onclick=()=>{
  if (b.dataset.school!==school || !$("busy").hidden) location.hash=b.dataset.school
}
function route() {
  const [name, id, detail] = location.hash.slice(1).toLowerCase().split("/")
  if (Object.hasOwn(views,id)) {
    view = id
    shot = wingView(id) ? windowShot(detail) : "plan"
  }
  choose(name==="boya"?"Boya":"Chengyi")
}
window.addEventListener("hashchange",route)
$("plus").onclick = ()=>zoom(1.28)
$("minus").onclick = ()=>zoom(1/1.28)
$("home").onclick = ()=>{
  $("trees").checked = true
  windows.reset()
  shot = "plan"
  view = "hall"
  place()
}
$("screen").hidden = !document.fullscreenEnabled
$("screen").onclick = ()=>document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
try { setup(); route() } catch(error) { fail(error) }
