# 长春师范大学 · 3D 数字孪生沙盘 (CCNU Campus Twin)

基于 **OpenStreetMap 真实建筑轮廓 + ArcGIS 高清卫星影像** 校准的 three.js 可交互校园数字孪生。

🔗 **在线访问：<https://leo-li638.github.io/ccnu-campus-twin/>**

## 特性

- **907 栋建筑 1:1 真实建模**：OSM 真实轮廓，41 栋带真实楼名（主楼、图书馆、各学院、学生公寓…）
- **GCJ-02 纠偏**：OSM(WGS84) 与中国区影像(GCJ-02) 的 350m 偏移已修正，道路精确对齐卫星图
- **实拍取色配色**：教学楼米黄 / 实验楼灰白 / 食堂橙红招牌 / 礼堂砖红 / 体育场馆蓝绿玻璃 / 公寓米白 + 蓝腰线 —— 色值取自官网与 B 站实拍，见《实拍取色》
- **程序化窗格立面**：3.2m 层高 × 3.5m 开间，昼夜两套纹理，夜景暖黄亮窗
- **🎨 油漆泼溅渲染（2027-01-01，默认开启）**：每一栋建筑都按「油漆泼溅 / 涂装」手法渲染 —— 逐栋独立 seed 的泼溅色块、飞溅圆点、竖向流挂（漆泪）、刷痕；颜色取自**该楼实拍固有色**（墙面 / 屋面 / 点缀三通道 → 深色漆 · 原色漆 · 罩白高光 · 点缀漆）。详见下方《油漆泼溅渲染引擎》
- **TURBOCORE 风格数字孪生 UI**：建筑索引树（可搜索）/ 建筑档案（含每栋楼的「油漆配方」色卡）/ 显示控制 / 实时 FPS
- **交互**：左键旋转 · 滚轮缩放 · 右键平移 · 点击建筑查看档案（并触发该楼颜料爆喷）· 楼名标签 · 自动旋转 · 夜景灯光（漆面荧光）
- **彩蛋**：📍 薄肌俱乐部部长 Leo 的 428 寝室（第四学生公寓四层左二，面向第五公寓）金色横幅 + 脉冲光环标注
- **颜色验收闭环（2026-12-28）**：`?audit=1` 进入中性日间验收模式（PBR 材质、固定曝光、无 Bloom/LUT/雾/描边）；多源参考、8 组并排图、CIEDE2000 报告与阻塞清单见 [`src/validation/color-audit/REPORT.md`](src/validation/color-audit/REPORT.md)。`?legacy=1` 保留旧渲染回退。

## 🎨 油漆泼溅渲染引擎（Paint Splash Engine）

> 代码全部在 `index.html` 的「油漆泼溅渲染引擎」分段内（单页零构建，无新增依赖）。

### 1. 逐栋差异化 —— 907 栋 = 907 套泼溅

建筑墙面 / 屋面每顶点携带 `aSeed`（楼号）、`aH`（楼高）、`aAcc`（该楼点缀色 accent）。
片元着色器用 `aSeed` 做哈希，得到每栋楼独立的：

| 图层 | 技术 | 说明 |
|---|---|---|
| 主泼溅场 | 双域扭曲 fbm（value noise，3 octave） | 两条独立分割线 → 深色漆块 / 现实原色 / 罩白高光 / 点缀色（檐口·玻璃·招牌），硬边（窄 smoothstep）保持颜料「液态」锐度 |
| 飞溅圆点 | cell 随机圆（3×3 邻域查表） | 两档口径：小点≈0.6–2.6m 罩白 + 大点≈1–6m 点缀色，同心高光核 |
| 竖向流挂 | 各向异性值噪声（x 高频 / y 低频） | 只在竖直墙面出现（`#ifndef SPLASH_ROOF`），漆泪沿重力方向拉长 |
| 刷痕 | 方向性噪声 | 立面明暗微扰，模拟滚筒 / 刷子走向 |
| 窗格保护 | 用 `diffuseColor` 亮度区分玻璃 / 墙体 | 玻璃吃薄漆、墙体吃满漆，保留 3.2m×3.5m 程序化窗格可读性 |

### 2. 实拍取色 —— 每个颜色对得上照片

2027-01-01 补采真图：**官网《校园风光》原图**（`www.ccsfu.edu.cn/xxgk/xyfg.htm`）+ 校训石 / 美术学院实拍 + **B 站封面**（南门校名墙、主楼航拍、学生食堂）。
取色脚本 [`reference/real/sample_colors.py`](reference/real/sample_colors.py) 按归一化 ROI 对每张照片取**中位色**，结果落 [`reference/real/sampled_colors.json`](reference/real/sampled_colors.json)（含 ROI 坐标与样本图路径，可复跑；`python sample_colors.py` 同时输出 `.tmp/roi_*.jpg` 位置校验图）。

