import * as T from "three"
import {OrbitControls} from "three/addons/controls/OrbitControls.js"
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js"
import {RoomEnvironment} from "three/addons/environments/RoomEnvironment.js"
import {Reflector} from "three/addons/objects/Reflector.js"

const $ = q => document.querySelector(q)
const all = q => document.querySelectorAll(q)
const stage = $("main"), canvas = $("canvas"), menu = $("details"), note = $("aside")
const xyz = ([east,north,z]) => new T.Vector3(east,z,-north)
const scene = new T.Scene(), ray = new T.Raycaster()
const names = {huilan:"蕙兰雅苑", jinsong:"劲松雅苑", hall:"共用玻璃厅", yuxin:"育心湖"}
const cut = 2.18
const views = {
  all: {angle:[.26,-1,.61]},
  lake: {eye:[-28,-28.6,.95], look:[5,-5,8.1], fov:82},
  door: {eye:[0,-18.9,2.69], look:[0,0,3.85], fov:74},
  plan: {},
  west: {eye:[-53.65,14.2,13], look:[-32,43,11.48], fov:78},
  east: {eye:[46,54,13.1], look:[35,17,10.4], fov:82},
  huilan: {angle:[.72,-1,.74]},
  jinsong: {angle:[-.72,-1,.74]},
  hall: {angle:[-.35,-1,.20]},
  yuxin: {angle:[.5,-1,.82]}
}
let renderer, camera, controls, root, section, shadow, selected, down, walk, reflection
let meshes = [], corners = [], pending = 0, changed = false, id = "all"

function part(mesh) {
  while (mesh.parent && !mesh.userData.part) mesh = mesh.parent
  return mesh
}

function lights() {
  const room = new RoomEnvironment(), pmrem = new T.PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(room,.035).texture
  scene.environmentIntensity = .23
  room.dispose()
  pmrem.dispose()
  const sun = new T.DirectionalLight(0xffedd6,2.48)
  sun.position.set(-105,163,78)
  sun.target.position.set(0,0,-18)
  sun.castShadow = true
  const size = Math.min(4096, renderer.capabilities.maxTextureSize, innerWidth<700 ? 2048 : 4096)
  sun.shadow.mapSize.set(size,size)
  Object.assign(sun.shadow.camera,{left:-109,right:109,top:102,bottom:-102,near:65,far:360})
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.bias = -.00006
  sun.shadow.normalBias = .038
  sun.shadow.radius = 1.6
  const rim = new T.DirectionalLight(0xdcecff,.61)
  rim.position.set(.9,.7,-.7)
  scene.add(sun,sun.target,rim,new T.HemisphereLight(0xf3fbff,0xffecdc,1.51))
  shadow = new T.Mesh(new T.PlaneGeometry(450,450),new T.ShadowMaterial({color:0x304238,opacity:.17}))
  shadow.rotation.x = -Math.PI/2
  shadow.receiveShadow = true
  scene.add(shadow)
}

