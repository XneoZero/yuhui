// 首层窗的两个近景共用同一坐标，X 向东、Y 向北、Z 向上。
export function windowCamera(school, wing, shot) {
  const sign = wing==="north" ? 1 : -1
  const y = sign===1 ? 19.2 : -19.70
  const h = school==="Boya" ? 1.20 : .24
  const label = sign===1 ? "北翼" : "南翼"
  if (shot==="slider") return {
    eye:[0,y-sign*2.45,h+1.71], aim:[0,y,h+1.91], fov:94,
    title:label+"推拉窗", note:"中间两扇沿双轨向两侧滑动"
  }
  if (shot==="louver") return {
    eye:[-2.24*sign,36.95*sign,h+1.77], aim:[0,31.15*sign,h+1.69], fov:77,
    title:label+"百叶窗", note:"从室外看横向百叶和后侧玻璃"
  }
  return null
}

export function windowShot(id) {
  return id==="slider" || id==="louver" ? id : "plan"
}

// 按两排工具栏之间实际可见的高度取景，避免标题压在活动窗扇和上亮上。
export function fitSlider(canvas, camera) {
  const rect = canvas.getBoundingClientRect()
  const top = document.querySelector(".title").getBoundingClientRect().bottom + 9
  const floor = document.getElementById("levels")?.getBoundingClientRect()
  const bottom = (floor && floor.width > floor.height ? floor.top :
    document.getElementById("views").getBoundingClientRect().top) - 10
  const tangent = Math.max(1.065/Math.max(.36,camera.aspect),.39*rect.height/Math.max(108,bottom-top))
  camera.fov = 360/Math.PI*Math.atan(tangent)
  return rect.top + rect.height*.5 - (top+bottom)*.5
}

export function attachSashes(root) {
  const groups = []
  for (const wing of ["南","北"]) {
    for (const [panel,travel] of [["左",-.90],["右",.90]]) {
      // 多材质的窗扇会带有多个子网格，只移动 Blender 导出的顶层节点。
      const node = root.getObjectByName("F1_"+wing+"翼推拉窗"+panel+"扇")
      if (node) groups.push({node,x:node.position.x,travel})
    }
  }
  return {groups, position:0, open:false, frame:0}
}

export function installWindowControls(onView, redraw) {
  const box = document.getElementById("windowTools")
  const shots = document.createElement("div")
  shots.id = "shots"
  shots.setAttribute("role","group")
  shots.setAttribute("aria-label","首层教室视角")
  for (const [id,label] of [["plan","俯看"],["slider","推拉窗"],["louver","百叶窗"]]) {
    const b = document.createElement("button")
    b.dataset.shot = id
    b.textContent = label
    b.onclick = ()=>onView(id)
    shots.append(b)
  }
  box.append(shots)
  const toggle = document.createElement("button")
  toggle.id = "slideWindow"
  toggle.hidden = true
  toggle.title = "同时开关南北两翼的首层推拉窗"
  document.querySelector(".title h2").append(toggle)
  let current
  function setOpen(open,animate=true) {
    const state = current
    if (!state) return
    state.open = open
    toggle.textContent = open ? "关窗" : "开窗"
    cancelAnimationFrame(state.frame)
    const start = state.position, at = performance.now()
    const length = animate && !matchMedia("(prefers-reduced-motion: reduce)").matches ? 540 : 0
    function move(now) {
      const t = length ? Math.min(1,Math.max(0,(now-at)/length)) : 1
      state.position = start + (Number(open)-start)*t*t*(3-2*t)
      for (const {node,x,travel} of state.groups) node.position.x = x+travel*state.position
      redraw(t===1)
      if (t<1) state.frame = requestAnimationFrame(move)
    }
    move(at)
  }
  toggle.onclick = ()=>setOpen(!current.open)
  return {
    show(state,visible,shot) {
      current = state
      box.hidden = !visible
      for (const b of shots.children) b.setAttribute("aria-pressed",b.dataset.shot===shot)
      toggle.hidden = !visible || shot!=="slider" || state.groups.length!==4
      toggle.textContent = state.open ? "关窗" : "开窗"
    },
    reset() { setOpen(false,false) }
  }
}