| 建筑 / 类别 | 墙面 wall | 屋面 roof | 点缀 accent | 来源（取样值） |
|---|---|---|---|---|
| 主楼 #67 | `#D7DEE4` | `#B7BCC0` | `#4D8AB5` 蓝玻璃 | 官网 `22222.jpg`（塔身受光 `#D8DCE8`、裙楼玻璃 `#488FBD`）+ 校训石实拍 `IMG_9537` |
| 新图书馆 #68 | `#D3D0C6` | `#B9BFC2` | `#5E98A0` 青蓝玻璃 | 官网 `xintushuguan.jpg`（浅暖灰白塔楼 + 青蓝玻璃裙楼） |
| 体育馆 #109 | `#D6D9D4` | `#B4B9B6` | `#5BB2B8` 蓝绿玻璃带 | 官网 `tiyuguan.jpg`（玻璃带 `#5BBABE`） |
| 旧图书馆 #112 | `#CBB994` | `#8A8580` | `#7E4038` 砖红檐 | 知乎实拍（曝光归一 `#C6B48F / #7E4038`） |
| 弘毅堂 #66 | `#E9E0C5` | `#B0AA9C` | `#9A5040` 红棕檐 | 搜狐 / 长师官微实拍（门架 `#E9E0C5` 红字 `#994445`） |
| 第四学生公寓 #122 | `#E3DED2` | `#BFC4C6` | `#7D9AC4` 蓝色腰线 | 官网 `xueshengsushe.jpg`（腰线实测 `#7D9AC4`） |
| 美术学院 | `#B5AA9C` | `#B0AAA0` | `#7E4E4E` 竖红条带 | 官网 `IMG_9639.jpg`（墙 `#B8AFA6`、玻璃 `#677EA0`、红带 `#7E4E4E`） |
| 食堂 / 餐厅类 | `#EFE8DA` | `#C6C0B4` | `#D4675A` 橙红招牌 | B 站封面 `BV1jC4y1g7Jb` 学生食堂（招牌 `#DD7165`、黄雨棚 `#F5CB45`） |
| 教学楼 / 学院类 | `#EFE5D0` | `#C4BCAE` | `#B0795C` 砖红檐口 | 官网 `22222.jpg` 左下砖红砖楼 + 一期同系 |
| 体育场馆类 | `#D6D9D4` | `#B4B9B6` | `#5BB2B8` | 同体育馆 |
| 公寓类 | `#E3DED2` | `#BFC4C6` | `#7D9AC4` | 同宿舍区 |

无实拍的 866 栋未命名建筑按 `CATS` 类别取照片同系色（不再随机撞色）。

### 3. 现实配色 → 四档漆（默认主题「写实漆」）

每栋楼有 wall / roof / accent 三个固有色通道（`KEY_BUILDINGS` / `ANCHOR_OVERRIDES` / `CATS`，accent 经每顶点属性 `aAcc` 传入），着色器派生：

```
cA 深色漆 = adj(墙色, 饱和×1.42, 明度×0.74)        // 阴影面漆 ≈15% 面积
cB 原色漆 = adj(墙色, 饱和×1.08, 明度×1.04)        // 现实固有色（主导 ≈60%）
cC 罩白   = adj(墙色, 饱和×0.58, 明度×1.30) → 象牙白混 24%   // 受光高光 ≈14%
cD 点缀漆 = adj(点缀色, 饱和×1.30, 明度×0.96)      // 砖红檐口 / 蓝玻璃 / 橙红招牌 / 蓝色腰线 ≈10%
```

阈值按 fbm 实测分位标定（fA / fB：p15≈0.20 · p50≈0.52 · p85≈0.85），保证**原色漆主导**；屋面（`#define SPLASH_ROOF`）多给一点漆面变化（深色 ≈20% / 罩白 ≈16% / 点缀 ≈18%）。
所以：主楼仍是灰白塔楼 + 蓝玻璃点缀、旧图书馆仍是淡黄墙 + 砖红檐、食堂橙红招牌、公寓米白 + 蓝腰线、体育馆白墙 + 蓝绿玻璃带 —— 只是被「泼」上了自己那套颜色的漆。
另附 3 套**撞色涂鸦**主题（长师四色 / 霓虹夜 / 印象派）可在左侧「调色板」按钮切换（默认不启用）。

### 4. 逐栋「上漆」动画

