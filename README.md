# Suzu 画廊

<p align="center"><img src="docs/gallery.png" width="656" alt="Suzu 设置中的方寸画廊页"></p>

本仓库是 Suzu 输入法“方寸画廊”的官方外观源。在 Suzu 设置的“方寸画廊”页打开右上角的“在线画廊”，即可浏览、下载和更新这里的外观。

## 已收录的外观

| 外观 | id | 说明 |
|---|---|---|
| 投币梦游 | `coin-dream` | <img src="previews/coin-dream/scene.png" width="228" alt="投币梦游"><br>场景外观，需要 Suzu 3.7.0 及以上版本 |
| 流溢 | `emanation` | <img src="previews/emanation/scene.png" width="205" alt="流溢"><br>场景外观，需要 Suzu 3.4.0 及以上版本 |
| 回响 | `echo` | <img src="previews/echo/scene.png" width="220" alt="回响"><br>场景外观，需要 Suzu 3.4.0 及以上版本 |
| 阴极射线 | `cathode-ray` | <img src="previews/cathode-ray/scene.png" width="192" alt="阴极射线"><br>场景外观，需要 Suzu 3.3.0 及以上版本 |
| 炼金工坊 | `alchemy` | <img src="previews/alchemy/scene.png" width="260" alt="炼金工坊"><br>场景外观，需要 Suzu 3.3.0 及以上版本 |
| 深海琉璃 | `frosted-glass` | <img src="previews/frosted-glass/scene.png" width="162" alt="深海琉璃"><br>场景外观，需要 Suzu 3.0.0 及以上版本 |
| 天界仪轨 | `celestial-orrery` | <img src="previews/celestial-orrery/scene.png" width="220" alt="天界仪轨"><br>场景外观，需要 Suzu 3.3.0 及以上版本 |
| 奶油画室 | `cream-studio` | |
| 青岚夜班 | `night-shift` | |
| 樱下小憩 | `sakura-nap` | App 内置预设 |
| 星夜初雪 | `starlit-snow` | App 内置预设 |

## 在 App 中使用

1. 打开 Suzu 设置，进入“方寸画廊”。
2. 确认右上角的“在线画廊”已打开。在线外观与本地外观显示在同一个列表中。
3. 在外观卡片上点“下载”。下载完成后点“应用”。
4. 画廊上的版本比本地新时，卡片上出现“更新”。

带官方标识的外观由维护者签名。App 下载后用内置公钥校验签名和外观包指纹，校验通过才显示官方标识。没有签名的外观照常下载使用，只是没有官方标识。

齿轮按钮可切换下载源。“官方源”读取本仓库，“自定义”可填写其他画廊的 `catalog.json` 地址。

## 用 MCP 让 Agent 设计主题

方寸绘境自带 MCP 服务。接入后，Agent 可以新建场景外观，修改材质、灯光、模型和动画，查看渲染结果，再存进画廊。支持 macOS 和 Windows，需要 Suzu 3.3.0 及以上版本。

### 接入

1. 打开 Suzu 设置，进入“方寸绘境”，点页面右上角的“MCP”。
2. 在列表中找到要用的应用，点“添加”。列表显示本机已安装的 Antigravity、Claude、Codex 和 Cursor。Claude 和 Cursor 会再弹出一次确认。添加时会同时打开“启用 MCP 服务”。
3. 在该应用中新开一个对话。

VS Code 在“更多”菜单中添加。其他支持 MCP 的应用，从“更多”中选“复制 MCP 配置”，粘贴到该应用的配置里。

### 使用

直接说明想要的题材，例如：

> 用 suzu-theme 做一个主题，题材是雨天的车窗。先给我看预览，满意后再保存。

保存后，外观出现在“方寸画廊”的“我的主题”中，不会替换正在使用的外观。之后可以在绘境中继续调整，也可以让 Agent 接着修改。需要参考某个已有主题时，把主题名告诉 Agent。

| 工具 | 用途 |
|---|---|
| `guide` | 查看可用的材质、灯光、部件和动画，以及场景文件的格式 |
| `list` | 列出已上架的场景外观和可用的 3D 模型 |
| `new` | 从空白或已有主题新建 |
| `show` | 查看当前的场景文件和参数 |
| `write`、`edit` | 替换整个场景，或逐项修改 |
| `import` | 将本机的图片、动图或 `.glb` 模型放进主题，图片会转为像素贴图。需要 Suzu 4.0.0 及以上版本 |
| `set` | 修改字号、间距和文字发光等参数 |
| `preview` | 渲染预览图，并给出尺寸和文字对比度 |
| `animate` | 导出动图 |
| `save` | 存进“我的主题” |

“启用 MCP 服务”默认关闭。关闭后 Agent 无法使用这些工具，已添加的应用保持不变，重新打开即可继续使用。

MCP 服务在本机运行，只处理主题文件，不读取输入记录。场景内容和预览图会交给所用的 Agent。背景图、挂件和边缘装饰不能通过 MCP 添加，须在绘境中设置。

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
