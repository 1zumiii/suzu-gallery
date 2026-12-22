#!/usr/bin/env python3
"""校验仓库内容，CI 与本机提交前都跑这一个脚本。

检查项：
  1. catalog.json 与 themes/*/theme.json 符合 schemas/ 下的格式（需要 jsonschema）
  2. 包已规范化（再跑一次 pack.py 结果不变），体积、sha256 与 catalog.json 一致
  3. 包内只有 appearance.json 与它引用的 skins/ 图片，suzuThemeVersion 为 1，作者与签名与索引一致
  4. 复算外观包指纹（packageDigest），有签名的（官方外观）能用 catalog.json 里的公钥验过；签名选填
  5. 预览图存在

contentDigest 是旧版 App 的指纹，只用来认出本机旧外观，这里不复算。
"""
import base64
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

from pathlib import Path

import pack

ROOT = pack.ROOT
errors = []


def err(msg):
    errors.append(msg)
    print("✗", msg)


def main():
    import jsonschema
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    jsonschema.validate(catalog, json.loads((ROOT / "schemas/catalog.schema.json").read_text(encoding="utf-8")))
    theme_schema = json.loads((ROOT / "schemas/theme.schema.json").read_text(encoding="utf-8"))
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(catalog["publicKey"]))

    slugs = pack.all_slugs()
    listed = [t["id"] for t in catalog["themes"]]
    if sorted(listed) != slugs:
        err(f"catalog.json 与 themes/ 不一致：{listed} vs {slugs}")
    for t in catalog["themes"]:
        slug = t["id"]
        manifest = json.loads((ROOT / "themes" / slug / "theme.json").read_text(encoding="utf-8"))
        try:
            jsonschema.validate(manifest, theme_schema)
        except jsonschema.ValidationError as e:
            err(f"{slug}: theme.json 格式不对：{e.message}")
        for k in ("name", "author", "version", "packageDigest", "contentDigest", "signature", "license"):
            if manifest.get(k) != t.get(k):
                err(f"{slug}: {k} 与 theme.json 不一致")
        zip_path = pack.package_path(slug, manifest)
        if t["package"]["path"] != zip_path.relative_to(ROOT).as_posix() or not zip_path.is_file():
            err(f"{slug}: 包路径与 theme.json 的版本不符")
            continue
        data = zip_path.read_bytes()
        if len(data) != t["package"]["size"] or hashlib.sha256(data).hexdigest() != t["package"]["sha256"]:
            err(f"{slug}: 包与 catalog.json 不一致，先跑 scripts/build_catalog.py")
        with tempfile.TemporaryDirectory() as tmp:
            a0, files = pack.read_package(zip_path)
            again = Path(tmp) / zip_path.name
            pack.write_package(a0, files, manifest, again)
            if again.read_bytes() != data:
                err(f"{slug}: 包没有规范化，先跑 scripts/pack.py {slug}")
        with zipfile.ZipFile(zip_path) as z:
            names = set(z.namelist())
            a = json.loads(z.read("appearance.json"))
        refs = {v for k, v in a.items() if isinstance(v, str) and (k.endswith("Image") or k.endswith("Source")) and v}
        for f in ("framePieces", "framePieceSources"):
            refs |= {v for v in (a.get(f) or {}).values() if v}
        expect_names = {"appearance.json"} | {"skins/" + r for r in refs} | {n for n in files if n.startswith(pack.SCENES)}
        if t.get("signature"):
            expect_names.add(pack.SIG_FILE)
        if names != expect_names:
            err(f"{slug}: 包内文件与引用不符：{sorted(names)}")
        expect = {k: v for k, v in a.items() if k not in ("suzuThemeVersion", "author", "suzuThemeSignature")}
        if t.get("appearance") != expect:
            err(f"{slug}: catalog.json 的 appearance 与包内不一致")
        if a.get("suzuThemeVersion") != 1 or a.get("author") != t["author"] or "suzuThemeSignature" in a:
            err(f"{slug}: 包内 suzuThemeVersion 或 author 不对，或仍按旧格式把签名写在 appearance.json 里")
        digest = pack.digest_of(zip_path)
        if t.get("packageDigest") and t["packageDigest"] != digest:
            err(f"{slug}: packageDigest 与包的实际内容不符（实际 {digest}）")
        if t.get("signature"):
            if not t.get("packageDigest"):
                err(f"{slug}: 有签名就必须写 packageDigest")
            with zipfile.ZipFile(zip_path) as z:
                if z.read(pack.SIG_FILE).decode("ascii").strip() != t["signature"]:
                    err(f"{slug}: 包内 signature.txt 与 theme.json 不一致")
            try:
                pub.verify(base64.b64decode(t["signature"]), digest.encode())
            except (InvalidSignature, ValueError):
                err(f"{slug}: 签名验不过")
        for role, rel in t["previews"].items():
            if not (ROOT / rel).is_file():
                err(f"{slug}: 缺预览 {rel}")
        if not t["previews"]:
            err(f"{slug}: 没有预览图")
    if errors:
        sys.exit(f"{len(errors)} 项未通过")
    signed = sum(1 for t in catalog["themes"] if t.get("signature"))
    print(f"通过：{len(catalog['themes'])} 个外观，其中官方签名 {signed} 个")


if __name__ == "__main__":
    main()
