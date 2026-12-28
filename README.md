# 长春师范大学 · 3D 数字孪生沙盘 (CCNU Campus Twin)

基于 **OpenStreetMap 真实建筑轮廓 + ArcGIS 高清卫星影像** 校准的 three.js 可交互校园数字孪生。

🔗 **在线访问：<https://leo-li638.github.io/ccnu-campus-twin/>**

## 特性

- **907 栋建筑 1:1 真实建模**：OSM 真实轮廓，41 栋带真实楼名（主楼、图书馆、各学院、学生公寓…）
- **GCJ-02 纠偏**：OSM(WGS84) 与中国区影像(GCJ-02) 的 350m 偏移已修正，道路精确对齐卫星图
- **鲜艳分区配色**：教学楼米黄 / 实验楼天蓝 / 食堂橙 / 礼堂砖红 / 体育场馆蓝顶 / 公寓米白
- **程序化窗格立面**：3.2m 层高 × 3.5m 开间，昼夜两套纹理，夜景暖黄亮窗
- **TURBOCORE 风格数字孪生 UI**：建筑索引树（可搜索）/ 建筑档案 / 显示控制 / 实时 FPS
- **交互**：左键旋转 · 滚轮缩放 · 右键平移 · 点击建筑查看档案 · 楼名标签 · 自动旋转 · 夜景灯光
- **彩蛋**：📍 薄肌俱乐部部长 Leo 的 428 寝室（第四学生公寓四层左二，面向第五公寓）金色横幅 + 脉冲光环标注
- **颜色验收闭环（2026-12-28）**：`?audit=1` 进入中性日间验收模式（PBR 材质、固定曝光、无 Bloom/LUT/雾/描边）；多源参考、8 组并排图、CIEDE2000 报告与阻塞清单见 [`src/validation/color-audit/REPORT.md`](src/validation/color-audit/REPORT.md)。`?legacy=1` 保留旧渲染回退。

## 使用

双击 `index.html` 或访问上方在线链接即可（需联网加载 three.js CDN 与 OSM 数据）。

## 技术栈

three.js 0.160 · 单页零构建 · 数据管线：Overpass API → GCJ-02 纠偏 → Web 墨卡托 → 场景米制坐标

## 数据源

- 建筑轮廓 / 路网 / 地名：© OpenStreetMap contributors (ODbL)
- 影像校准：Esri ArcGIS World Imagery