// 在导出的微波水面上方叠加实景倒影，波纹按米制坐标扰动。低配置设备保留基础材质。
function water(mesh) {
  if (!renderer.extensions.has("EXT_color_buffer_float")) return
  const bounds=new T.Box3().setFromObject(mesh), size=bounds.getSize(new T.Vector3())
  const shader={
    name:"LakeReflection", uniforms:Reflector.ReflectorShader.uniforms,
    vertexShader:`
      uniform mat4 textureMatrix;
      varying vec4 projected;
      varying vec3 surface;
      void main() {
        projected = textureMatrix * vec4(position,1.);
        surface = (modelMatrix * vec4(position,1.)).xyz;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
      }`,
    fragmentShader:`
      uniform sampler2D tDiffuse;
      varying vec4 projected;
      varying vec3 surface;
      void main() {
        vec2 st = projected.xy/projected.w;
        vec2 p = surface.xz;
        float wave = sin(p.x*4.+p.y*26.+sin(p.x*8.-p.y*2.))
                   + .64*sin(p.y*32.-p.x*7.) + .4*cos(p.x*15.+p.y*56.);
        float fade = clamp(1.1-length(fwidth(surface.xz))*2.,.13,1.);
        st += fade*wave*vec2(.0015,.006);
        vec4 image = texture2D(tDiffuse,st);
        vec3 sky = vec3(.68,.80,.89);
        vec3 viewDir = normalize(cameraPosition-surface);
        float fresnel = .17+.32*pow(clamp(1.-viewDir.y,0.,1.),3.);
        gl_FragColor = vec4(mix(sky,image.rgb,image.a), fresnel+.023*wave*fade);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  }
  reflection = new Reflector(new T.PlaneGeometry(size.x,size.z),{
    shader,textureWidth:800,textureHeight:512,multisample:0,clipBias:.0002
  })
  Object.assign(reflection.material,{transparent:true,depthWrite:false})
  reflection.position.copy(bounds.getCenter(new T.Vector3()))
  reflection.position.y=bounds.max.y+.008
  reflection.rotation.x=-Math.PI/2
  scene.add(reflection)
}

// 首层墙柱按实际三角面剖切。仅填充闭合轮廓，不用外接矩形封住门洞。
function caps() {
  const layer = new T.Group()
  const fill = new T.MeshBasicMaterial({color:0x75837f,side:T.DoubleSide,toneMapped:false})
  for (const mesh of meshes) {
    const bounds = new T.Box3().setFromObject(mesh)
    if (bounds.min.y>=cut || bounds.max.y<=cut || mesh.material.transparent) continue
    const graph = new Map(), vertices = []
    const block = part(mesh).userData.part.endsWith("1层 · 楼板与宿舍体块")
    const {index, attributes:{position}} = mesh.geometry
    const triangle = [new T.Vector3(), new T.Vector3(), new T.Vector3()]
    function joint(a,b) {
      const t = (cut-a.y)/(b.y-a.y)
      const x = Math.round(1000*T.MathUtils.lerp(a.x,b.x,t))
      const z = Math.round(1000*T.MathUtils.lerp(a.z,b.z,t))
      const key = x+","+z
      if (!graph.has(key)) graph.set(key,{p:new T.Vector2(x/1000,z/1000),links:new Set()})
      return graph.get(key)
    }
    for (let i=0; i<(index?.count ?? position.count); i+=3) {
      for (let j=0;j<3;j++) triangle[j].fromBufferAttribute(position,index?index.getX(i+j):i+j)
        .applyMatrix4(mesh.matrixWorld)
      // 相邻寝室共面，截线可能在墙角重合。首层实体为整层直棱柱，直接取其顶面投影。
      if (block) {
        if (triangle.every(v=>v.y>cut)) for (const v of triangle) vertices.push(v.x,cut-.003,v.z)
        continue
      }
      let first
      for (let j=0;j<3;j++) {
        const a=triangle[j], b=triangle[(j+1)%3]
        if ((a.y<cut)===(b.y<cut)) continue
        const next=joint(a,b)
        if (!first) first=next
        else if (first!==next) {
          first.links.add(next)
          next.links.add(first)
        }
      }
    }
    // 两块房间体量会共用一条边。按极角为每条有向边选下一条，逐一遍历有界面。
    for (const n of graph.values()) {
      const angle=q=>Math.atan2(q.p.y-n.p.y,q.p.x-n.p.x)
      n.links=[...n.links].sort((a,b)=>angle(a)-angle(b))
      n.used=new Set()
    }
    for (const start of graph.values()) for (const next of start.links) {
      if (start.used.has(next)) continue
      const path = []
      let a=start,b=next
      while (!a.used.has(b)) {
        a.used.add(b)
        path.push(a.p)
        const turn=b.links.at(b.links.indexOf(a)-1)
        a=b
        b=turn
      }
      if (a!==start || path.length<3 || T.ShapeUtils.area(path)<.0001) continue
      for (const face of T.ShapeUtils.triangulateShape(path,[]))
        for (const k of face) vertices.push(path[k].x,cut-.003,path[k].y)
    }
    if (!vertices.length) continue
    const geometry = new T.BufferGeometry()
    geometry.setAttribute("position",new T.Float32BufferAttribute(vertices,3))
    const cap = new T.Mesh(geometry,fill)
    cap.userData.source = mesh
    layer.add(cap)
  }
  scene.add(layer)
  return layer
}

// 标线在玻璃门以内才分叉。轨迹、按钮和漫游镜头都从同一组米制坐标计算。
const lane = side => [[0,-4],[0,7],[30*side,7],[30*side,19]]
const tint = side => side<0 ? "#b5541d" : "#09766a"
function paths() {
  const w=stage.clientWidth, h=stage.clientHeight
  const project = ([x,y]) => {
    const v = xyz([x,y,0]).project(camera)
    return [(1+v.x)*w/2,(1-v.y)*h/2]
  }
  function label(node,[x,y]) {
    node.style.left=x+"px"
    node.style.top=y+"px"
  }
  const [start,split] = lane(1).map(project)
  const r = T.MathUtils.clamp(Math.abs(start[1]-split[1])*.03,2,6)
  const lines = [[start,split,"#314744"]]
  for (const el of all("[data-walk]")) {
    const s=Number(el.dataset.walk)
    const [,,turn,end]=lane(s).map(project)
    lines.push([split,turn,end,tint(s)])
    el.style.background=tint(s)
    label(el,end)
  }
  label($("#paths span"),start)
  const strokes = halo => lines.map(line => {
    const d = line.slice(0,-1).map(pt=>pt.join(",")).join(" ")
    return '<polyline points="'+d+'" fill="none" stroke="'+(halo?"white":line.at(-1))+
      '" stroke-width="'+(2*r+(halo?3:0))+'"/>'
  }).join("")
  const arrows = lines.map(([a,b])=>{
    const angle=Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI
    return '<path transform="translate('+[(a[0]+b[0])*.5,(a[1]+b[1])*.5]+') rotate('+angle+') scale('+r+
      ')" d="M-1.3 -.66 .3 0 -1.3 .66 L.42 .66 1.9 0 .42 -.66Z" fill="white" stroke="none"/>'
  }).join("")
  $("#paths>svg").innerHTML = strokes(true)+strokes(false)+arrows+
    '<circle cx="'+split[0]+'" cy="'+split[1]+'" r="'+(r+3)+'" stroke="#314744" stroke-width="3" fill="white"/>'
}

function draw() {
  if (pending || !camera) return
  pending = requestAnimationFrame(time => {
    pending=0
    if (walk && !walk.paused) step(time)
    if (views[id].angle) {
      camera.near = T.MathUtils.clamp(controls.getDistance()*.01,.035,5)
      camera.updateProjectionMatrix()
    }
    if (reflection) reflection.visible=!walk && ["lake","all","yuxin","door"].includes(id)
    renderer.render(scene,camera)
    if (id==="plan" && !walk) paths()
    if (!walk) $("#north svg").style.transform="rotate("+controls.getAzimuthalAngle()+"rad)"
  })
}

function highlight(hit) {
  if (selected) for (const [m,mat] of selected) {
    m.material.dispose()
    m.material=mat
  }
  selected=[]
  note.hidden=!hit
  if (!hit) return draw()
  const group=part(hit)
  $("aside span").textContent=group.userData.part
  group.traverse(child=>{
    if (!child.isMesh) return
    selected.push([child,child.material])
    child.material = child.material.clone()
    child.material.emissive?.set(0xCE5C1E)
  })
  draw()
}

// 用各部件投影后的边界拟合视口，切换单体和竖屏时保留完整轮廓。
function framing(w,h) {
  const axis = xyz(views[id].angle).normalize()
  const right = new T.Vector3(0,1,0).cross(axis).normalize()
  const up = new T.Vector3().crossVectors(axis,right)
  const margin = w<=610 ? 1.1 : 1.17
  const ty = Math.tan(T.MathUtils.degToRad(camera.fov/2))/margin
  const tx = ty*w/h
  let l=Infinity,r=-Infinity,b=Infinity,t=-Infinity
  for (const pt of corners) {
    const x=pt.dot(right), y=pt.dot(up), z=pt.dot(axis)
    l=Math.min(l,x-z*tx)
    r=Math.max(r,x+z*tx)
    b=Math.min(b,y-z*ty)
    t=Math.max(t,y+z*ty)
  }
  const distance=Math.max((r-l)/tx,(t-b)/ty)*.5
  controls.target.copy(right).multiplyScalar((r+l)*.5).addScaledVector(up,(t+b)*.5)
  camera.position.copy(controls.target).addScaledVector(axis,distance)
}

function resize() {
  const w=stage.clientWidth, h=stage.clientHeight
  if (!camera || !w || !h) return
  renderer.setSize(w,h,false)
  const aspect=w/h, view=views[id]
  if (camera.isOrthographicCamera) {
    const px=Math.min(w/(w<=610 ? 85:77),h/36)
    Object.assign(camera,{left:-w/(2*px),right:w/(2*px),top:h/(2*px),bottom:-h/(2*px)})
  } else {
    camera.aspect=aspect
    if (walk || view.eye) {
      const field=T.MathUtils.degToRad((walk ? 92 : view.fov)/2)
      camera.fov=2*T.MathUtils.radToDeg(Math.atan(Math.tan(field)/T.MathUtils.clamp(aspect,.76,1.9)))
    } else {
      camera.fov=2*T.MathUtils.radToDeg(Math.atan(.29/Math.min(aspect,1.15)))
      if (!changed) framing(w,h)
    }
  }
  camera.updateProjectionMatrix()
  if (!walk) controls.update()
  draw()
}

function place(view) {
  id = view
  walk=null
  changed=false
  controls?.dispose()
  highlight(null)
  const {eye,look}=views[id], plan=id==="plan"
  $(".stack").hidden=false
  $("#pause").hidden=true
  $("#paths").hidden=!plan
  stage.classList.remove("walking")
  stage.classList.toggle("closeup",!!eye)
  menu.open=false
  $("summary span").textContent=names[id] || "单独查看"
  for (const el of all("[data-view]")) {
    const key=el.closest("details") && !names[id] ? "all" : id
    el.setAttribute("aria-pressed",el.dataset.view===key)
  }
  $("p").textContent=plan ? "从湖边进入共用玻璃厅，左转去蕙兰，右转去劲松。点击苑名可沿路线走入中庭。"
    : eye ? "拖动环视　·　滚轮缩放　·　点击查看构件"
    : "拖动旋转　·　滚轮缩放　·　右键平移　·　点击查看构件"
  meshes=[]
  corners=[]
  root.traverse(mesh=>{
    if (!mesh.isMesh) return
    mesh.visible=!names[id] || part(mesh).userData.part.split(" / ")[0]===names[id]
    if (!mesh.visible) return
    meshes.push(mesh)
    const {min,max}=new T.Box3().setFromObject(mesh)
    for (let i=0;i<8;i++) corners.push(new T.Vector3(i&1 ? min.x:max.x,i&2 ? min.y:max.y,i&4 ? min.z:max.z))
  })
  if (plan && !section) section=caps()
  if (section) section.visible=plan
  renderer.clippingPlanes=plan ? [new T.Plane(new T.Vector3(0,-1,0),cut)] : []
  shadow.visible=renderer.shadowMap.enabled=!plan
  shadow.position.y=new T.Box3().setFromPoints(corners).min.y-.03
  renderer.shadowMap.needsUpdate=true
  camera=plan ? new T.OrthographicCamera(-1,1,1,-1,.05,800) : new T.PerspectiveCamera(30,1,.23,2000)
  controls=new OrbitControls(camera,canvas)
  controls.enableRotate=!plan
  controls.minDistance=.2
  controls.maxDistance=900
  controls.maxPolarAngle=eye ? Math.PI-.01 : Math.PI/2
  controls.minZoom=.25
  controls.maxZoom=24
  controls.zoomToCursor=!eye
  if (eye) {
    camera.position.copy(xyz(eye))
    controls.target.copy(xyz(look)).sub(camera.position).setLength(.36).add(camera.position)
    controls.rotateSpeed=-.46
    controls.enableZoom=controls.enablePan=false
  } else if (plan) {
    controls.target.copy(xyz([0,7.5,0]))
    camera.position.copy(xyz([0,7.499,130]))
    controls.mouseButtons.LEFT=T.MOUSE.PAN
    controls.touches.ONE=T.TOUCH.PAN
  }
  controls.addEventListener("start",()=>changed=true)
  controls.addEventListener("change",draw)
  resize()
}

function navigate(view) {
  history.replaceState(null,"","#"+view)
  place(view)
}

function zoom(scale) {
  if (walk) return
  changed=true
  if (views[id].eye || camera.isOrthographicCamera) {
    camera.zoom = T.MathUtils.clamp(camera.zoom*scale,views[id].eye ? .7 : .25,views[id].eye ? 5 : 24)
    camera.updateProjectionMatrix()
  } else camera.position.lerp(controls.target,1-1/scale)
  controls.update()
  draw()
}

function follow(s) {
  highlight(null)
  controls.dispose()
  section.visible=false
  renderer.clippingPlanes=[]
  renderer.shadowMap.enabled=renderer.shadowMap.needsUpdate=true
  $("#paths").hidden=$(".stack").hidden=true
  note.hidden=$("#pause").hidden=false
  $("#pause").textContent="暂停"
  $("aside span").textContent="共用玻璃厅　→　"+(s<0 ? "蕙兰雅苑":"劲松雅苑")
  $("p").textContent="点击 × 或按 Esc 返回分流图"
  stage.classList.add("closeup","walking")
  camera=new T.PerspectiveCamera(55,1,.23,650)
  const pts=lane(s).map(([x,y])=>xyz([x,y,1.62]))
  const path = new T.CurvePath()
  let a=pts[0]
  for (let i=1;i<pts.length-1;i++) {
    const b=pts[i]
    const before=b.clone().add(a.clone().sub(b).setLength(1.4))
    const after=b.clone().add(pts[i+1].clone().sub(b).setLength(1.4))
    path.add(new T.LineCurve3(a,before))
    path.add(new T.QuadraticBezierCurve3(before,b,after))
    a=after
  }
  path.add(new T.LineCurve3(a,pts.at(-1)))
  walk={path,elapsed:0,prev:0,paused:false}
  resize()
}

function step(time) {
  const {path,prev}=walk
  if (prev) walk.elapsed+=Math.min(time-prev,150)
  walk.prev=time
  const t=Math.min(walk.elapsed/15500,1)
  camera.position.copy(path.getPoint(t))
  const look=path.getPoint(Math.min(1,t+.037)).sub(path.getPoint(Math.max(0,t-.017))).normalize()
  look.y=.014+Math.max(0,t-.89)*1.25
  camera.lookAt(look.add(camera.position))
  if (t===1) {
    walk.paused=true
    $("#pause").textContent="重播"
  } else draw()
}

function close() {
  if (menu.open) menu.open=false
  else if (walk) place("plan")
  else highlight(null)
}

function inputs() {
  for (const el of all("[data-view]")) el.onclick=()=>navigate(el.dataset.view)
  for (const el of all("[data-walk]")) el.onclick=()=>follow(Number(el.dataset.walk))
  $("#close").onclick=close
  $("#pause").onclick=()=>{
    walk.paused=!walk.paused
    if (walk.elapsed>=15500) walk.elapsed=0
    walk.prev=0
    $("#pause").textContent=walk.paused?"继续":"暂停"
    draw()
  }
  $("#plus").onclick=()=>zoom(1.25)
  $("#minus").onclick=()=>zoom(.8)
  $("#reset").onclick=()=>place(id)
  $("#full").hidden=!document.fullscreenEnabled
  $("#full").onclick=()=>document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
  $("#north").onclick=()=>{
    const offset=camera.position.clone().sub(controls.target)
    offset.applyAxisAngle(new T.Vector3(0,1,0),-controls.getAzimuthalAngle())
    camera.position.copy(controls.target).add(offset)
    changed=true
    controls.update()
  }
  canvas.addEventListener("wheel",e=>{
    if (walk || !views[id].eye) return
    e.preventDefault()
    zoom(Math.exp(-Math.sign(e.deltaY)*.10))
  },{passive:false})
  let gap=0
  const distance=([a,b])=>Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)
  canvas.addEventListener("touchstart",e=>{gap=e.touches.length===2 ? distance(e.touches) : 0},{passive:true})
  canvas.addEventListener("touchmove",e=>{
    if (!gap || e.touches.length!==2 || !views[id].eye) return
    const next=distance(e.touches)
    zoom(next/gap)
    gap=next
  },{passive:true})
  canvas.addEventListener("pointerdown",e=>down=e.isPrimary && e.button===0 ? e : null)
  canvas.addEventListener("pointerup",e=>{
    if (walk || !down || down.pointerId!==e.pointerId || Math.hypot(e.clientX-down.clientX,e.clientY-down.clientY)>4) return
    const box=canvas.getBoundingClientRect()
    ray.setFromCamera(new T.Vector2((e.clientX-box.left)*2/box.width-1,1-(e.clientY-box.top)*2/box.height),camera)
    const plan=id==="plan"
    const hits=ray.intersectObjects(plan ? meshes.concat(section.children) : meshes,false)
    const hit=hits.find(h=>!plan || h.point.y<=cut)?.object
    highlight(hit?.userData.source || hit)
  })
  document.addEventListener("pointerdown",e=>{ if (!menu.contains(e.target)) menu.open=false })
  window.addEventListener("keydown",e=>{ if (e.key==="Escape") close() })
  window.addEventListener("hashchange",()=>place(route()))
  new ResizeObserver(resize).observe(stage)
}

function route() {
  const key=location.hash.slice(1)
  return Object.hasOwn(views,key) ? key : "all"
}

function fallback(error) {
  console.error(error)
  for (const el of all("canvas,details,.stack,nav,aside,#paths")) el.hidden=true
  const hero=$("#hero")
  hero.hidden=!hero.dataset.image
  if (!hero.hidden) hero.src=hero.dataset.image
  $("p").textContent="三维预览无法载入。请在支持 WebGL 2 的新版 Edge 或 Chrome 中打开。"
}

async function start() {
  const data=$("#model").textContent
  const zip=Uint8Array.fromBase64 ? Uint8Array.fromBase64(data) : Uint8Array.from(atob(data),c=>c.charCodeAt(0))
  const bytes=await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()
  $("a").href=URL.createObjectURL(new Blob([bytes],{type:"model/gltf-binary"}))
  $("a").hidden=false
  renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true})
  renderer.setPixelRatio(Math.min(devicePixelRatio,2))
  renderer.toneMapping=T.NeutralToneMapping
  renderer.shadowMap.autoUpdate=false
  renderer.shadowMap.type=T.PCFShadowMap
  root=(await new GLTFLoader().parseAsync(bytes,"")).scene
  scene.add(root)
  root.updateMatrixWorld(true)
  const found=new Set()
  root.traverse(mesh=>{
    if (!mesh.isMesh) return
    mesh.castShadow=!mesh.material.transparent
    mesh.receiveShadow=true
    if (mesh.material.transparent) mesh.material.depthWrite=false
    if (mesh.material.name==="Pond") water(mesh)
    found.add(part(mesh).userData.part.split(" / ")[0])
  })
  for (const title of Object.values(names)) if (!found.has(title)) throw new Error("未找到模型分组 "+title)
  lights()
  menu.hidden=$("nav").hidden=false
  inputs()
  canvas.addEventListener("webglcontextlost",fallback)
  place(route())
}
start().catch(fallback)
