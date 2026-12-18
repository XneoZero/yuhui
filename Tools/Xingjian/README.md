# 行健体艺馆单体

[西侧上下层对齐](../../Preview/Xingjian/westDoors.jpg)　·　[一层台下门](../../Preview/Xingjian/passage.jpg)　·　[二层看台门](../../Preview/Xingjian/standDoor.jpg)　·　[首层北门](../../Preview/Xingjian/northDoor.jpg)

[东南入口](../../Preview/Xingjian/entrySE.jpg)　·　[入口顶棚和南北盖廊](../../Preview/Xingjian/portico.jpg)　·　[连廊鸟瞰](../../Preview/Xingjian/links.jpg)　·　[东北梯桥](../../Preview/Xingjian/bridge.jpg)　·　[与弘毅楼试拼](../../Preview/Xingjian/fit.jpg)

[一层去顶鸟瞰](../../Preview/Xingjian/ground.jpg)　·　[球场东墙北端入口](../../Preview/Xingjian/courtNE.jpg)　·　[东南角实墙](../../Preview/Xingjian/courtSE.jpg)　·　[二层美术教室和音乐教室](../../Preview/Xingjian/classrooms.jpg)

[室内外三维查看](../../Preview/Xingjian/内部结构.html)　·　[外形查看](../../Preview/Xingjian/行健体艺馆.html)　·　[分层校对与画图](../../Preview/Xingjian/分层校对.html)　·　[空白底图标注](../../Preview/Xingjian/内部标注.html)

| 内容 | 可编辑源文件 | 交换文件 |
| --- | --- | --- |
| 单独外形，含附楼、钟楼和高看台 | [Blender](../../SourceArt/Xingjian/Xingjian.blend) | [GLB](../../SourceArt/Xingjian/Xingjian.glb) |
| 含两层室内结构 | [Blender](../../SourceArt/Xingjian/Xingjian-Interior.blend) | [GLB](../../SourceArt/Xingjian/Xingjian-Interior.glb) |
| 仅连廊，保留主馆原点 | [对接坐标](../../SourceArt/Xingjian/Xingjian-Links.json) | [GLB](../../SourceArt/Xingjian/Xingjian-Links.glb) |
| 一层水平剖面 | [矢量图](../../Preview/Xingjian/1F-layout.svg) | [标注图](../../Preview/Xingjian/1F-layout.png) · [俯视渲染](../../Preview/Xingjian/level1.jpg) |
| 二层水平剖面 | [矢量图](../../Preview/Xingjian/2F-layout.svg) | [标注图](../../Preview/Xingjian/2F-layout.png) · [俯视渲染](../../Preview/Xingjian/level2.jpg) |

室内查看页默认显示一层剖面，左键旋转、滚轮缩放、右键平移，点击部件显示名称。二层图能看到一层挑空区的球场。水平剖切标高为 1.35 米和 6 米。一层去顶鸟瞰在 4.16 米处切开，隐藏西侧室外看台，以便看清门楣和篮板。画图页按层暂存笔迹，标完后分别导出 PNG 保存。

## 看台侧门和北门

一层台下门与二层看台门均在西立面，门洞中心北向坐标为 −15.65 米，洞宽沿用二层的 2.80 米。一层直通南廊，二层接看台平台。北门仍在西北侧，总宽 7.20 米，保留两组双扇门之间的门柱。两层西门和北门均按平面图向外开启 90°。单体模型展示开启状态，Unity 校园场景使用交互门。

查看页底部可直接选择“台下门”“看台门”或“北门”。上下层对齐图暂时隐藏了挡在前面的看台阶梯和栏杆，保留两层之间的平台。三维模型保留完整看台。

## 东南门廊和楼间对接

在查看页选“东南入口”可看门和顶棚。两个入口特写会临时隐藏前景连廊，顶部“连廊”按钮可以恢复显示。选“连廊鸟瞰”可看全部支路。静态剖面图只画馆和门廊附近的范围。首层水平剖切低于顶棚，图中用虚线标出顶棚投影。

按南门航拍、视频约 1.8 至 5.5 秒和校园总图建模。顶棚南缘对齐附楼石墙与幕墙交界，南北约 14 米，从外墙基准面向东挑出约 10.5 米。深灰横缝包边、浅色方柱和两侧低廊参照航拍。门扇、门洞尺寸、柱距、台阶和檐高为估算，门后接一层南通道。球场内部东南角仍为实墙。

两份楼栋模型都含完整连廊。单独的连廊文件用于替换八个“连廊”构件，门前平台、顶棚和门洞留在馆上。校门和弘毅楼只作对接目标。试拼图读取两个单体的 GLB，未写回校园场景。Blender 的“对接点 · 米”集合和 JSON 均取各端完成面中心，宽 3.6 米，开口朝东。下表按东、北、上排列，单位米。

