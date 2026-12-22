#!/usr/bin/env python3
"""规范化外观包：读 App 导出的 ZIP，重写成仓库里的标准包 themes/<id>/<id>-<version>.zip。

标准包与 Mac ThemeArchive.export 同格式：appearance.json（suzuThemeVersion: 1，写入 author）
加 skins/ 下按角色命名、且被引用到的图片；用了场景的，另有 scenes/ 下的场景和它用到的模型，内容和文件名原样保留；官方外观另有 signature.txt（签名，不计入指纹）。按固定顺序、固定时间戳、不压缩写入，
同样的内容得到逐字节相同的包，对已规范化的包再跑一次结果不变，sha256 才可复查。

用法：
  python3 scripts/pack.py <id> <App 导出的.zip>   导入新包（或替换为新版本）
  python3 scripts/pack.py [id ...]                 按 theme.json 重写现有包（改了作者、签名或版本后用）
  python3 scripts/pack.py --digest [id ...]        打印外观包指纹（签名用）
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
LIMIT = 64 * 1024 * 1024
# 图片字段与角色名，与 ThemeArchive.remap 一致
ROLES = [
    ("backgroundImage", "01-background"),
    ("backgroundSource", "01-background-original"),
    ("widgetImage", "02-widget"),
    ("widgetSource", "02-widget-original"),
    ("frameImage", "03-frame"),
    ("frameSource", "03-frame-original"),
]
PIECES = {"topLeft", "top", "topRight", "left", "right", "bottomLeft", "bottom", "bottomRight"}


SIG_FILE = "signature.txt"
SCENES = "scenes/"
DIGEST_VERSION = "suzu-theme-sig-v1"


def package_digest(appearance_bytes, files):
    """外观包指纹，三端共用：每行“包内路径 空格 SHA-256”，文件为 appearance.json、引用的 skins/ 图片和 scenes/ 下的场景与模型，
    按路径排序，首行 suzu-theme-sig-v1，各行以换行结尾，对整段 UTF-8 文本取 SHA-256。签名文件不计入"""
    entries = {"appearance.json": appearance_bytes}
    entries.update({n if n.startswith(SCENES) else "skins/" + n: d for n, d in files.items()})
    text = DIGEST_VERSION + "\n" + "".join(f"{p} {hashlib.sha256(entries[p]).hexdigest()}\n" for p in sorted(entries))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest_of(path):
    with zipfile.ZipFile(path) as z:
        raw = z.read("appearance.json")
    _, files = read_package(path)
    return package_digest(raw, files)


def manifest(slug):
    return json.loads((ROOT / "themes" / slug / "theme.json").read_text(encoding="utf-8"))


def package_path(slug, m=None):
    m = m or manifest(slug)
    return ROOT / "themes" / slug / f"{slug}-{m['version']}.zip"


def read_package(path):
    """返回 (appearance 对象, {包内图片名: bytes})。场景和模型的键是完整的包内路径 scenes/…"""
    with zipfile.ZipFile(path) as z:
        a = json.loads(z.read("appearance.json"))
        if a.get("suzuThemeVersion") != 1:
            raise SystemExit(f"{path}: 不是 Suzu 外观包")
        names = set(z.namelist())

        def get(name):
            if not name:
                return None
            if "/" in name or name.startswith(".") or ".." in name or "skins/" + name not in names:
                raise SystemExit(f"{path}: 缺图片或文件名不合法：{name}")
            return z.read("skins/" + name)

        files = {}
        for key, _ in ROLES:
            if a.get(key):
                files[a[key]] = get(a[key])
        for field in ("framePieces", "framePieceSources"):
            for k, v in (a.get(field) or {}).items():
                if k not in PIECES:
                    raise SystemExit(f"{path}: 未知分块 {k}")
                if v:
                    files[v] = get(v)
        if a.get("sceneTheme"):
            def scene_file(name):
                if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", name) or ".." in name or SCENES + name not in names:
                    raise SystemExit(f"{path}: 缺场景文件或文件名不合法：{name}")
                files[SCENES + name] = z.read(SCENES + name)
                return files[SCENES + name]
            scene = json.loads(scene_file(a["sceneTheme"] + ".json"))
            for model in scene.get("models") or []:
                scene_file(model["file"])
    return a, files


def write_package(a, files, m, out):
    a = dict(a)
    a.pop("otherBasicStyle", None)
    a.pop("suzuThemeSignature", None)   # 旧格式把签名写在 appearance.json 里，现在单独放 signature.txt
    renamed = {}

    def role_name(name, role):
        target = role + Path(name).suffix.lower()
        renamed[target] = files[name]
        return target

    for key, role in ROLES:
        if a.get(key):
            a[key] = role_name(a[key], role)
    for field, suffix in (("framePieces", ""), ("framePieceSources", "-original")):
        if field in a:
            a[field] = {k: role_name(v, f"03-{k}{suffix}") if v else v for k, v in sorted(a[field].items())}
    a["suzuThemeVersion"] = 1
    a["author"] = m["author"]
    tmp = out.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as z:
        def put(name, data):
            info = zipfile.ZipInfo(name, FIXED_TIME)
            info.compress_type = zipfile.ZIP_STORED   # 不压缩：图片本身已压缩，且不同 zlib 版本的输出不同
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
        put("appearance.json", json.dumps(a, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8"))
        for name in sorted(renamed):
            put("skins/" + name, renamed[name])
        for name in sorted(n for n in files if n.startswith(SCENES)):
            put(name, files[name])
        if m.get("signature"):
            put(SIG_FILE, m["signature"].encode("ascii") + b"\n")
    if tmp.stat().st_size > LIMIT:
        tmp.unlink()
        raise SystemExit(f"{out.name}: 超过 64 MiB")
    tmp.replace(out)
    return a


def normalize(slug, source=None):
    m = manifest(slug)
    out = package_path(slug, m)
    src = Path(source) if source else out
    a, files = read_package(src)
    write_package(a, files, m, out)
    for old in out.parent.glob("*.zip"):
        if old != out:
            old.unlink()
    return out


def all_slugs():
    return sorted(p.name for p in (ROOT / "themes").iterdir() if (p / "theme.json").is_file())


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--digest"]:
        for slug in args[1:] or all_slugs():
            print(slug, digest_of(package_path(slug)))
    elif len(args) == 2 and args[1].endswith(".zip"):
        print(normalize(args[0], args[1]).relative_to(ROOT))
    else:
        for slug in args or all_slugs():
            print(normalize(slug).relative_to(ROOT))
