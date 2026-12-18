# 蕙兰雅苑、劲松雅苑与育心湖

[离线三维查看](../../Preview/Lakeside/双苑与育心湖.html) · [首层分流图](../../Preview/Lakeside/entry-plan.png) · [鸟瞰](../../Preview/Lakeside/hero.jpg) · [总平面](../../Preview/Lakeside/aerial.jpg)

从育心湖南岸过[白石拱桥](../../Preview/Lakeside/bridge.jpg)，登上北岸台阶，从[中间的玻璃厅](../../Preview/Lakeside/entrance.jpg)进门。[厅内左转去西侧蕙兰，右转去东侧劲松](../../Preview/Lakeside/foyer.jpg)，两条穿堂分别通到各自的内院。两栋楼的临湖外墙均无单独的入楼门。

双击查看页，在「首层分流」里点击任一苑名可跟随路线进院。右上角的「单独查看」可切换四个部件。查看页内嵌完整模型，可离线使用。建议用支持 WebGL 2 的 Edge 或 Chrome。

![从育心湖西南侧望向两栋宿舍和共用玻璃厅](../../Preview/Lakeside/lakeside.jpg)

## 模型文件

| 内容 | 文件 |
| --- | --- |
| 可编辑的四组网格、展示灯光和十个相机 | [Lakeside.blend](../../SourceArt/Lakeside/Lakeside.blend) |
| 组合模型 | [GLB](../../SourceArt/Lakeside/Lakeside.glb) · [Unity 用 FBX](../../SourceArt/Lakeside/Lakeside.fbx) |
| 西侧六层宿舍与内院 | [蕙兰雅苑](../../SourceArt/Lakeside/Huilan.glb) |
| 东侧六层宿舍与内院 | [劲松雅苑](../../SourceArt/Lakeside/Jinsong.glb) |
| 玻璃门、高窗、挑檐和厅内导向 | [共用玻璃厅](../../SourceArt/Lakeside/Entrance.glb) |
| 水面、拱桥、叠石、绿化、台阶和环湖回廊 | [育心湖](../../SourceArt/Lakeside/YuxinLake.glb) |

各单体保留同一坐标原点，合并时都放在原点即可。原点是玻璃厅南向门口地面中心，单位为米。Blender 坐标为 X 东、Y 北、Z 上，时间轴第 1 至 10 帧对应不同视角。FBX 已按本项目 Unity 默认导入方向校正为 X 东、Z 北、Y 上。GLB 与 FBX 保留基础材质，细水纹、石材凹凸和展示灯光保留在 Blender 中。

## 依据与估算

- `information/photos/蕙兰or劲松` 中的短片约 00:04–00:08 和 00:14–00:18 可见楼名、橙色竖带、深色外檐、晾衣阳台、门厅前的高窗与湖岸。IMG_0031 至 IMG_0033 用于[内院](../../Preview/Lakeside/court.jpg)和[回廊](../../Preview/Lakeside/gallery.jpg)的黄板、黑栏、木色门与吊架。照片未注明具体楼栋，两楼共用这套内院细节。
- 校园平面图、航拍和卫星图用于校对东西方位和回字轮廓。另参考 `References/工程与实景/108e9f57.mp4` 约 01:59–02:05 的拱洞、石栏与台阶，以及 `information/photos/连廊/IMG_8449.jpg` 的砖地和柱梁。
- 两楼外墙各按约 76 × 70 米、内院约 46 × 40 米估放。首层层高 4.20 米，其余每层 3.65 米。桥位按校园中轴定位。玻璃厅内分流按用户描述建模，厅进深、开口、折叠门、导向牌、穿堂转折、背立面和绿化按比例推估。宿舍房间保留外部体块、门窗和阳台，未展开寝室内部和楼梯。
- [Unity 0.2.0](../../Assets/Campus/Districts/双苑与育心湖.prefab) 使用组合 GLB，主门口位于 (0, 3.60, 241)。场景中两侧楼梯上端留有进出回廊的开口。FBX 在临时 Unity 6000.7.0f1 项目里以网格碰撞体检测，半径 0.32 米、高 1.8 米的胶囊从南岸经桥、台阶和门厅分别到两院，共 1,570 段通过。试验碰撞体与角色控制器不包含在模型文件中。

## 从项目根目录重建

下列命令会更新本组生成文件，手工编辑后请先另存。使用 Blender 5.3、Python 3、Shapely、Node.js 和 Edge，默认读取 Windows 微软雅黑粗体。可将环境变量 `LAKESIDE_FONT` 设置为其他中文字体文件路径。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Lakeside/render.py -- --render
$deps = Join-Path $env:TEMP 'yuhui-lakeside-review'
npm install --prefix $deps three@0.185.1 esbuild@0.25.12 playwright@1.60.0 --no-fund --no-audit
$env:NODE_PATH = Join-Path $deps 'node_modules'
python Tools/Lakeside/plan.py
node Tools/Lakeside/pack.cjs
```

只出单张预览时，在 Blender 命令最后用 `--preview-only --render foyer` 替代 `--render`。相机列表在 [render.py](render.py) 中。修改入口时同步核对 [入口几何](entrance.py)、[宿舍穿堂](residences.py)、[平面图](plan.py)和[漫游路径](viewer.js)。