| 位置 | 体艺馆局部坐标 | 校园坐标 |
| --- | --- | --- |
| 弘毅楼西侧二层桥头 | 43.40, 17, 7.50 | −41.35, 64, 7.50 |
| 弘毅楼西侧架空层 | 48.60, 17, 0.026 | −36.15, 64, 0.026 |
| 弘毅楼南门厅平台 | 65.89, 0.55, 0.78 | −18.86, 47.55, 0.78 |
| 校门方向预留 | 57.25, −30.50, 0.026 | −27.50, 16.50, 0.026 |

Blender 中将体艺馆整体平移 (−84.75, 47, 0) 即进入校园坐标。已按弘毅楼单体西桥头的 5.2 米伸出长度收口，二层从 4.65 米经 18 级升至 7.50 米。旧校园 Walkways 仍包含旧桥，合并时应避免重复。南折段按总图预留，现有校园西门房中心北向坐标为 2 米，与图示廊轴约相差 14.5 米，未强行接入。

## 建模依据

- 参考校园平面图、卫星图、南面航拍、操场 DSC_0007、_MG_0003 和钟楼短片确定外轮廓、开窗、馆名、看台和屋面。东侧平顶附楼为两层。主馆屋面投影约 38.5 × 57 米，外墙、窗格、设备、踏步和楼层标高均有估算。独立模型以主馆地面中心为原点，Blender 的 X、Y、Z 分别向东、北、上。1 单位为 1 米。
- C7 标注对应东侧一层入口。北门在西北侧。南侧原有两座折返楼梯上行先南后北，南侧一层为会议室，二层为两间北墙设镜的舞蹈室。
- 一层南通道以二层为准。球场南墙对齐二层板边和栏杆，会议室北墙对齐舞蹈教室北墙。球场东墙的门移至最北一跨，门框净宽约 2.08 米、高约 2.95 米，按标注估算。东南角两面连续封墙，保留南墙西端原门。室外从东入口进入后，向北沿走廊可进球场。
- 两层东翼北段从北往南均为杂物间、楼梯、厕所。厕所往南，一层依次是休息室 1、休息室 2，二层依次是美术教室、音乐教室。东翼楼梯从一层走廊向东上行，在靠外墙的平台折返向西接二层走廊。一层休息室 2 和二层音乐教室的南墙与各自楼层横通道的北边对齐，通道延伸至东侧外墙。隔墙位置按手绘红线估算，东梯暂按两跑各 14 级，厕所暂放三个隔间和两个洗手盆，洁具可在独立组内调整。
- 按 DSC_4579、_MG_4886、_MG_4887 和两张分层手绘图布置方柱、栏杆及各球场。馆内保持通高，二层南、东两段走廊相通。篮球场和四片羽毛球场的标线尺寸沿用示意模型，分别为 15 × 28 米、5.70 × 13.40 米。篮球中线北向坐标为 6.40 米，两侧相邻羽毛球端线分别在 8.65 米和 4.15 米。左右羽毛球网中心距篮球场纵轴均为 12.90 米。
- [仅调整球场的对照图](../../Preview/Xingjian/court-aligned.png) 保留球场移位时的旧隔墙，方便核对移位。最新两层的通道请看上表中的正式图。[Unity 0.2.0](../../Assets/Campus/Districts/行健体艺馆.prefab) 使用完整室内版，校园连廊补齐至弘毅楼西侧的 5.2 米桥头。

## 从根目录重建

先另存手改过的单体。以下操作覆盖本目录对应的生成文件。需要 Blender 5.3、Python、Node.js、Edge 和三个 Node 包。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/render.py -- --render
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/render.py -- --inside --render entrySE portico bridge links westDoors passage standDoor northDoor
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/fit.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/render.py -- --slice 1
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/render.py -- --slice 2
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/render.py -- --corners
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/showcase.py -- --first
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/showcase.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Xingjian/render.py -- --court-only
python Tools/Xingjian/check.py
$deps = Join-Path $env:TEMP 'yuhui-hongyi-review'
npm install --prefix $deps three@0.185.1 esbuild@0.25.12 playwright@1.60.0 --no-fund --no-audit
$env:NODE_PATH = Join-Path $deps 'node_modules'
python Tools/Xingjian/sections.py
node Tools/Xingjian/plans.cjs
node Tools/Xingjian/sections.cjs
node Tools/Xingjian/annotate.cjs
node Tools/Xingjian/annotate.cjs --layout
node Tools/Xingjian/pack.cjs
node Tools/Xingjian/pack.cjs --inside
```
