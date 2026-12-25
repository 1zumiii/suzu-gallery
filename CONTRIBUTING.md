# 分享你的主题包

主题包在 Suzu 设置的“方寸绘境”中制作。在这一页调整字体、颜色和描边，在“个性装饰”中添加背景、挂件和边缘装饰，上方的实时预览会立即显示效果。

<p align="center"><img src="docs/editor.png" width="656" alt="Suzu 设置中的方寸绘境页"></p>

场景外观也可以由 Agent 通过 MCP 制作，见 [README](README.md#用-mcp-让-agent-设计主题)。

制作完成后，在“方寸画廊”中点“保存当前外观”，再从卡片菜单选“导出外观包…”，得到一个 ZIP 文件。导出的主题包只包含设置和用到的图片。

分享前确认以下几点：

- 素材由作者本人创作，或已获得授权。
- 单个主题包不超过 64 MiB。
- 主题包名称不超过 40 个字。

## 方式一：提交 Issue

1. 在本仓库新建 Issue，选择“分享你的主题包”模板。
2. 填写名称、作者名和简介，把导出的 ZIP 拖进 Issue 附件。
3. 维护者整理入库后关闭 Issue。主题包随后出现在 App 的在线画廊中。

GitHub 的 Issue 附件不超过 25 MB。主题包更大时，改用方式二。

## 方式二：提交 Pull Request

需要 Python 3.10 或更新版本。生成预览图需要 macOS。

1. Fork 本仓库并克隆到本地。
2. 新建 `themes/<id>/theme.json`，格式见 `schemas/theme.schema.json`。id 只用小写字母、数字和连字符，发布后不再修改。示例：

   ```json
   {
     "id": "my-theme",
     "name": "我的外观",
     "author": "作者名",
     "version": "1.0.0",
     "minAppVersion": "2.0.0",
     "tags": ["清新"],
     "description": "一句话简介"
   }
   ```

   `license` 选填，写 SPDX 标识，如 `CC-BY-4.0`。

3. 规范化主题包，生成 `themes/<id>/<id>-<version>.zip`：

   ```sh
   python3 scripts/pack.py <id> ~/Downloads/导出的外观.zip
   ```

4. 生成索引和预览图，再运行校验：

   ```sh
   python3 -m pip install -r scripts/requirements.txt
   python3 scripts/build_catalog.py --previews
   python3 scripts/verify.py
   ```

5. 提交改动并发起 Pull Request。CI 会再运行一次校验。

更新已发布的外观时，提高 `version`，用新导出的 ZIP 重新运行第 3、4 步。旧版本的包会被删除，历史版本保留在 Git 记录中。只修改 `name`、`tags` 或 `description` 时，运行第 4 步即可。

## 官方签名

只有维护者能为外观签名，签名私钥保存在维护者设备的钥匙串中。带签名的外观在 App 中显示官方标识。签名步骤：

```sh
python3 scripts/pack.py --digest <id>     # 输出主题包指纹，填入 theme.json 的 packageDigest
swift scripts/sign.swift <packageDigest>  # 输出签名，填入 theme.json 的 signature
python3 scripts/pack.py <id>              # 把作者和签名写进主题包
```

签名后修改主题包中的任何文件，签名都会失效，须重新签名。

## 约定

- 主题包只放实际引用的图片。
- 不提交 `tmp/` 目录和任何私钥。
