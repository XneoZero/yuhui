import * as T from "three"
import {OrbitControls} from "three/addons/controls/OrbitControls.js"
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js"
import {RoomEnvironment} from "three/addons/environments/RoomEnvironment.js"

const get = selector => document.querySelector(selector)
const canvas = get("canvas"), stage = get("main")
const inside = document.documentElement.dataset.mode === "inside"
const home = inside ? "level1" : "sw"
const sections = {level1:1.35,level2:6}
const capLayers = new Map()
const buttons = document.querySelectorAll("[data-view]")
const stands = {button:get("#stand"), label:"看台", parts:[], visible:true}
const links = {button:get("#links"), label:"连廊", parts:[], visible:true}
const isLink = name => name?.startsWith("连廊 /")
let linksWanted = true
const entrances = {
  passage: {eye:new T.Vector3(-24.26,1.52,17.44),target:new T.Vector3(-18.2,1.56,15.65),fov:44,aspect:1.24},
  standDoor: {eye:new T.Vector3(-25.1,6.27,17.46),target:new T.Vector3(-18.2,6.25,15.65),fov:41,aspect:1.24},
  northDoor: {eye:new T.Vector3(-16.6,2.34,-41.2),target:new T.Vector3(-12.45,1.96,-27.45),fov:30,aspect:1.6},
  entry: {eye:new T.Vector3(45,1.75,-13),target:new T.Vector3(29.1,3.6,-17),fov:34,aspect:1.1},
  // 从东南斜看，让近侧方柱与后方的门洞错开，取景范围包括整个门廊。
  entrySE: {eye:new T.Vector3(56,2.42,21.8),target:new T.Vector3(34,3.52,13.85),fov:30,aspect:2.02}
}
const directions = {
  sw: [-1.18,.88,1], ne: [1.18,.88,-1], links: [1.2,1,.54],
  south: [0,0,1], west: [-1,0,0], north: [0,0,-1], east: [1,0,0], top: [0,1,1e-6]
}
const scene = new T.Scene(), ray = new T.Raycaster()
let renderer, root, floor, camera, controls, center, radius, active = home, pending
const corners = [], linkCorners = [], linkCenter = new T.Vector3()
let pickable = []
let pointer, selected = []

function partOf(object) {
  let part = object
  while (part && !part.userData.part) part = part.parent
  return part || object
}

// 按网格三角形与水平面的实际交线作图。封闭的墙、柱截面填色，开放轮廓
// 只描边，避免用整个构件的外接矩形填满楼梯洞、门洞和球场。
function cutLayer(height) {
  const layer = new T.Group()
  // 连廊的剖切填色与轮廓分开缓存，切换显隐时不影响东南门廊和馆内剖面。
  const bodyEdges = [], linkEdges = []
  function add(object,link) {
    if (link) {
      links.parts.push(object)
      object.visible = links.visible
    }
    layer.add(object)
  }
  const ink = new T.MeshBasicMaterial({color:0x293d47,side:T.DoubleSide,toneMapped:false})
  root.traverse(mesh => {
    if (!mesh.isMesh) return
    const part = partOf(mesh)
    const name = part.userData.part || part.name
    if (/高看台|篮球|羽毛球|球架|球网|栏杆|护栏|扶手|梯段|踏步|梯板/.test(name)) return
    const bounds = new T.Box3().setFromObject(mesh)
    if (bounds.min.y >= height || bounds.max.y <= height) return
    const link = isLink(name), edges = link ? linkEdges : bodyEdges
    const {index,attributes:{position}} = mesh.geometry
    const triangle = [new T.Vector3(),new T.Vector3(),new T.Vector3()]
    const graph = new Map()
    function node(a,b) {
      const t = (height-a.y)/(b.y-a.y)
      const x = Math.round((a.x+t*(b.x-a.x))*1000)
      const z = Math.round((a.z+t*(b.z-a.z))*1000)
      const key = x+","+z
      if (!graph.has(key)) graph.set(key,{p:new T.Vector2(x/1000,z/1000),neighbors:new Set()})
      return graph.get(key)
    }
    for (let i=0; i<(index?.count ?? position.count); i+=3) {
      for (let j=0;j<3;j++) triangle[j].fromBufferAttribute(position,index ? index.getX(i+j) : i+j)
        .applyMatrix4(mesh.matrixWorld)
      let first = null
      for (let j=0;j<3;j++) {
        const a = triangle[j], b = triangle[(j+1)%3]
        if ((a.y<height)===(b.y<height)) continue
        const next = node(a,b)
        if (!first) first = next
        else if (next!==first) {
          first.neighbors.add(next)
          next.neighbors.add(first)
          edges.push(first.p.x,height-.001,first.p.y,next.p.x,height-.001,next.p.y)
        }
      }
    }
    const fill = []
    for (const start of graph.values()) {
      if (start.visited || start.neighbors.size !== 2) continue
      const polygon = []
      let current=start, previous
      while (!current.visited && current.neighbors.size === 2) {
        current.visited = true
        polygon.push(current.p)
        const [a,b] = current.neighbors
        const next = a===previous ? b : a
        previous = current
        current = next
      }
      if (current!==start || polygon.length<3) continue
      const size = new T.Box2().setFromPoints(polygon).getSize(new T.Vector2())
      if (Math.min(size.x,size.y)>1.6 && !name.startsWith("钟楼")) continue
      for (const tri of T.ShapeUtils.triangulateShape(polygon,[]))
        for (const k of tri) fill.push(polygon[k].x,height-.002,polygon[k].y)
    }
    if (!fill.length) return
    const geometry = new T.BufferGeometry()
    geometry.setAttribute("position",new T.Float32BufferAttribute(fill,3))
    const cap = new T.Mesh(geometry,ink)
    cap.userData.source = part
    add(cap,link)
  })
  const line = new T.LineBasicMaterial({color:0x293d47,toneMapped:false})
  for (const edges of [bodyEdges,linkEdges]) {
    if (!edges.length) continue
    const outline = new T.BufferGeometry()
    outline.setAttribute("position",new T.Float32BufferAttribute(edges,3))
    add(new T.LineSegments(outline,line),edges===linkEdges)
  }
  scene.add(layer)
  return layer
}

