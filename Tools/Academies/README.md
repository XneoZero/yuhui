# 博雅书院与诚意书院

[离线三维查看](../../Preview/Academies/双书院.html)　·　[教学区合景](../../SourceArt/Academies/Link.blend)　·　[Unity 校园](../../Assets/Scenes/Yuhui.unity)

| 书院 | 独立文件 | 预制体 | 视图 |
| --- | --- | --- | --- |
| 博雅 | [Blender](../../SourceArt/Academies/Boya.blend) · [GLB](../../SourceArt/Academies/Boya.glb) | [博雅书院](../../Assets/Campus/Academies/博雅书院.prefab) | [鸟瞰](../../Preview/Academies/Boya_Overview.jpg) · [北立面](../../Preview/Academies/Boya_North.jpg) · [二层](../../Preview/Academies/Boya_Plan.jpg) · [中庭](../../Preview/Unity/BoyaCourt.jpg) |
| 诚意 | [Blender](../../SourceArt/Academies/Chengyi.blend) · [GLB](../../SourceArt/Academies/Chengyi.glb) | [诚意书院](../../Assets/Campus/Academies/诚意书院.prefab) | [鸟瞰](../../Preview/Academies/Chengyi_Overview.jpg) · [看台](../../Preview/Unity/ChengyiWest.jpg) · [二层](../../Preview/Academies/Chengyi_Plan.jpg) · [竖匾](../../Preview/Academies/Chengyi_Sign.jpg) |

双击查看页，用「俯视」配合侧边的楼层按钮逐层查看，点「全楼」恢复屋顶。博雅的「连廊」「台阶」有标注开关，蓝框为入口，红色为大台阶，黄色为通道。浏览器使用 WebGL 2。查看页内含两栋模型及对景，不需要网络。

## 首层修订

[首层三维模型](../../Preview/Academies/FirstFloor/首层模型.html)　·　[平面图批注](../../Preview/Academies/FirstFloor/首层改图.html)　·　[首层 Blender 和 GLB 文件](../../SourceArt/Academies/FirstFloor/)

两栋首层的南北正中各有一间教室。外侧是窗下墙与固定窗，已撤掉原来的室外台阶。两扇门均通往内廊，黑板装在西墙。每间暂排 40 套桌椅，窗台高度和座位数均按模型估算。整栋查看页选「首层教室」可以切换南北翼。

