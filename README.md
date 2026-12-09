# Curated Studio Portrait Hub · 星光高定统一比例精选画廊

在线画廊（短链）：**https://mingxingku.vercel.app**（GitHub Pages 备用镜像：[pikanchuan86.github.io/dilraba-gallery](https://pikanchuan86.github.io/dilraba-gallery/)）

本项目是一个纯静态多频道高定人像写真画廊与 Apple Silicon 加速自动化人像标准化管线实践。全站共收录 **4 位明星频道、1,610 张**人工全量审片复核通过的高清棚拍人像（`1024×1536` WebP + `480w/720w` 响应式缩略图），所有频道严格统一面部比例、眼线位置、头顶留白与棚拍亮度标准，同时按气质配备专属高调柔光棚拍底色。

## 四频道总览（支持 URL 锚点直达）

| 频道 | 直达链接 | 精选数量 | 专属棚拍光影底色 | 实测面部高度 (`face_h`) | 实测眼线 (`eye_y`) |
|---|---|---:|---|---:|---:|
| **迪丽热巴** | [#dilraba](https://mingxingku.vercel.app/#dilraba) | **410** | 冰蓝白高调柔光 | `22.7% ± 0.8%` | `25.1% ± 0.9%` |
| **杨幂** | [#yangmi](https://mingxingku.vercel.app/#yangmi) | **400** | 香槟淡紫白高调柔光 | `22.5% ± 0.6%` | `25.2% ± 0.9%` |
| **倪妮** | [#nini](https://mingxingku.vercel.app/#nini) | **400** | 浅雾银灰高调柔光 | `22.5% ± 0.5%` | `25.0% ± 1.0%` |
| **关之琳** | [#guanzhilin](https://mingxingku.vercel.app/#guanzhilin) | **400** | 珍珠暖象牙高调柔光（含经典港风超分修复） | `22.5% ± 0.9%` | `25.1% ± 0.9%` |

## 核心特性

- **严格比例与亮度一致性**：SCRFD 关键点 + RMBG-1.4 发丝级 Alpha 轮廓联合解算几何锁定构图，并参考 `#47` 棚拍通透肤色统一暗部曝光与白平衡，保持黑发/深色礼服纯黑不发灰、白裙高光不溢出。
- **六重筛选 + 双闸门去重 + 全量人工目视复核**：ArcFace 身份聚类锁定 + 姿态过滤 + CLIP 时尚大片打分 + 构图前后双闸门去重 + 逐张审片剔除图库水印、话筒、海报文字与重复造型。
- **零依赖多频道静态前端**：顶部带头像胶囊一键切换明星频道（支持 `#dilraba` / `#yangmi` / `#nini` / `#guanzhilin` 直链分享）、支持 **评分排序 / 最新优先 / 最早优先** 新旧顺序切换与批次/评分筛选、全屏灯箱（支持键盘 `←/→/Esc`、手势滑动与相邻图预加载）。

## 目录结构

```text
.
├── index.html                   # 多频道静态画廊主页面
├── new_photos.json              # 迪丽热巴频道 410 张元数据
├── images/ & thumbs/            # 迪丽热巴母版与缩略图（向后兼容旧链接）
├── channels/
│   ├── index.json               # 四频道索引清单
│   ├── yangmi/                  # 杨幂频道（400 张 + photos.json）
│   ├── nini/                    # 倪妮频道（400 张 + photos.json）
│   └── guanzhilin/              # 关之琳频道（400 张 + photos.json）
├── build_gallery.py             # 重建多频道 index.html
├── generate_thumbs.py           # 从 images/ 重建缩略图
├── verify_gallery.py            # 全频道一致性校验
├── vercel.json                  # Vercel 短链边缘重写与静态缓存配置
├── CURATION_STANDARD.md         # 精选与统一比例抠图修图标准
└── LICENSE                      # MIT License
```

## 本地预览与校验

```bash
python3 -m http.server 8000
# 打开 http://localhost:8000

python3 build_gallery.py
python3 verify_gallery.py
```

## 版权与开源说明

- 本仓库代码与构建脚本基于 [MIT License](LICENSE) 开源。
- 画廊图片素材均源自公开活动、红毯、影视剧照及品牌宣传照，仅作个人学习、审美研究与静态网页排版展示用途，版权归原作者及所属机构所有；如有侵权请联系移除。