function draw() {
  if (!pending) pending = requestAnimationFrame(() => {
    pending = 0
    // 远处鸟瞰时收紧深度范围，让薄石材和接缝在缩放中保持清晰。
    if (camera.isPerspectiveCamera) {
      camera.near = Math.max(.05,(camera.position.distanceTo(center)-radius)*.05)
      camera.updateProjectionMatrix()
    }
    renderer.render(scene,camera)
  })
}

function lighting(bounds) {
  // 仅用于交互预览。底面只接收阴影，下载得到的 GLB 不含展示环境。
  const room = new RoomEnvironment()
  const pmrem = new T.PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(room, .04).texture
  scene.environmentIntensity = .22
  room.dispose()
  pmrem.dispose()
  const sun = new T.DirectionalLight(0xfff4e4, 1.88)
  sun.position.copy(center).addScaledVector(new T.Vector3(-1,1.72,.86),radius*1.5)
  sun.target.position.copy(center)
  sun.castShadow = true
  sun.shadow.mapSize.set(2048,2048)
  const span = radius*1.1
  Object.assign(sun.shadow.camera,{near:radius,far:radius*6,left:-span,right:span,top:span,bottom:-span})
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias = radius*.00068
  sun.shadow.bias = -.00006
  const fill = new T.DirectionalLight(0xe7f5ff,.84)
  fill.position.set(1,.67,-1.2)
  scene.add(sun,sun.target,fill,new T.HemisphereLight(0xf0f8ff,0xffe9d8,1.18))
  floor = new T.Mesh(new T.PlaneGeometry(radius*8,radius*8),new T.ShadowMaterial({opacity:.15}))
  floor.rotation.x = -Math.PI/2
  floor.position.set(center.x,bounds.min.y-.018,center.z)
  floor.receiveShadow = true
  scene.add(floor)
}

function highlight(object) {
  for (const [mesh,material] of selected) {
    mesh.material.dispose()
    mesh.material = material
  }
  selected = []
  const group = partOf(object)
  get("aside").hidden = !group
  get("#part").textContent = group?.userData.part || group?.name || ""
  group?.traverse(child => {
    if (!child.isMesh) return
    selected.push([child,child.material])
    child.material = child.material.clone()
    child.material.emissive?.set(0xc55723)
    child.material.emissiveIntensity = .78
  })
  if (group) for (const cap of capLayers.get(active)?.children || []) {
    if (cap.userData.source !== group) continue
    selected.push([cap,cap.material])
    cap.material = cap.material.clone()
    cap.material.color.set(0xd5582c)
  }
  draw()
}