`uPaint` 0→1 驱动：每栋楼按 `hash(seed)` 取自己的起喷时刻（`order*0.50`）+ 0.42 时长，从楼顶向楼脚浇盖（前沿高度 + fbm 扰动 → 不规则流淌前沿）。页面加载后自动播放一次（等开机遮罩淡出），底部 **🎨 重新泼溅** 按钮 / 面板 **▶ 重播** 随时重播。

### 5. 颜料粒子（GPU Points）

`1,600` 粒子环形缓冲（单次 draw call）：上漆动画期间随楼喷溅 + 全场漆雨；点击建筑触发该楼配色爆喷；完成后最近楼宇屋檐常态滴漆。粒子颜色与楼面同源（同一套 `paintRecipe()` 哈希）。

### 6. 油画后处理（自建 RenderTarget 管线）

`?post=0` 可关。仅泼溅模式接管渲染（`?audit=1` / `?paint=0` / `?legacy=1` 走原始管线，颜色验收零影响）：

1. 笔触抖动：低频噪声轻推采样坐标（手绘手抖）
2. 色调分离：通道量化 11 阶（油画色块）
3. Sobel 勾线：亮度 3×3 梯度 → 加深轮廓
4. 饱和度 + 暗角
5. 线性 → sRGB 手动转换，画布颗粒 / 纸纹在 sRGB 域叠加（暗部不被放大）

### 7. 屋顶

原工程屋顶多边形位于 y=0（不可见）；泼溅模式下顶点着色器按 `aH` 把屋顶抬到楼顶并吃满漆（`#define SPLASH_ROOF` 分支改用 xz 平面坐标，避免 1D 条纹），获得完整的「彩绘屋顶」。

### URL 参数速查

| 参数 | 作用 |
|---|---|
| （默认） | 油漆泼溅渲染 + 油画后处理，实拍取色（写实漆） |
| `?paint=0` | 关闭泼溅，回退原始渲染 |
| `?post=0` | 泼溅渲染但关闭后处理 |
| `?audit=1` | 中性日间颜色验收（强制关闭泼溅） |
| `?legacy=1` | 旧渲染回退（传统配色，无泼溅） |

### 调试 API（控制台 / 自动化截图用）

`window.__paint.info() · set('paint'|'splash'|'post'|'night', v) · theme(i) · replay() · burst(i) · select(i) · cam(px,py,pz,tx,ty,tz)`

### 效果图

| 写实漆 · 俯瞰 | 主楼 · 白灰塔楼 + 蓝玻璃 |
|---|---|
| ![overview](docs/paint-splash/01_overview_real.png) | ![main](docs/paint-splash/02_main_tower.png) |
| **体育馆 · 白墙 + 蓝绿玻璃带** | **新图书馆 / 教学区** |
| ![gym](docs/paint-splash/03_gym.png) | ![newlib](docs/paint-splash/04_newlib_teach.png) |
| **公寓 · 米白 + 蓝腰线** | **主楼档案 · 油漆配方** |
| ![dorm](docs/paint-splash/05_dorm.png) | ![recipe](docs/paint-splash/06_main_recipe.png) |
| **夜景 · 漆面荧光（俯瞰）** | **夜景 · 近景** |
| ![night](docs/paint-splash/07_night_glow.png) | ![nightclose](docs/paint-splash/09_night_close.png) |
| **撞色主题 · 霓虹夜** | |
| ![neon](docs/paint-splash/08_neon_theme.png) | |

## 使用

双击 `index.html` 或访问上方在线链接即可（需联网加载 three.js CDN 与 OSM 数据）。

## 技术栈

three.js 0.160 · 单页零构建 · 数据管线：Overpass API → GCJ-02 纠偏 → Web 墨卡托 → 场景米制坐标
泼溅引擎：`onBeforeCompile` 着色器注入（MeshToonMaterial）· 程序化 GLSL 噪声（value noise / fbm）· 每顶点属性（aSeed / aH / aAcc）· GPU Points 粒子 · WebGLRenderTarget + 全屏后处理
实拍取色：PIL 区域中位色（`reference/real/sample_colors.py` → `sampled_colors.json`）

## 数据源

- 建筑轮廓 / 路网 / 地名：© OpenStreetMap contributors (ODbL)
- 影像校准：Esri ArcGIS World Imagery
- 颜色参考：长春师范大学官网《校园风光》公开照片（2023-12-11 资源）、B 站公开视频封面（BV1vJ411A7ZC / BV19E41167Yp / BV1jC4y1g7Jb）、知乎 / 搜狐公开实拍 —— 仅作颜色参考，详见 `reference-manifest.json`
