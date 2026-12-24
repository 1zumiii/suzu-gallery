#!/usr/bin/env python3
"""生成 catalog.json（和预览图）。仓库本身就是画廊站点，客户端按索引地址拼出包和预览的地址。

  python3 scripts/build_catalog.py              按 themes/ 更新 catalog.json（体积与 sha256）
  python3 scripts/build_catalog.py --previews   另外用 sips 重新生成 previews/（只能在 macOS 上运行）
"""
import argparse
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

import pack

ROOT = pack.ROOT
PUBLIC_KEY = "5IdJBExt2HtCR6Ua21qovgh4j5sNs4YjdrxnnbhMz30="
PREVIEW_MAX = 480
# 预览与 App 画廊卡片一致：背景、挂件、顶边各取第一帧
PREVIEW_ROLES = [("background", "backgroundImage", None), ("widget", "widgetImage", None), ("frameTop", None, "top")]


def preview_sources(appearance):
    """预览用的包内图片：{角色: skins/ 下的文件名}"""
    if not appearance.get("decorationsEnabled"):
        return {}
    out = {}
    for role, key, piece in PREVIEW_ROLES:
        name = appearance.get(key, "") if key else (appearance.get("framePieces") or {}).get(piece, "")
        if name:
            out[role] = name
    return out


def is_animated_image(data):
    """APNG 带 acTL 块且帧数大于 1；GIF 有多个图形控制扩展；WebP 带 ANIM 块"""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        i = data.find(b"acTL", 8, data.find(b"IDAT"))
        return i > 0 and int.from_bytes(data[i + 4:i + 8], "big") > 1
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return data.count(b"\x21\xf9\x04") > 1
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return b"ANIM" in data[:4096]
    return False


def is_animated(z, a):
    """与 App 的 ThemeMotion.isAnimated 一致：背景滚动，或背景、挂件、边框图片是动图"""
    if not a.get("decorationsEnabled"):
        return False
    if a.get("backgroundScroll") and a.get("backgroundImage"):
        return True
    names = [a.get("backgroundImage"), a.get("widgetImage"), a.get("frameImage")]
    names += list((a.get("framePieces") or {}).values())
    return any(n and is_animated_image(z.read("skins/" + n)) for n in names)


def make_previews(slug, zip_path):
    target = ROOT / "previews" / slug
    target.mkdir(parents=True, exist_ok=True)
    for old in target.iterdir():
        if old.name != "scene.png":   # 场景外观的效果图由渲染引擎出，这里生成不了，留着
            old.unlink()
    with zipfile.ZipFile(zip_path) as z, tempfile.TemporaryDirectory(dir=ROOT / "tmp") as tmp:
        a = json.loads(z.read("appearance.json"))
        for role, name in preview_sources(a).items():
            src = Path(tmp) / name
            src.write_bytes(z.read("skins/" + name))
            subprocess.run(["sips", "-s", "format", "png", "-Z", str(PREVIEW_MAX), str(src),
                            "--out", str(target / f"{role}.png")], check=True, capture_output=True)


def build(previews=False):
    themes = []
    for slug in pack.all_slugs():
        manifest = pack.manifest(slug)
        zip_path = pack.package_path(slug, manifest)
        if previews:
            (ROOT / "tmp").mkdir(exist_ok=True)
            make_previews(slug, zip_path)
        data = zip_path.read_bytes()
        with zipfile.ZipFile(zip_path) as z:
            appearance = json.loads(z.read("appearance.json"))
            animated = is_animated(z, appearance)
        for k in ("suzuThemeVersion", "author", "suzuThemeSignature"):
            appearance.pop(k, None)
        prev = {p.stem: f"previews/{slug}/{p.name}" for p in sorted((ROOT / "previews" / slug).glob("*.png"))}
        themes.append({
            "id": slug,
            "name": manifest["name"],
            "author": manifest["author"],
            "version": manifest["version"],
            "minAppVersion": manifest["minAppVersion"],
            "tags": manifest.get("tags", []),
            "description": manifest.get("description", ""),
            "package": {"path": zip_path.relative_to(ROOT).as_posix(), "size": len(data),
                        "sha256": hashlib.sha256(data).hexdigest()},
            "previews": prev,
            "animated": animated,
            "appearance": appearance,
        })
        for k in ("publishedAt", "packageDigest", "contentDigest", "signature", "license"):
            if manifest.get(k):
                themes[-1][k] = manifest[k]
    catalog = {"schemaVersion": 1, "publicKey": PUBLIC_KEY, "themes": themes,
               "widgets": [], "backgrounds": [], "borders": []}
    (ROOT / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return catalog



if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--previews", action="store_true")
    a = ap.parse_args()
    c = build(a.previews)
    for t in c["themes"]:
        print(f"{t['id']:16} {t['package']['size']:>10}  {t['package']['sha256'][:16]}")