function showParts(group,show) {
  highlight(null)
  group.visible = show
  for (const obj of group.parts) obj.visible = show
  group.button.setAttribute("aria-pressed",String(show))
  group.button.title = (show ? "隐藏" : "显示") + group.label
  renderer.shadowMap.needsUpdate = true
  pickable = []
  root.traverseVisible(obj => { if (obj.isMesh) pickable.push(obj) })
}

// 分别拟合每个网格的包围盒。镜头对准投影轮廓中心，钟楼以外不会为塔尖留空。
function framing(axis, aspect, perspective, focusLinks) {
  const right = new T.Vector3(0,1,0).cross(axis).normalize()
  const up = new T.Vector3().crossVectors(axis,right)
  const slope = perspective ? Math.tan(T.MathUtils.degToRad(13))/1.14 : 0
  let l=Infinity, r=-Infinity, b=Infinity, t=-Infinity
  for (const p of focusLinks ? linkCorners : corners) {
    const x=p.dot(right), y=p.dot(up), dz=p.dot(axis)*slope
    l = Math.min(l,x-dz*aspect)
    r = Math.max(r,x+dz*aspect)
    b = Math.min(b,y-dz)
    t = Math.max(t,y+dz)
  }
  const target = (focusLinks ? linkCenter : center).clone().addScaledVector(right,(l+r)/2).addScaledVector(up,(b+t)/2)
  const span = Math.max((r-l)/aspect,t-b)/2
  return {target, half:span*1.14, distance:perspective ? span/slope : radius*4}
}

function openingView() {
  const id = location.hash.slice(1)
  return (id==="links" && linkCorners.length) || Object.hasOwn(entrances,id) ? id : home
}

function selectView(id) {
  // 东侧特写暂时让出前景。西门与北门不改变连廊显隐。
  const show = id==="links" || (id!=="entry" && id!=="entrySE" && linksWanted)
  if (show!==links.visible) showParts(links,show)
  place(id)
}

function place(id) {
  active = id
  controls?.dispose()
  highlight(null)
  const width = Math.max(stage.clientWidth,1), height = Math.max(stage.clientHeight,1)
  renderer.setSize(width,height,false)
  const aspect = width/height
  const heightCut = inside ? sections[id] : undefined
  const cut = heightCut !== undefined
  renderer.clippingPlanes = cut ? [new T.Plane(new T.Vector3(0,-1,0),heightCut)] : []
  if (cut && !capLayers.has(id)) capLayers.set(id,cutLayer(heightCut))
  for (const [key,layer] of capLayers) layer.visible = key===id
  if (!cut && !renderer.shadowMap.enabled) renderer.shadowMap.needsUpdate = true
  renderer.shadowMap.enabled = !cut
  const entry = entrances[id]
  const perspective = !!entry || id === "sw" || id === "ne" || id === "links"
  floor.visible = perspective
  const axis = (entry ? entry.eye.clone().sub(entry.target) : new T.Vector3(...directions[cut ? "top" : id])).normalize()
  const {target,half,distance} = entry ? {target:entry.target,distance:entry.eye.distanceTo(entry.target)}
    : framing(axis,aspect,perspective,id==="links")
  if (cut) target.y = heightCut - 1.35
  // 比预设画幅窄时保留水平视角，防止竖屏裁掉顶棚两端。
  const fov = entry ? 2*T.MathUtils.radToDeg(Math.atan(
    Math.tan(T.MathUtils.degToRad(entry.fov/2))*Math.max(1,entry.aspect/aspect)
  )) : 26
  const far = Math.max(40*radius,10*distance)
  camera = perspective ? new T.PerspectiveCamera(fov,aspect,radius*.002,far)
    : new T.OrthographicCamera(-half*aspect,half*aspect,half,-half,radius*.002,far)
  controls = new OrbitControls(camera,canvas)
  controls.target.copy(target)
  camera.position.copy(target).addScaledVector(axis,distance)
  controls.minDistance = radius*.05
  controls.maxDistance = far/2
  controls.minZoom = .2
  controls.maxZoom = 45
  controls.maxPolarAngle = Math.PI/2 + (entry ? .16 : .0001)
  controls.update()
  const mark = on => {
    for (const b of buttons) b.setAttribute("aria-pressed",String(on && b.dataset.view === id))
  }
  mark(true)
  controls.addEventListener("change",() => {
    mark(cut || camera.getWorldDirection(new T.Vector3()).dot(axis) < -.99999)
    draw()
  })
  draw()
}