[首层窗户近景](../../Preview/Academies/双书院.html#Boya/north/louver)打开时显示博雅北翼。原「双书院·首层窗户版.html」会跳转到同目录的「双书院.html」，离线使用时请将两者放在一起。首层南北两翼共 20 樘内廊窗，每樘中间两扇分别向左右推开 0.90 米。选择「推拉窗」后点「开窗」或「关窗」可同步查看当前书院的两翼。外侧沿用二层南 13 格、北 16 格的分格，窗下部设八片向外倾斜的固定百叶，后侧保留玻璃。Unity 预制件按翼和左右扇独立分组，移动窗扇时碰撞体随动。

| 书院 | 外墙和门窗 | 横向折返梯 | 切面 |
| --- | --- | --- | --- |
| 诚意 | [南](../../Preview/Academies/FirstFloor/Chengyi_SouthRoom.jpg) · [北](../../Preview/Academies/FirstFloor/Chengyi_NorthRoom.jpg) | [东侧先向东、再向西](../../Preview/Academies/FirstFloor/Chengyi_Entrance.jpg) | [首层](../../Preview/Academies/FirstFloor/Chengyi_Cut.jpg) |
| 博雅 | [南](../../Preview/Academies/FirstFloor/Boya_SouthRoom.jpg) · [北](../../Preview/Academies/FirstFloor/Boya_NorthRoom.jpg) | [西侧先向西、再向东](../../Preview/Academies/FirstFloor/Boya_Entrance.jpg) | [首层](../../Preview/Academies/FirstFloor/Boya_Cut.jpg) |

两侧梯厅各撤除两间房，保留玻璃门和东西向架空通道。原角梯在二层以上保留。二层接梯处调整了靠北房间的端墙与梯洞，诚意去北桥从梯洞北侧绕行。独立首层文件的时间轴第 1 至 3 帧是梯厅、楼梯和全层，第 4 至 8 帧有顶板，第 9、10 帧查看北、南教室。

## 按标注核对博雅西侧

[朝南看博雅和弘毅](../../Preview/Academies/D16Guide.jpg)　·　[玻璃门、宽阶和折道](../../Preview/Academies/StepsGuide.jpg)　·　[Unity 入口近景](../../Preview/Unity/BoyaSteps.jpg)

- D16 拍摄方向朝南。左侧是博雅西翼，右前是弘毅东北角。首层有标注图中分开的玻璃门、柱间通道和平台。朝西下宽阶到低处庭院，南边另一路可沿桥下折道进弘毅楼梯厅。靠弘毅楼柱旁取校园 Z 约 114.4 米通过。
- 二层横桥轴线在校园 Z = 109 米，博雅端 5.05 米，弘毅端 7.50 米。保留校园已有的高差，设置在跨中。右边另一座从弘毅北墙去图书馆平台。博雅另有一座二层桥接行知书院。
- 入口高差未实测。暂将博雅首层和内院取为 1.20 米，西侧宽阶 8 级，每级升 0.15 米。诚意首层 0.24 米。其余楼面均取 5.05、9.15、13.25 米，檐下 17.80 米。所有尺寸均为模型估值。
- Unity 菜单「育辉校园 → 书院视角」提供两处定位。两栋的父对象都在「02 教学区」。单体文件含桥段，独立查看时另一端悬空。在校园内，四座桥接回已有建筑，诚意西侧使用原有低看台。单体里的低看台随诚意展示，导入校园时已排除。

## 依据与推定

总图与航拍确定相对位置及四翼天井。博雅西侧按 D16 和补充标注，北立面参考 IMG_0026 至 0029。诚意靠操场一面按 DCS_4582、跑道照片与竖匾字样处理。B5、B7、DSC_0074 及 _MG_0005 用于临院廊柱、黄色饰板、门窗、栏杆和桥头。南面约 13 格、北面约 16 格。博雅东侧竖匾及未拍全的外墙借鉴对侧书院，开间、梯井、室内隔墙、树位和教室分配为推定。两栋二层南翼各做一间 [48 座样间](../../Preview/Unity/BoyaClass.jpg)，参考 D23 和教室照片。其他房间保留分间、门窗及基本灯位。

单体 Blender 文件以集合区分场地、楼层和屋顶。时间轴第 1 至 9 帧依次为鸟瞰、北面、西面、中庭、南翼走廊、教室、二层俯视、竖匾及南面。第 10、11 帧对照南北立面首层与二层的百叶。整栋的第 12、13 帧及独立首层的第 11、12 帧分别为关窗和开窗。合景的第 1 至 5 帧为南望、台阶、俯视、折道和总览。米制，Blender 的 X、Y、Z 分别为东、北、高，Unity 为东、高、北，GLB 为东、高、南。

## 复现与更新

以下命令在工程根目录执行。生成会覆盖同名文件，手工修改前先另存。单体几何来源为 [academies.py](academies.py)。两种导出均读取这里的参数，手改 Blender 网格不会自动传回 Unity。

```powershell
python Tools/Academies/check.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --background --factory-startup --python-exit-code 1 --python Tools/Academies/render.py -- --views
python Tools/Academies/unity_export.py
```

首层模型由同一套参数单独导出。平面图需要 Python 的 Shapely 2，PNG 输出需要 Playwright 和 Edge。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender --background --factory-startup --python-exit-code 1 --python Tools/Academies/study_render.py -- --views
& $blender --background --factory-startup --python-exit-code 1 --python Tools/Academies/cutview.py
python Tools/Academies/firstfloor.py
node Tools/Academies/raster.cjs Chengyi Boya Chengyi_Section Boya_Section
python Tools/Academies/markplan.py
node Tools/Academies/study.cjs
```

渲染合景会读取已有的弘毅楼单体。重打包查看页时，在含 three 0.185.1 与 esbuild 0.25.12 的 Node 环境下执行 `node Tools/Academies/pack.cjs`。

Unity 导出写到 `Library/AcademiesImport`，再选「育辉校园 → 更新博雅和诚意书院」，只替换两座书院。全校连廊与庭院绿化使用 [Districts 预制体](../../Assets/Campus/Districts)。如需更新，先运行 `python Tools/Campus/district_support.py`，再选「育辉校园 → 更新行健体艺馆、双苑与育心湖」。室内折返梯与二层桥的碰撞采用连续斜面。

首层修订后，单体验证了 1,301 段几何的净空与踏面。Unity 6000.7.0f1 校园副本中，原角色控制器走查 47 条路线，双向 94 次全部通过。另对四间新增教室逐间做了内外墙阻挡和窗墙射线检查。主工程已同步两栋预制件与网格，沿用原场景。校园 0.2.0 试玩包已包含这两栋书院，早期全校 Blender 底稿仍保留。
