# yuhui · 玉林市育辉高级中学校园漫游

[下载 Windows 和 macOS 版](https://github.com/XneoZero/yuhui/releases/latest)　·　[校园导览与预览图](Preview/校园导览.html)　·　[Unity 主场景](Assets/Scenes/Yuhui.unity)

用第一人称视角在校园里行走，从南门穿过弘毅楼，沿二层连廊前往体艺馆，或到育心湖边看白石桥。建筑位置和尺寸依据参考资料估算。

## 下载与启动

登录有权访问本仓库的 GitHub 账号，在 [Releases](https://github.com/XneoZero/yuhui/releases) 选择对应系统的 ZIP。运行时无需安装 Unity。

| 系统 | 启动方式 | 退出 |
| --- | --- | --- |
| Windows x64 | 完整解压，进入 `yuhui` 文件夹，双击 `yuhui.exe`。请保留同目录下的所有文件。 | Alt + F4 |
| macOS 12 及以上（Apple Silicon 和 Intel） | 在访达中双击 ZIP 解压，将 `yuhui.app` 拖入「应用程序」后打开。此版本未经 Apple 公证，系统可能提示无法验证开发者。 | ⌘ + Q |

进入后单击窗口，按 **WASD** 移动，用鼠标转向，按 **Shift** 跑步。按 **Tab** 查看全校，按 **R** 回到南门。按 **Esc** 释放鼠标。

仓库中的 HTML 导览页请下载到本地后用浏览器打开。

![Unity 校园 0.2.0](Preview/Unity/Campus020.jpg)

## 校园漫游 0.3.1

**走近门口，用视野中心对准门扇或门洞，按 E 或单击鼠标左键。** 第一次点击窗口会锁定鼠标。交互距离为 3.4 米，可从两面操作，开关途中再次操作可反向。若门扇暂停，请后退让出空间。Tab 俯视和 Esc 释放鼠标时不触发开关。

从南门试用[伸缩栅门](Preview/Unity/Doors/GateClosed.jpg)，按 K 可到行知书院样间，转向南侧试用木门。按 F6 到[玻璃厅](Preview/Unity/Doors/GlassClosed.jpg)，转身面向白石桥可操作推拉门。两侧分别通往蕙兰和劲松雅苑。行健体艺馆西侧一层通往看台下方，二层通往看台上层平台。

| 门型 | 数量 | 开关方式 |
| --- | ---: | --- |
| 单扇门 | 1,138 | 以左侧或右侧铰链为轴 |
| 双扇门 | 42 | 两扇联动 |
| 推拉门 | 583 | 双侧平移 |
| 校门栅栏 | 3 | 多段错轨收拢 |

共 1,766 组。323 组初始开启，1,443 组初始关闭。门的状态在本次漫游中保留，重新载入场景后复位。原先只有门板的实心房间增加了浅进深，门后空间用于进出和观察。双苑高层和外阳台的门也绑定了开关，原模型未建通往这些楼层的室内梯。无门的架空通道和楼间连廊保持开放。

[行健体艺馆、钟楼与高看台](Preview/Unity/GymAerial.jpg) · [双苑与育心湖](Preview/Unity/LakeAerial.jpg) · [白石拱桥](Preview/Unity/LakeApproach.jpg) · [门厅分流](Preview/Unity/LakeHall.jpg)

本版同时包含弘毅楼、博雅和诚意书院、完整行健体艺馆、蕙兰雅苑、劲松雅苑、共用玻璃厅及育心湖。双苑可从首层穿堂进院，寝室内部和楼内楼梯尚未建模。原两侧接桥改从室外台阶上到馨桂和食堂。南门方向的盖廊在西门房北侧结束。

**[博雅和诚意书院](Tools/Academies/README.md)已接入 Unity。** 打开[双书院三维查看页](Preview/Academies/双书院.html)可以分层查看。在「连廊」或「台阶」中点「标注」，能核对[入口、台阶与通道](Preview/Academies/StepsGuide.jpg)。Unity 的「育辉校园 → 书院视角」可定位到两座书院。

**新版弘毅楼已接入 Unity 主场景。** 在「育辉校园 → 定位到弘毅楼」可聚焦[五层预制体](Assets/Campus/Hongyi/弘毅楼.prefab)。点击 Play 和 Game 窗口后，按 G 到一楼中厅，按 F2 到校徽墙后，按 F3、F4、F5 到对应楼层的南翼回廊。

[Unity 南立面](Preview/Unity/HongyiSouth.jpg) · [中庭](Preview/Unity/HongyiCourt.jpg) · [三楼走廊](Preview/Unity/HongyiGallery.jpg) · [楼梯间](Preview/Unity/HongyiStair.jpg) · [北侧接桥](Preview/Unity/HongyiBridges.jpg) · [模型更新说明](Tools/Hongyi/README.md)

若要在编辑器里继续制作，用 Unity Hub 打开此目录，选择 Unity 6000.7.0f1（URP），双击 [Yuhui.unity](Assets/Scenes/Yuhui.unity)，按 Play 后点击 Game 窗口。退出 Play 后再编辑和保存。

**按 Y 从弘毅楼沿[二楼连廊](Preview/Unity/XingjianLink.jpg)向西下到体艺馆。** 进馆后往南走，从东翼折返梯下楼。回到一层东廊，往北走到尽头再左转进入[球场](Preview/Unity/XingjianCourt.jpg)。也可按 T 从东南入口进馆，按 6 直达篮球场。

**按 N 到[育心湖一楼回廊](Preview/Unity/LakeAerial.jpg)。** 回廊绕湖一周，廊顶只遮雨，不能从二层走上去。按 3 向北走过白石桥，进入[共用门厅](Preview/Unity/LakeHall.jpg)，左转通蕙兰雅苑，右转通劲松雅苑。东侧折廊可经台阶走到食堂。

**按 V 对照视频 03:57 的后山。** 西侧白墙沿坡抬高，山脊往贤竹雅苑前方降低。按 L 到湖边，按 3 从南岸沿拱桥前往宿舍。按 J 可以从奔月广场面朝西看校训石。

**按 G 看弘毅楼中厅。** 校徽墙位于入口正对的两根柱子之间，从左右都可以进中庭。向左转看西侧黄墙上的电子屏，或按 H 直接来到屏幕前。面对屏幕，右边的开口通往乒乓球区。

**按 5 看二层连廊。** 从图书馆屋顶面朝北，沿正前方的短桥下几级台阶，到行知书院二层。回到平台，从东西两端的桥向南进入弘毅楼二层。弘毅楼两翼的连廊分别接博雅书院和诚意书院，两座书院另有露天连廊接行知书院。弘毅楼内四角的折返楼梯可从一层走到五层。

**看食堂西侧楼梯可按 0。** 面朝南上到二楼平台，向右移到旁边的梯段，转身向北继续上三楼。二楼外廊向西下台阶可到劲松雅苑东侧。

| 按键 | 位置或操作 | 按键 | 位置或操作 |
| --- | --- | --- | --- |
| WASD、鼠标 | 移动、转动视角 | Shift | 按住跑步 |
| Tab | 全校俯视，再按返回 | Esc | 释放鼠标，单击恢复 |
| 1 或 R | [南门](Preview/South.jpg) | 2 | [操场看钟楼](Preview/Field.jpg) |
| 3 | [育心湖](Preview/Unity/LakeAerial.jpg) | 4 | [弘毅楼前广场](Preview/Main.jpg) |
| 5 | [图书馆屋顶平台](Preview/Deck.jpg) | 6 | [体艺馆篮球场](Preview/Unity/XingjianCourt.jpg) |
| 7 | [明德演艺厅](Preview/Theatre.jpg) | 8 | [诚意书院北面的红柱亭](Preview/Red.jpg) |
| 9 | [贤竹雅苑西边的灰白亭](Preview/Grey.jpg) | 0 | [思源食堂西侧](Preview/Dining.jpg) |
| Y | [体艺馆露天连廊](Preview/Unity/XingjianLink.jpg) | N | [湖畔一楼回廊](Preview/Unity/LakeAerial.jpg) |
| V | [操场看后山](Preview/BackHill.jpg) | L | [白石拱桥](Preview/Unity/LakeApproach.jpg) |
| J | [奔月广场景石](Preview/Motto.jpg) | F | [思源食堂用餐区](Preview/Canteen.jpg) |
| K | [普通教室样间](Preview/Classroom.jpg) | U | [高三宿舍样间](Preview/Dorm.jpg) |
| I | 二楼大舞蹈室 | O | 二楼音乐教室 |
| T | [体艺馆东南入口](Preview/Unity/XingjianEntry.jpg) | 鼠标左键 | 进入漫游 |
| G | [弘毅楼校徽大堂](Preview/Lobby.jpg) | H | [中厅西侧电子屏](Preview/Display.jpg) |
| P | [弘毅楼三楼心理教室](Preview/Psychology.jpg) | Alt + F4 | 退出 Windows 试玩版 |
| M | [图书馆东侧小报告厅](Preview/Meeting.jpg) | B | [体艺馆二楼美术教室](Preview/Unity/GymArts.jpg) |

F6 到共用玻璃厅，F7 到[蕙兰内院](Preview/Unity/LakeCourt.jpg)，F8 到劲松内院。旧版导览及全校 Blender 底稿保留早期设计，当前布局以 Unity 主场景为准。

## 楼层和地势

楼层和地势高低关系按校友描述修订。**表中所有米数均为模型估值**，以跑道为零标高。地坪栏是各楼室外地面高度，连廊栏是各楼二层通行面的绝对标高。屋顶、屋脊和护栏不另计楼层。

| 建筑 | 层数或空间 | 地坪（米） | 连廊（米） |
| --- | --- | ---: | ---: |
| 弘毅楼 | **5 层**，首层挑高大厅，东西两侧架空 | 0 | 7.50 |
| 图书馆 | 1 层，天花板与弘毅楼首层齐平，上方平台可通行 | 0 | 7.50 |
| 行知书院 | **5 层** | 1.80 | 6.85 |
| 诚意书院、博雅书院 | **各 4 层** | 0 | 5.05 |
| 蕙兰雅苑、劲松雅苑 | 各 6 层 | 3.60 | 7.80 |
| 馨桂雅苑 | 6 层 | 5.10 | 9.30 |
| 贤竹雅苑 | 6 层 | 6.60 | 10.80 |
| 思源食堂 | 3 层，西梯到二、三楼，地坪暂取劲松雅苑标高 | 3.60 | 8.60 |
| 行健体艺馆 | 主馆通高，附楼两层，二楼设美术、音乐和两间舞蹈教室 | 0 | 4.65 |
| 明德演艺厅 | 3 层，前厅、观众席、挑台和舞台 | 0 | 4.65 |

- [弘毅楼](Preview/Courtyard.jpg)首层净高暂取 7.20 米，楼板厚 0.30 米。行知书院地坪更高，但首层层高较小，因此从图书馆平台向北暂设 0.65 米下行台阶。通向两侧书院的连廊也有高差。
- [同德园和后山](Preview/Terraces.jpg)沿宿舍地坪逐级升高。操场东边的低看台平台约高 2.10 米，高看台平台约高 4.65 米，钟心约高 22.60 米，塔尖约高 30.40 米。
- 博雅书院和诚意书院的[独立预制体](Assets/Campus/Academies)各有四层环廊、转角折返梯和一间二楼南翼教室样间。博雅首层比室外地面暂高 1.20 米，诚意暂高 0.24 米。行知书院和贤竹雅苑二楼南翼分别保留教室和宿舍样间。室内布置、门洞宽度及楼梯位置仍属估放。
- [诚意书院西侧](Preview/Chengyi.jpg)的入口在低看台北面。竖匾与办公室之间的二至四层设退进廊。宿舍门厅内的分流走廊、室内梯位置、连廊细部和庭院植栽按画面估放。
- 在 Unity 6000.7.0f1 运行模式下用角色控制器走查 74 条路线，正反向共 148 次通过。包括新馆的三座折返梯及教室、接桥、环湖回廊、双苑分流、两座书院和通往食堂的室外梯。另检查了 12 个漫游落点。对 1,766 组门分别检查瞄准、开关动画、关门时的阻挡和开门后中央的通行净空。玻璃厅正门还测了遇到角色暂停和让开后恢复。

## 新资料与校准依据

工程截图与新视频保留在本机。镜头定位与复制框含 15 组已确认地点和 19 组按要求跳过的画面。第 237 秒的后山另列。可打开实景与模型对照，核对 D16 和 D18 的视线、D34 的石刻和西跑道方向的后山。

| 截图里的单体 | 登记建筑面积（平方米） | 在模型中的处理 |
| --- | ---: | --- |
| 综合楼 | 13,318 | 弘毅楼按地上 5 层，含挑高大厅。主墙顶约 23.4 米，不含屋脊。 |
| 高二教学楼 | 8,112.84 | 登记 4 层。年级与书院的对应未指定，保留书院名称。 |
| 体育馆 | 4,450.78 | 登记最大跨度 32.2 米。新版按手绘图和实景估放柱网。 |
| 报告厅 | 3,781.72 | 视频 02:53 的明德演艺厅。最大跨度 33.8 米，两列柱轴在 X = 60.60、94.40。 |
| 门卫 | 161.60 | 单层，两翼各按 16.16 × 5 米估放。 |
| 看台 | 89.49 | 登记 1 层。沿用实景确定的高低两段露天看台。 |

截图所示 60,801.28 平方米为Ⅰ标工程总建筑面积。单体面积按登记值记录，不等同于屋顶投影或用地面积。未按计容规则逐层复算。图中未给出建筑高度，除已知最大跨度外，柱位、各层标高和各房间尺寸仍是估计。截图另列地下室，未确定位置与范围，未据此开挖。

两张卫星截图的比例尺换算相差约 6.5%，本版保留以跑道为基准的尺度，按楼群轮廓、相互方位及通行关系校核。后山采用与可见坡面一致的网格碰撞，坡高按画面估计。学校南门右柱的竖匾因字样不清晰暂时留空。

## 实景资料

本地的实景和模型对照用于核对操场和校门。视频镜头定位记录了 25 组画面，20 组有已知位置或范围。C1 英语社、C3 醒狮社、C11 棋类、C13 书法社和 C15 志愿服务队仍待定，未据此推测地点。后续遇到无法匹配的新镜头，先按编号向校友确认。

平面分布图、航拍、球场、钟楼与看台和卫星图保存在本机。以南门为原点，+X 向东，+Z 向北，+Y 向上。1 单位对应 1 米。平面图按 `X = (u − 551) × 0.5`、`Z = (652 − v) × 0.5` 估算，跑道按 400 米、足球场按 105 × 68 米建模。

## 从源码构建

使用 Unity 6000.7.0f1、Unity CLI 和 Python 3.10 或更高版本。编辑器需要安装目标平台的 Build Support（Mono）。关闭当前项目的编辑器，在仓库根目录按需执行以下命令。

**Windows x64**

```sh
unity build . --target StandaloneWindows64 --output Builds/Release-0.3.1/Windows/yuhui.exe
python Tools/Release/package.py Builds/Release-0.3.1/Windows Builds/Release-0.3.1/yuhui-0.3.1-Windows-x64.zip
```

**macOS 通用版**

```sh
unity build . --target StandaloneOSX --execute-method YuhuiRelease.BuildMacUniversal --output Builds/Release-0.3.1/macOS-Universal/yuhui.app
python Tools/Release/package.py Builds/Release-0.3.1/macOS-Universal/yuhui.app Builds/Release-0.3.1/yuhui-0.3.1-macOS-Universal.zip
```

[Mac 构建脚本](Assets/Campus/Editor/YuhuiRelease.cs)同时构建 Intel 和 Apple Silicon 架构，完成后恢复编辑器原先的架构和 Xcode 设置。[打包脚本](Tools/Release/package.py)保留 Mac 可执行权限，排除调试文件和构建日志，并校验 ZIP 内容。发布前请在空的输出目录中构建。

### GitHub Packages

私有 NuGet 包 `yuhui` 的 `tools/` 目录包含两份桌面 ZIP 和校验文件，使用方法见[软件包说明](Tools/Release/NuGet/README.md)。只运行游戏时，从 [Releases](https://github.com/XneoZero/yuhui/releases/latest) 下载对应系统的 ZIP 即可。

构建完两个平台后，在仓库根目录用 PowerShell 7 和 NuGet CLI 执行以下命令。

```powershell
$release = "Builds/Release-0.3.1"
Get-ChildItem "$release/*.zip" | Sort-Object Name | ForEach-Object {
    "$((Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower())  $($_.Name)"
} | Set-Content "$release/SHA256SUMS.txt" -Encoding ascii
nuget pack Tools/Release/NuGet/yuhui.nuspec -BasePath . -Properties "version=0.3.1;release=$release" -OutputDirectory $release
```

将两个 ZIP、`SHA256SUMS.txt` 和 `yuhui.0.3.1.nupkg` 一起上传到对应版本的 Release 草稿。发布后，[GitHub Actions](.github/workflows/yuhui-package.yml) 会核对包内文件与 Release 下载文件的 SHA-256，发布到 GitHub Packages 并检查软件包的私有权限。更新版本时，请同步修改 Unity 的版本号、文件名和 Release 标签。

## 在 Unity 中修改

[南北中轴俯视图](Preview/Axis.jpg)的竖直中线对应 Unity 的 X = 0。南门、弘毅楼入口和校徽墙、图书馆、行知书院、育心湖拱桥及蕙兰雅苑与劲松雅苑之间的通道共用这条轴线。两侧书院和场馆保留平面图中的相对位置。

菜单「育辉校园 → 定位到全景」可回到全校视角。选中一栋楼，在 Scene 视图按 F 聚焦。新版弘毅楼按楼层保存在 [Hongyi](Assets/Campus/Hongyi)，双书院保存在 [Academies](Assets/Campus/Academies)，行健体艺馆和双苑湖区保存在 [Districts](Assets/Campus/Districts)，其余楼栋沿用[校园通用网格](Assets/Campus/Models)和[共享材质](Assets/Campus/Materials)。单独改色时先复制材质。移动楼栋时也要检查分开保存的连廊、台地、室内、楼梯和碰撞体。漫游速度及鼠标灵敏度可在「校园漫游」组件里调整。

### 更新交互门

门对象在层级「玉林市育辉高级中学 → 07 交互门」下，按楼栋分组。[门组件](Assets/Campus/Scripts/CampusDoor.cs) 管理门扇、开合进度与防夹。[玩家交互](Assets/Campus/Scripts/DoorInteraction.cs) 负责瞄准、遮挡检查及按键提示。每个门对象的 Start Open 决定初始状态。

日常运行无需重新生成。若调整原始门洞，先同步对应楼栋，然后在根目录执行 `python Tools/Campus/doors.py`，在 Unity 选择「育辉校园 → 更新交互门」。[门口数据](Assets/Campus/Editor/DoorLayout.json) 记录世界坐标、门型和固定门扇清除范围。导入会重建门组和对应的门洞副本，请先保存手工调整。原始模型资源保留，场景中的渲染和碰撞引用带开口的副本。

### 更新体艺馆和湖区

1. 单体源文件是 [行健室内外合模](SourceArt/Xingjian/Xingjian-Interior.glb) 和 [双苑与湖合模](SourceArt/Lakeside/Lakeside.glb)。请勿重复放置外形、连廊或分栋文件。校园原点分别为 (−84.75, 0, 47) 和 (0, 3.60, 241)，按 Unity X、Y、Z 排列。
2. 从工程根目录运行 `python Tools/Campus/district_support.py`，生成连廊、台地、看台、校门及绿化增量。选择「育辉校园 → 更新行健体艺馆、双苑与育心湖」。生成时会替换同名预制体和网格，已有材质调整保留。
3. [导入器](Assets/Campus/Editor/DistrictModels.cs) 读取本项目静态 GLB 的平移、法线、颜色和材质分组。请保持现有导出布局。Unity 中缩短了北岸栏杆，让出两侧梯口。已保存的场景可直接运行，无需 Python 或 Blender。

### 按参数重建

全校重建时，已有预制体的楼栋使用新版模型，公共连廊和庭院绿化统一使用 [Districts](Assets/Campus/Districts) 下的预制体。基础网格目录中保留的行知书院、思源食堂、贤竹雅苑和馨桂雅苑是生成门洞的原始网格。门洞文件名对应原始网格的 GUID，更新交互门时会用到这些网格及其 `.meta` 文件。

日常编辑无需运行以下命令。**重建会覆盖主场景和生成网格。** 先保存版本并备份手工修改的网格及 Blender 文件，仅复制场景仍会共享网格。

1. 修改[楼层](Tools/Campus/buildings.py)、[地坪和后山](Tools/Campus/terrain.py)、[露天连廊与楼梯](Tools/Campus/routes.py)、[湖畔回廊与门厅](Tools/Campus/lake_gallery.py)、[体艺馆](Tools/Campus/gym.py)、[立面](Tools/Campus/elevations.py)、[看台钟楼](Tools/Campus/stands.py)或[运动区](Tools/Campus/sports.py)。若调整层高，同时检查外梯、室内、[漫游定位](Assets/Campus/Scripts/CampusWalk.cs)和[灯光](Assets/Campus/Editor/CampusBuilder.cs)的固定坐标。
2. 在项目根目录用 Python 3.10 或更高版本执行 `python Tools/Campus/generate.py`，更新 `SourceArt/Export` 的 OBJ、MTL 和碰撞数据。
3. 在 Unity 中选择「育辉校园 → 从源模型重建场景」。构建脚本使用模板的 `SampleScene.unity` 作为灯光和相机底稿。重建后在 Build Profiles 中重新构建 Windows 版。
4. 如需同步 [Blender 源文件](SourceArt/Yuhui.blend)和预览图，安装 Blender 5.3 后执行 `blender --background --factory-startup --python Tools/Campus/preview.py -- --views`。此步骤会覆盖 .blend 与导览中的渲染图。渲染使用同一套几何数据，实时光照与预览会有差异。

`References`、`information` 中的原始资料和视频静帧仅在本地保留，不纳入 Git 或游戏包。构建产物、Unity 缓存也已忽略。提交项目时请保留资产的 .meta 文件。