function pick(event) {
  const box = canvas.getBoundingClientRect()
  ray.setFromCamera(new T.Vector2((event.clientX-box.left)/box.width*2-1,
    1-(event.clientY-box.top)/box.height*2), camera)
  const layer = capLayers.get(active)
  if (!layer) return ray.intersectObjects(pickable,false)[0]?.object
  const items = pickable.concat(layer.children.filter(o=>o.isMesh && o.visible))
  const obj = ray.intersectObjects(items,false).find(h => h.point.y <= sections[active])?.object
  return obj?.userData.source || obj
}

function fallback() {
  get("#hero").hidden = false
  stands.button.hidden = links.button.hidden = get("aside").hidden = get("nav").hidden = canvas.hidden = true
  get("#status").textContent = "当前显示" + (inside ? "一层剖面图" : "外观渲染图") + "。请在支持 WebGL 2 的浏览器中查看三维模型。"
}

async function start() {
  const zip = Uint8Array.from(atob(get("#model").textContent), c => c.charCodeAt(0))
  const bytes = await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()
  get("#download").href = URL.createObjectURL(new Blob([bytes],{type:"model/gltf-binary"}))
  get("#download").hidden = false
  renderer = new T.WebGLRenderer({canvas,alpha:true,antialias:true})
  renderer.setPixelRatio(Math.min(devicePixelRatio,2))
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFShadowMap
  renderer.shadowMap.autoUpdate = false
  renderer.toneMapping = T.NeutralToneMapping
  root = (await new GLTFLoader().parseAsync(bytes,"")).scene
  const box = new T.Box3().setFromObject(root,true)
  center = box.getCenter(new T.Vector3())
  radius = box.getSize(new T.Vector3()).length()/2
  root.traverse(mesh => {
    if (mesh.userData.part?.startsWith("高看台")) stands.parts.push(mesh)
    if (isLink(mesh.userData.part)) links.parts.push(mesh)
    if (!mesh.isMesh) return
    const bounds = new T.Box3().setFromObject(mesh)
    const link = isLink(partOf(mesh).userData.part)
    for (let i=0; i<8; i++) {
      const p = new T.Vector3(i&1 ? bounds.max.x : bounds.min.x,
        i&2 ? bounds.max.y : bounds.min.y, i&4 ? bounds.max.z : bounds.min.z)
      if (link) linkCorners.push(p.clone())
      corners.push(p.sub(center))
    }
    mesh.castShadow = !mesh.material.transparent
    mesh.receiveShadow = true
    if (mesh.material.transparent) mesh.material.depthWrite = false
  })
  if (linkCorners.length) {
    new T.Box3().setFromPoints(linkCorners).getCenter(linkCenter)
    for (const p of linkCorners) p.sub(linkCenter)
  }
  scene.add(root)
  lighting(box)
  showParts(stands,true)
  stands.button.hidden = !stands.parts.length
  stands.button.onclick = () => showParts(stands,!stands.visible)
  links.button.hidden = !links.parts.length
  links.button.onclick = () => {
    showParts(links,!links.visible)
    if (active!=="entry" && active!=="entrySE") linksWanted = links.visible
  }
  for (const button of buttons) button.onclick = () => selectView(button.dataset.view)
  get("#reset").onclick = () => {
    showParts(stands,true)
    linksWanted = true
    selectView(openingView())
  }
  window.addEventListener("hashchange",() => selectView(openingView()))
  get("#close").onclick = () => highlight(null)
  window.addEventListener("keydown",e => { if (e.key === "Escape") highlight(null) })
  canvas.addEventListener("webglcontextlost",fallback)
  canvas.addEventListener("pointerdown",e => {
    pointer = e.button === 0 && e.isPrimary ? e : null
  })
  canvas.addEventListener("pointerup", e => {
    if (pointer && e.pointerId === pointer.pointerId &&
      Math.hypot(e.clientX-pointer.clientX,e.clientY-pointer.clientY) < 4)
      highlight(pick(e))
    pointer = null
  })
  get("nav").hidden = false
  get("#status").textContent = matchMedia("(pointer: coarse)").matches
    ? "单指旋转　双指缩放或平移　轻触查看构件"
    : "拖动旋转　·　右键平移　·　滚轮缩放　·　单击查看构件"
  selectView(openingView())
  renderer.render(scene,camera)
  get("#hero").hidden = true
  new ResizeObserver(() => place(active)).observe(stage)
}

start().catch(error => { console.error(error); fallback() })
