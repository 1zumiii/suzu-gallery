# 外观包格式（suzuThemeVersion 1）

与 Mac 设置程序“方寸画廊”导入导出的 ZIP 相同，Windows 端按同一格式互通。

## 包内文件

- `appearance.json`：外观设置，键名同 Mac `AppearanceSettings`（驼峰）。另加：
  - `suzuThemeVersion`：固定为 1。
  - `author`：作者名，App 只用于展示，去掉控制字符后截取前 40 个字符。
  - 不含 `otherBasicStyle`（另一套基础样式只属于本机）。
- `signature.txt`：可选，只有官方外观有，内容是 Base64 签名（见下文），不计入指纹。
- `skins/`：只放 `appearance.json` 引用到的图片，按角色命名：

| 字段 | 文件名 |
|---|---|
| backgroundImage / backgroundSource | `01-background.<ext>` / `01-background-original.<ext>` |
| widgetImage / widgetSource | `02-widget.<ext>` / `02-widget-original.<ext>` |
| frameImage / frameSource | `03-frame.<ext>` / `03-frame-original.<ext>` |
| framePieces.<P> / framePieceSources.<P> | `03-<P>.<ext>` / `03-<P>-original.<ext>` |

P 取 topLeft、top、topRight、left、right、bottomLeft、bottom、bottomRight。App 导入时不信任包里的路径和文件名，会重新分配本地名称；带 `-original` 的是原图，供重新处理用。

## 限制

- 整包不超过 64 MiB，图片单边 1～16384 像素，SVG 不接受（像素挂件的 SVG 由 App 重建）。
- 仓库打包用 ZIP 存储方式（不压缩）和固定时间戳，同样的输入得到逐字节相同的包。

## 内容指纹与签名

- `packageDigest`：外观包指纹，三端和画廊脚本用同一算法算，不依赖任何一端的 JSON 编码：
  1. 取包内 `appearance.json` 的原始字节，和它引用到的每个 `skins/` 文件，分别算 SHA-256；
  2. 每个文件写成一行“包内路径 + 空格 + SHA-256 十六进制 + 换行”，按路径排序；
  3. 前面加一行 `suzu-theme-sig-v1`，对整段 UTF-8 文本算 SHA-256。
  `signature.txt` 不计入。用 `python3 scripts/pack.py --digest <id>` 或 `SuzuSettings --theme-digest <zip>`（第一行）得到。
- `signature`：选填，只有官方外观有。官方 Ed25519 私钥对 `packageDigest` 十六进制串的 UTF-8 字节签名，Base64，打包时写入包内 `signature.txt`。App 内置公钥 `5IdJBExt2HtCR6Ua21qovgh4j5sNs4YjdrxnnbhMz30=`，验签通过才显示官方认证，从不信任包内自称的作者或认证字段。
- `contentDigest`：选填，旧版 App 的内容指纹，只用来认出用户本机升级前手动导入的同一外观，不参与验签。
