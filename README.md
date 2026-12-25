# Suzu 画廊

<p align="center"><img src="docs/gallery.png" width="656" alt="Suzu 设置中的方寸画廊页"></p>

本仓库是 Suzu 输入法“方寸画廊”的官方外观源。在 Suzu 设置的“方寸画廊”页打开右上角的“在线画廊”，即可浏览、下载和更新这里的外观。

## 已收录的外观

| 外观 | id | 说明 |
|---|---|---|
| 星夜初雪 | `starlit-snow` | App 内置预设 |
| 樱下小憩 | `sakura-nap` | App 内置预设 |
| 青岚夜班 | `night-shift` | |
| 奶油画室 | `cream-studio` | |
| 天界仪轨 | `celestial-orrery` | <img src="previews/celestial-orrery/scene.png" width="220" alt="天界仪轨"><br>场景外观，需要 Suzu 3.3.0 及以上版本 |
| 深海琉璃 | `frosted-glass` | <img src="previews/frosted-glass/scene.png" width="162" alt="深海琉璃"><br>场景外观，需要 Suzu 3.0.0 及以上版本 |
| 炼金工坊 | `alchemy` | <img src="previews/alchemy/scene.png" width="260" alt="炼金工坊"><br>场景外观，需要 Suzu 3.3.0 及以上版本 |
| 阴极射线 | `cathode-ray` | <img src="previews/cathode-ray/scene.png" width="192" alt="阴极射线"><br>场景外观，需要 Suzu 3.3.0 及以上版本 |

## 在 App 中使用

1. 打开 Suzu 设置，进入“方寸画廊”。
2. 确认右上角的“在线画廊”已打开。在线外观与本地外观显示在同一个列表中。
3. 在外观卡片上点“下载”。下载完成后点“应用”。
4. 画廊上的版本比本地新时，卡片上出现“更新”。

带官方标识的外观由维护者签名。App 下载后用内置公钥校验签名和外观包指纹，校验通过才显示官方标识。没有签名的外观照常下载使用，只是没有官方标识。

齿轮按钮可切换下载源。“官方源”读取本仓库，“自定义”可填写其他画廊的 `catalog.json` 地址。

## 分享你的主题包

自己做的主题包可以分享到本仓库，供其他用户下载。在 App 中，自制主题的卡片菜单里有“去画廊分享…”，点击后打开分享说明 [CONTRIBUTING.md](CONTRIBUTING.md)。分享有两种方式：

- 提交 Issue：附上从 App 导出的主题包，由维护者整理入库。不需要安装任何工具。
- 提交 Pull Request：自行打包并生成索引，适合熟悉 Git 的作者。

分享的主题包默认不带签名，不显示官方标识。

## 仓库结构

```
catalog.json        索引，客户端读取的唯一入口，由脚本生成
themes/<id>/        theme.json（条目信息与签名）和规范化的外观包 <id>-<version>.zip
previews/<id>/      卡片预览图（背景、挂件、顶边的第一帧，长边 480 像素。场景外观为渲染一帧的 scene.png）
schemas/            索引、外观条目和外观包的格式说明
scripts/            打包、签名、校验和索引生成工具
widgets/            预留：单独分发的挂件
backgrounds/        预留：单独分发的背景
borders/            预留：单独分发的边缘装饰
docs/               README 用图
```

## 客户端读取方式

本仓库直接作为静态站点使用，不另行发布。索引地址：

- `https://raw.githubusercontent.com/1zumiii/suzu-gallery/main/catalog.json`
- 镜像：`https://cdn.jsdelivr.net/gh/1zumiii/suzu-gallery@main/catalog.json`（单个文件不超过 50 MB）

主题包和预览图的路径都相对于索引地址。客户端的处理顺序：

1. 读取 `catalog.json`。
2. 按 `package.path` 下载主题包，核对 `size` 和 `sha256`。
3. 条目带 `signature` 时，解包后计算主题包指纹（算法见 `schemas/package.md`），用内置公钥验证签名。
4. 导入时在 `meta.json` 中记录 `source: gallery`、`galleryId` 和 `version`，用于检查更新。

## 本地测试

```sh
python3 -m pip install -r scripts/requirements.txt
python3 scripts/verify.py                      # 校验全部外观和索引
python3 scripts/build_catalog.py --previews    # 重新生成索引和预览图（需要 macOS）
```
