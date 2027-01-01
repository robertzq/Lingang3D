# 临港 · 南汇新城

**[进入在线沙盘](https://www.rbthusky.cn/lingang/)**　·　[本地运行](#本地运行)　·　[模型与资料](#模型与资料)　·　[重新生成模型](#重新生成模型)

![日落时分，滴水湖与环湖天际线](预览/01%20滴水湖日落.png)

从滴水湖出发，看环湖街区怎样向大学城、产业园和东海延伸。这座用 Blender 和 Godot 制作的三维沙盘，既可以跟着列车、货轮看风景，也可以切到俯视地图，逐层阅读南汇新城的规划。

| [华灯初上](预览/02%20华灯初上.png) | [轨交 16 号线](预览/05%20轨交16号线.png) | [东海大桥](预览/06%20东海大桥.png) |
| :---: | :---: | :---: |
| ![暮色中的环湖街区](预览/02%20华灯初上.png) | ![列车驶向滴水湖](预览/05%20轨交16号线.png) | ![东海大桥临港段](预览/06%20东海大桥.png) |

更多画面　[滴水湖夜景](预览/03%20滴水湖夜景.png)　·　[环湖车流](预览/04%20环湖车流.png)　·　[海上货轮](预览/07%20海上货轮.png)

## 带朋友逛临港

[游玩住宿总览](https://www.rbthusky.cn/lingang/?place=weekend)把两座乐园和五家酒店放在同一张地图上。选地点查看近景，点「傍晚漫游」绕着建筑看，或用「上一站」「下一站」换地点。浏览器地址会跟着地点和视图更新，复制后即可分享。链接不保存手动调整的角度和时刻。

| [耀雪冰雪世界](https://www.rbthusky.cn/lingang/?place=snow-dusk) | [上海海昌海洋公园](https://www.rbthusky.cn/lingang/?place=haichang-dusk) | [南岛洲际酒店](https://www.rbthusky.cn/lingang/?place=island-dusk) |
| :---: | :---: | :---: |
| ![耀雪的滑雪图案屋顶](预览/08%20耀雪冰雪世界.png) | ![海昌的过山车与跨河缆车](预览/09%20海昌海洋公园.png) | ![滴水湖南岛的花瓣形酒店](预览/10%20滴水湖南岛.png) |

还可以直接看[冰雪世界皇冠假日](https://www.rbthusky.cn/lingang/?place=crowne)、[海昌度假酒店](https://www.rbthusky.cn/lingang/?place=resort)、[滴水湖假日酒店](https://www.rbthusky.cn/lingang/?place=holiday)和[上海临港凯悦酒店](https://www.rbthusky.cn/lingang/?place=hyatt)。在电脑上按 `7` 可从普通漫游或规划沙盘进入专题，手机上可点顶部的「游玩住宿」或「游玩」。

建筑外观、园内设施和高度都经过简化。建模依据和资料链接见[耀雪](src/leisure_snow.py)、[海昌](src/leisure_ocean.py)、[酒店](src/leisure_hotels.py)及[沙盘资料页](https://www.rbthusky.cn/lingang/licenses.html)。

## 从哪里看起

- **看规划**　点「规划沙盘」，对照滴水湖核心区的「一环五片」。切到「新城全景」，再看「一核一带四区」与海岸线的关系。
- **看交通**　沿环湖道路观察车流，跟随 16 号线列车经过书院、临港大道和滴水湖一带，或乘货轮视角望向东海大桥。
- **找地点**　可切换功能分区、交通骨架、蓝绿空间、城市地标、产业园、学校和游玩住宿七个专题。点选标签或地块，查看地点介绍。

| 操作 | 动态漫游 | 规划沙盘 |
| --- | --- | --- |
| 切换视图 | `1–5` 选机位，`←` `→` 切换 | `1–7` 选专题，`Tab` 切换范围 |
| 调整镜头 | 拖动旋转或俯仰，滚轮缩放 | 左键平移，右键旋转或俯仰，滚轮缩放 |
| 空格键 | 暂停或恢复昼夜变化 | 切换俯视 |

按 `M` 在两种模式间切换，按 `R` 复位。手机上可单指拖动、双指缩放或旋转。

## 本地运行

1. 下载并解压完整仓库。用 **Godot 4.7.1** 导入 [godot/project.godot](godot/project.godot)，等待首次资源导入完成，按 `F5` 运行。
2. 想编辑城市模型，可用 **Blender 5.2.2 LTS** 打开 [blender/Lingang.blend](blender/Lingang.blend)。实体视图使用顶点色，交通专题集合默认隐藏。

[主场景](godot/main.tscn)直接载入 [lingang.glb](godot/art/lingang.glb)。模型、路径、灯光点位和中文字体子集均已随工程提供，本地运行无需下载地图或安装 Python。

导出网页版时，先安装匹配 Godot 版本的导出模板，在仓库根目录创建 `web` 文件夹，再用 **Web** 预设导出到 `web/index.html`。用 HTTP 服务预览，例如在仓库根目录运行 `python -m http.server 8080 --bind 127.0.0.1 --directory web`，打开 [本机预览](http://127.0.0.1:8080/)。

## 模型与资料

沙盘覆盖南汇新城及周边约 **324 平方千米**。其中 2,578 个建筑体块依据开放地图轮廓生成，另有 1,367 个按规划和路网补充的体块，可在界面中关闭。模型以滴水湖附近为原点，单位为千米。Blender 中 X 向东、Y 向北、Z 向上。

> 底板边缘不代表行政界线。建筑高度、道路宽度、车船数量与班次均有简化，16 号线地下段抬至地面展示。园区位置和校园轮廓仅供示意。请勿用于测绘、导航、工程、权属或学区判断。

- **规划依据**　[滴水湖核心片区单元规划](https://ghzyj.sh.gov.cn/ghjh/20230309/38085a7e83a848dd8c3d3cd23ce662be.html)图 2-1、[南汇新城“十四五”规划建设行动方案](https://ghzyj.sh.gov.cn/pd/20210416/a85f74b3614848d88375de3adfa914b4.html)图 1、[南汇新城总体城市设计](https://ghzyj.sh.gov.cn/cmsres/79/79cd207c2012490c954feaa406976a8a/93a466a6e3d209d983db3ab833ff9bd8.pdf#page=42)第 33、42 页。
- **地理数据**　© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。建筑、道路、水系和场地轮廓来自 [Geofabrik 上海提取](https://download.geofabrik.de/asia/china/shanghai.html)，原始快照时间为 2026-12-30 21:21 UTC。
- **影像核对**　[Copernicus Sentinel-2B L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_51RUQ_20261130_0_L2A) 2026-11-30 真彩色影像用于核对岸线、交通走向和组团密度，模型未嵌入卫星图。
- **地点与署名**　[产业园资料](src/parks.py)和[学校资料](src/campuses.py)列出各点来源。另见[资料与许可页](https://www.rbthusky.cn/lingang/licenses.html)、[Noto Sans SC 字体子集许可](data/OFL.txt)及 [Godot Engine 许可](data/Godot-license.txt)。

## 重新生成模型

仅在需要重建时执行。请先备份手工修改过的模型，以下步骤会覆盖同名文件。准备 Python 3.13 虚拟环境和 Blender，将上海 OSM 提取文件放在 `data/shanghai.osm.pbf`。原始数据和中间文件未随仓库提供。

在仓库根目录执行下列 PowerShell 命令，假定已激活虚拟环境，且 `blender` 可从命令行启动。

```powershell
python -m pip install -r src/requirements.txt
New-Item -ItemType Directory -Path checks -Force
python -X utf8 src/extract.py
python -X utf8 src/terrain.py
blender -b --factory-startup --python-exit-code 1 --python src/blender_model.py
```

- 提取脚本生成 `data/features.jsonl`。部分脚本依赖特定的 OSM 要素编号，改用较新数据时，请先复核编号与轮廓，结果可能与仓库中的模型不同。
- 如需同步专题数据，依次执行 `src/metro.py`、`src/traffic_paths.py`、`src/parks.py` 和 `src/campuses.py`。
- 如需扩充中文字库，先检查 [src/font.py](src/font.py) 中的 Noto Sans SC 可变字体路径，再运行脚本。完成后回到 Godot，等待资源重新导入。
