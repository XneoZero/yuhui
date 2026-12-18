// 以可编辑的原始底图为蓝本。隔墙、楼梯和柱子的定位与 Blender 共用同一份数据。
const fs=require("node:fs"), path=require("node:path")
const {execFileSync}=require("node:child_process")
const dir=path.join(__dirname,"../../Preview/Xingjian")
const [walls,xposts,yposts,stairs,cx,cy,badX,badY,east,opening,turn,count]=JSON.parse(execFileSync("python",["-c",
  "import layout as l,json,court as c,stairs as s; print(json.dumps([[list(l.walls(i)) for i in range(2)],l.COLUMNS_X,l.COLUMNS_Y,l.TREAD_OPENINGS,c.CX,c.CY,c.BAD_X,c.BAD_Y,[l.east_rooms(i) for i in range(2)],s.EAST_OPENING,s.EAST_TURN,s.EAST_STEPS]))"],{cwd:__dirname}))
const X=x=>+(592+14.4*x).toFixed(2),Y=y=>+(520-14.4*y).toFixed(2)
const ink="#20333f",sub="#56717d",green="#007970",soft="#80a0a8"
for(const f of [0,1]) {
  const file=path.join(dir,(f+1)+"F")
  const data=[]
  function line(x1,y1,x2,y2,c=ink,w=1,dash="none") {
    data.push(`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" stroke-width="${w}" stroke-dasharray="${dash}"/>`)
  }
  function box(x,y,w,h,fill="none",stroke="none",width=1) {
    data.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" stroke="${stroke}" stroke-width="${width}"/>`)
  }
  function label(x,y,value,size=14,color=ink,weight=600) {
    data.push(`<text x="${x}" y="${y}" text-anchor="middle" dominant-baseline="central" font-weight="${weight}" font-size="${size}" fill="${color}" paint-order="stroke" stroke="white" stroke-width="3" stroke-linejoin="round">${value}</text>`)
  }
  function pathD(d,color=ink,w=1,dash="none"){
    data.push(`<path d="${d}" stroke="${color}" stroke-width="${w}" stroke-dasharray="${dash}" fill="none"/>`)
  }
  data.push('<g transform="scale(2.5)" id="interior">')
  const xc=X(cx),yc=Y(cy)
  // 球场线在二楼仅作浅色下层投影。
  data.push(`<g id="courts" opacity="${f?.36:1}">`)
  const cl="#6a8b96"
  box(xc-108,yc-201.6,216,403.2,"none",cl,1.6)
  line(xc-108,yc,xc+108,yc,cl)
  data.push(`<circle cx="${xc}" cy="${yc}" r="25.92" fill="none" stroke="${cl}" stroke-width="1.3"/>`)
  for(const t of [1,-1]){
    data.push(`<g transform="translate(${xc} ${yc-201.6*t}) scale(1 ${t})">`)
    box(-35.28,0,70.56,83.52,"none",cl)
    pathD("M-35.28 83.52H35.28 M-25.92 83.52a25.92 25.92 0 0 0 51.84 0",cl,1.2)
    pathD("M-25.92 83.52a25.92 25.92 0 0 1 51.84 0",cl,.9,"3 3")
    pathD("M-95.04 0V43.06A97.2 97.2 0 0 0 95.04 43.06V0",cl,1.3)
    pathD("M-18.36 22.68a18.36 18.36 0 0 0 36.72 0",cl)
    line(-13,17.4,13,17.4,sub,2)
    data.push(`<circle cx="0" cy="22.68" r="3.2" stroke="${sub}" stroke-width="1.4" fill="none"/></g>`)
  }
  for(const x of badX) for(const y of badY){
    const a=X(x),b=Y(y)
    box(a-41.04,b-96.48,82.08,192.96,"none",cl,1.3)
    for(const i of [-1,1]){
      line(a+i*35.1,b-96.48,a+i*35.1,b+96.48,cl,.85)
      for(const j of [28.5,85.5]) line(a-41,b+j*i,a+41,b+j*i,cl,.85)
      line(a,b+i*28.5,a,b+i*96.48,cl,.85)
    }
    line(a-42,b,a+42,b,sub,1.5)
    if(!f) label(a,b-14,"羽毛球场",13.5)
  }
  data.push('</g>')
  if(!f) label(xc,yc+55,"篮球场",22)
  else {
    label(602,457,"篮球场上空",21)
    label(602,483,"直通天花板",14,sub,500)
  }
  data.push('<g id="walls" stroke-linecap="square">')
  for(const [name,axis,u,l,h,gaps] of walls[f]){
    const hor=axis==="x"
    const seg=(a,b)=> hor?line(X(a),Y(u),X(b),Y(u),ink,3.35):line(X(u),Y(a),X(u),Y(b),ink,3.35)
    let last=l
    for(const [a,b] of gaps){
      seg(last,a)
      const d=(b-a)*14.4
      // 球场边为敞口，开门线只用于房间。
      if(name.endsWith('通道')){
        last=b
        continue
      }
      if(hor){
        const t=1
        line(X(a),Y(u),X(a),Y(u)+d*t,sub,1.15)
        pathD(`M${X(a)} ${Y(u)+d*t} A${d} ${d} 0 0 ${t>0?0:1} ${X(b)} ${Y(u)}`,soft,.88)
      }else{
        const t=u===19.25?-1:1
        line(X(u),Y(a),X(u)+t*d,Y(a),sub,1.15)
        pathD(`M${X(u)+t*d} ${Y(a)} A${d} ${d} 0 0 ${t>0?0:1} ${X(u)} ${Y(b)}`,soft,.88)
      }
      last=b
    }
    seg(last,h)
  }
  data.push('</g>')
  if(f){
    for(const d of [-.07,.07]){
      line(X(19.25+d),Y(-14.17),X(19.25+d),Y(26.92),sub,1.1)
      line(X(-17.44),Y(-14.17+d),X(19.25),Y(-14.17+d),sub,1.1)
    }
    for(const v of yposts) box(X(19.25)-5,Y(v)-5,10,10,ink)
    for(const u of xposts.slice(0,-1)) box(X(u)-5,Y(-14.17)-5,10,10,ink)
    line(869,210,880,210,green,1.5)
    ;[..."栏杆与方柱"].forEach((c,i)=>label(890,180+16*i,c,13,green))
    for(const [a,b] of [[-10.73,-1.33],[-.32,16.75]]){
      line(X(a),Y(-17.82),X(b),Y(-17.82),green,3)
      for(let u=a;u<b-.4;u+=1.45) line(X(u),Y(-17.82),X(u)+4,Y(-18.12),green,.82)
      label(X((a+b)/2),790,"北墙镜面",12,green,500)
    }
  }
  data.push('<g id="east-wing">')
  for(const [name,north,south] of east[f]){
    const y=Y((north+south)/2)
    if(name==="楼梯"){
      // 沿上行方向读图，北跑向东，南跑向西接回走廊。
      const [w,e,s,n]=opening, a=X(w), b=X(e), t=X(turn)
      const hi=Y(n),lo=Y(s),row1=(hi+y)/2,row2=(lo+y)/2,fold=(t+b)/2
      box(a,hi,b-a,lo-hi,"#fcfdfd",sub,.85)
      for(let i=1;i<=count;i++){
        const x=a+(t-a)*i/count
        line(x,hi,x,lo,i===count?ink:"#8299a2",i===count?1.1:.65)
      }
      line(a,y,t,y,ink,1.1)
      pathD(`M${a+3} ${row1}H${fold}V${row2}H${a+3}m6 -3.4 -6 3.4 6 3.4 M${t-16} ${row1-3.4}l6 3.4 -6 3.4`,green,1.65)
      line(a,hi,a,y, f?ink:soft, f?2:.8)
      label(898,y,name,13)
    }else if(name==="杂物间"){
      label(957,y,name,11.6)
    }else if(name==="厕所"){
      const x=X(26.7)
      box(X(23.5),Y(10.78),2.74*14.4,.59*14.4,"#f5f8fa",sub,.7)
      for(const u of [24.27,25.47])
        data.push(`<circle cx="${X(u)}" cy="${Y(10.45)}" r="2.65" fill="white" stroke="${sub}" stroke-width=".7"/>`)
      for(let j=0;j<3;j++){
        const low=south+.12+1.85*j, mid=Y(low+.925)
        if(j) line(x,Y(low),X(28.6),Y(low),sub,1.2)
        line(x,Y(low),x,mid+5.8,sub,1.2)
        line(x,mid-5.8,x,Y(low+1.85),sub,1.2)
        line(x,mid-5.8,x,mid+5.8,soft,.7)
        box(X(28.27),mid-3.5,3.5,7,"white",sub,.75)
        data.push(`<ellipse cx="${X(28.08)}" cy="${mid}" rx="3.8" ry="3.05" fill="white" stroke="${sub}" stroke-width=".75"/>`)
      }
      label(951,y+7,name,13.7)
    }else label(964,y,name,14.3)
  }
  data.push('</g>')
  label(f?490:518,853,f?"小舞蹈教室":"会议室",17)
  label(f?725:741,850,f?"大舞蹈教室":"会议室",17)
  if(!f){
    const [, ,eastX,,,gaps]=walls[0].find(w=>w[0]==="东侧通道")
    const southY=walls[0].find(w=>w[0]==="南侧通道")[2]
    const roomsY=walls[0].find(w=>w[0]==="东会议室")[2]
    label(746,Y((southY+roomsY)/2),"通道",14,sub)
    const entryY=Y((gaps[0][0]+gaps[0][1])/2)
    const edge=X(eastX)
    pathD(`M${edge+35} ${entryY}H${edge-5}m8 -4 -8 4 8 4`,green,2.1)
    label(edge+69,entryY,"进球场",13,green)
  }
  for(const [l,r] of stairs){
    const a=X(l),b=X(r),mid=(a+b)/2,top=Y(-19.96),rest=Y(-24.61),end=Y(-26.78)
    label(mid,f?790:794,"楼梯",13)
    box(a,top,b-a,end-top,"#fcfdfd",ink,1.45)
    for(let i=1;i<=15;i++)line(a,top+i*(rest-top)/15,b,top+i*(rest-top)/15,i===15?ink:"#8299a2",i===15?1.26:.7)
    line(mid,top,mid,rest,ink,1.4)
    const l1=(a+mid)/2,r1=(b+mid)/2
    pathD(`M${l1} ${top+5}V${rest+7}H${r1}V${top+5} m-4 7 4 -7 4 7 M${l1-4} ${rest-18}l4 7 4 -7`,green,1.85)
    label(mid,end-11,"先南后北",11.6,green)
  }
  data.push('</g>')
  fs.writeFileSync(file+"-layout.svg",fs.readFileSync(file+".svg","utf8").replace("</g></svg>",data.join("\n")+"</g></svg>"))
}
