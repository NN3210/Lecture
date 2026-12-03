#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公開（commit・共有）する前に、ファイルに利用者名などが残っていないかを調べる。中身は表示しない。

    python scan_private.py <調べるファイルやディレクトリ> [...]
    python scan_private.py --needle 名前A --needle 名前B --max-mb 50 <path> [...]

調べること:
- 探す文字列（既定は OS の利用者名。--needle で足せる）が、ファイルの中身（UTF-8・UTF-16、日本語は cp932 も）と
  pptx / docx / xlsx の中の各ファイルに残っていないか。ホームディレクトリの絶対経路の消し忘れが主な相手。
  探す文字列は、英数字だけなら 3 字以上、それ以外（漢字の姓など）は 2 字以上。
  --needle に短すぎるものがあれば、何も調べずに終了コード 2（探していないのに 0 件と読めないように）。
- 大きさの上限（既定 50 MB）を超えるファイル。
- Office 文書の作成者・更新者・会社名、PDF の Author などの文書情報（値の先頭 1 字と長さだけ表示）。
- 文章のファイルにあるメールアドレスらしい文字列（件数だけ表示）。

探す文字列が見つかるか、上限を超えるファイルがあれば終了コード 1。文書情報とメールアドレスは人が見て決める。
"""
import argparse
import getpass
import os
import re
import sys
import zipfile
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", "_fontcache", "node_modules", ".venv"}
OFFICE = {".pptx", ".docx", ".xlsx"}
TEXT = {".md", ".txt", ".py", ".js", ".mjs", ".ts", ".json", ".yaml", ".yml", ".ps1", ".sh", ".html", ".css",
        ".csv", ".tsv", ".tex", ".xml", ".toml", ".ini", ".cfg", ".log", ".r"}
META_TAGS = ("dc:creator", "cp:lastModifiedBy", "Company", "Manager")
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
EMAIL_OK = (b"noreply@", b"@example.")


def long_enough(word):
    """短すぎる文字列は偶然の一致が多いので探さない。英数字だけなら 3 字以上、それ以外（漢字の姓など）は 2 字以上。"""
    return len(word) >= (3 if word.isascii() else 2)


def variants(needle):
    low = needle.lower()
    encodings = ["utf-8", "utf-16-le", "utf-16-be"]
    if not low.isascii():
        encodings.append("cp932")  # 日本語 Windows の CSV・テキスト
    out = []
    for enc in encodings:
        try:
            # 中身の側は bytes.lower() をかけて比べる。UTF-16 や cp932 では漢字のバイトに A〜Z が含まれるので、
            # 探す側にも同じ変換をかけておかないと一致しない（例: 「中」の UTF-16 は 2D 4E）。
            out.append(low.encode(enc).lower())
        except UnicodeEncodeError:
            pass
    return list(dict.fromkeys(out))


def count(data, needles):
    low = data.lower()
    return sum(low.count(v) for vs in needles for v in vs)


def emails(data):
    return sum(1 for m in EMAIL.finditer(data) if not any(ok in m.group(0).lower() for ok in EMAIL_OK))


def walk(paths):
    for p in map(Path, paths):
        if p.is_file():
            yield p
        elif p.is_dir():
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                for f in sorted(files):
                    yield Path(root) / f


SHOW_META = False


def head(value):
    """文書情報の値。既定は先頭 1 字だけ（名前を画面に出さない）。--show-meta で全部出す。"""
    if SHOW_META:
        return value
    return (value[:1] + "…") if value else ""


def pdf_text(raw):
    """PDF の文字列（先頭が FE FF なら UTF-16）を読める形にする。"""
    if raw.startswith(b"\xfe\xff"):
        return raw[2:].decode("utf-16-be", "replace")
    return raw.decode("latin-1")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="公開前に、利用者名・大きすぎるファイル・文書情報を調べる")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--needle", action="append", default=[], help="探す文字列（何度でも）。既定に足される")
    ap.add_argument("--no-user", action="store_true", help="OS の利用者名を既定の探す文字列にしない")
    ap.add_argument("--max-mb", type=float, default=50.0)
    ap.add_argument("--show-meta", action="store_true", help="文書情報の値を先頭 1 字でなく全部表示する")
    a = ap.parse_args()
    global SHOW_META
    SHOW_META = a.show_meta
    given = list(dict.fromkeys(a.needle))
    short = [w for w in given if not long_enough(w)]
    if short:
        # 探していないのに「0 件」と読める結果を出さない。名前は画面に出さず、数だけ伝える。
        print(f"短すぎて探せない文字列が {len(short)} 個ある（英数字だけなら 3 字以上、それ以外は 2 字以上）。"
              "外すか、長くして渡す。何も調べていない")
        return 2
    words = list(given)
    if not a.no_user:
        user = getpass.getuser()
        if long_enough(user):
            words.append(user)
        else:
            print("OS の利用者名は短すぎるので探していない（経路の形で --needle に渡す）")
    words = list(dict.fromkeys(words))
    if not words:
        print("探す文字列が無い（--needle で渡す）")
        return 2
    needles = [variants(w) for w in words]

    def mask(text):
        for w in words:
            text = re.sub(re.escape(w), "USER", text, flags=re.I)
        return text

    n_files, big, found, meta, mails = 0, [], [], [], []
    limit = a.max_mb * 1024 * 1024
    for f in walk(a.paths):
        n_files += 1
        size = f.stat().st_size
        if size > limit:
            big.append((mask(str(f)), round(size / 1024 / 1024, 1)))
            continue  # 中身は読まない（上限を超えた時点で公開しない）
        data = f.read_bytes()
        c = count(data, needles)
        if c:
            found.append((mask(str(f)), c, ""))
        ext = f.suffix.lower()
        if ext in TEXT:
            n = emails(data)
            if n:
                mails.append((mask(str(f)), n))
        if ext in OFFICE:
            try:
                with zipfile.ZipFile(f) as z:
                    for name in z.namelist():
                        d = z.read(name)
                        c = count(d, needles)
                        if c:
                            found.append((mask(str(f)), c, name))
                        if name in ("docProps/core.xml", "docProps/app.xml"):
                            t = d.decode("utf-8", "replace")
                            for tag in META_TAGS:
                                m = re.search(r"<%s>(.*?)</%s>" % (tag, tag), t)
                                if m and m.group(1):
                                    meta.append((mask(str(f)), tag, len(m.group(1)), mask(head(m.group(1)))))
            except zipfile.BadZipFile:
                meta.append((mask(str(f)), "zip として開けない", 0, ""))
        if ext == ".pdf":
            for key in (b"/Author", b"/Creator", b"/Producer"):
                for m in re.finditer(re.escape(key) + rb"\s*(\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f\s]*>)", data):
                    raw = m.group(1)[1:-1]
                    if raw:
                        text = pdf_text(raw)
                        meta.append((mask(str(f)), key.decode(), len(text), mask(head(text))))
            m = re.search(rb"<dc:creator>(.*?)</dc:creator>", data, re.S)
            if m:
                inner = re.sub(rb"<[^>]+>|\s+", b"", m.group(1)).decode("utf-8", "replace")
                if inner:
                    meta.append((mask(str(f)), "xmp dc:creator", len(inner), mask(head(inner))))

    print(f"調べたファイル: {n_files}　探した文字列: {len(words)} 個（表示は USER に置き換え）")
    print(f"{a.max_mb:g} MB を超えるファイル: {len(big)}")
    for path, mb in big:
        print(f"  BIG  {path}  {mb} MB")
    print(f"探した文字列が残っている箇所: {len(found)}")
    for path, c, inner in found:
        print(f"  HIT  {path}  {c} 件  {inner}")
    print(f"文書情報（人が見て決める）: {len(meta)}")
    for path, tag, n, h in meta:
        print(f"  META {path}  {tag}  長さ {n}  {h}")
    print(f"メールアドレスらしい文字列（人が見て決める）: {len(mails)} ファイル")
    for path, n in mails:
        print(f"  MAIL {path}  {n} 件")
    return 1 if (found or big) else 0


if __name__ == "__main__":
    sys.exit(main())
