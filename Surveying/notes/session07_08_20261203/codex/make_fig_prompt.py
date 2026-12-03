#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Codex（GPT-6.2 Astra）に図を描かせる依頼書を、仕様 JSON から作る。

使い方（Surveying/ で）:
  python notes/session07_08_20261203/codex/make_fig_prompt.py 02 07-02-fig 07-03-fig ...
  python notes/session07_08_20261203/codex/make_fig_prompt.py 07 --illust 07-01-fig 07-22-fig ...

第 1 引数は便の番号。job<番号>_prompt.md を同じフォルダに書く。
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DECKS = {
    "07": "materials/slides/第07回_水準測量I",
    "08": "materials/slides/第08回_水準測量IIと間接水準測量",
}
BOX = {
    "wide": "12.1×4.9", "side": "7.4×4.9", "half": "5.6×4.9", "col2": "5.7×2.8",
    "col3": "3.7×2.4", "cover": "6.4×7.5", "door": "5.0×5.0",
}
PX = {"cover": "1280×1500", "door": "1500×1500"}


def find_figures(obj, out):
    if isinstance(obj, dict):
        if "id" in obj and "box" in obj and "brief" in obj:
            out.append(obj)
        for v in obj.values():
            find_figures(v, out)
    elif isinstance(obj, list):
        for v in obj:
            find_figures(v, out)


def load():
    table = {}
    for key, deck in DECKS.items():
        for p in sorted((ROOT / deck / "spec/slides").glob("*.json")):
            s = json.loads(p.read_text(encoding="utf-8"))
            figs = []
            find_figures({k: v for k, v in s.items() if k != "id"}, figs)
            for f in figs:
                table[f["id"]] = (deck, s, f)
    return table


def face(s):
    """図のとなりに何が書かれるか（式・凡例・箇条書き）を短く写す。"""
    out = []
    for k in ("lead", "subtitle"):
        if s.get(k):
            out.append(f"- {k}: {s[k]}")
    big = s.get("big")
    if isinstance(big, dict):
        out.append(f"- 大きな数字: {big.get('value', '')} {big.get('unit', '')}（{big.get('caption', '')}）")
    elif big:
        out.append(f"- 大きな数字: {big}")
    for b in s.get("bullets", []):
        out.append(f"- 箇条: {b}")
    for f in s.get("formulas", []):
        out.append(f"- 式: `{f['tex']}`")
    for g in s.get("legend", []):
        out.append(f"- 凡例: `{g.get('tex', '')}` … {g.get('text', '')}")
    for c in s.get("compare", []):
        items = "／".join(c.get("items", []))
        out.append(f"- 列「{c.get('head', '')}」（色 {c.get('color', '')}）: {items}")
    return "\n".join(out)


COMMON = """あなたは大学の測量学講義スライドの「図」を描く担当です。作業ディレクトリは `Surveying/`。
前の便で作った作図ライブラリ `scripts/deck_v2/figlib.py` と、見本 3 図のスクリプト `scripts/deck_v2/figures/fig_leveling_examples.py`、
その出力（`07-13-fig.png`、`07-23-fig.png`、`08-43-fig.png`）を最初に見てください。今回の図は、この見本と同じ部品・同じ色・同じ線の太さ・同じ書体で描きます。
色と図の決まりは `materials/slides/_guidelines/slide_guidelines_v2.md` の 4 章と 5 章（必ず読む）。

## 描きかたの決まり

- 図 1 枚 = 関数 1 つ。この便の図は `scripts/deck_v2/figures/fig_job{job}.py` 1 本にまとめ、`python scripts/deck_v2/figures/fig_job{job}.py` で全部描き直せるようにする（引数に図 ID を渡すとその図だけ描く）。
- 保存先は `<デッキ>/assets/figures/<図ID>.png`。寸法は枠（box）のインチそのまま、200 dpi、白背景（`figlib.new_figure` と `figlib.save` を使う。`bbox_inches="tight"` は使わない）。
- 図の中の文字は 18 pt 以上（基本 20 pt）。書体は BIZ UDPGothic（figlib の JP_FONT）。点名・略号・数値と単位は立体のゴシック、量の記号（H_A、ΔH、α など）だけ mathtext の斜体で、添え字は下付きにする。数値と単位の間は細い空き。
- 図に入れる文字は、仕様の `labels` にあるものだけ。題名・説明文・出典・番号は図に入れない（スライドの側に書いてある）。
- 色の意味を守る: 青 = 既知の側（既知点・後視・器械高 i）、橙 = 求める側（求点・前視・目標高 t）、緑 = 水平な基準（視準線は緑の破線、器高、標高 0 m の面）、赤紫 = 誤差と補正（傾いた視準線は赤紫の実線）、どちらでもない寸法と線は黒、補助線は灰、地面は茶の線＋淡い茶の塗り。
  大気で曲がった実際の視線は黒の実線。第8回 5 節（08-41 以降）だけは 楕円体と h = 青、ジオイドと N = 橙、標高 H = 緑、地表の点 P = 黒の丸、海 = 淡い水色。
- 同じ場面の図（仕様の brief に「○○-fig と同じ場面」とあるもの、同じ節の続きの図）は、点の位置・縦の誇張・部品の大きさを変えない。違いはその枚で足す要素だけにする。
- 文字と線、文字と文字が重ならないこと。寸法線の数値は線のすぐ横に置き、どの寸法の数値か迷わないこと。枠の外にはみ出さないこと。
- `figlib.py` は書き換えない（別の担当が同時に使っている）。部品が足りなければ、この便の `scripts/deck_v2/figures/parts_job{job}.py` に関数を書いて使う。`scripts/deck_v2/figures/` に前の便の `parts_job*.py` があり、同じ部品があれば、それを import して使う（同じ部品を二重に作らない）。
- 描いた PNG を 1 枚ずつ自分で開いて見て、重なり・はみ出し・小さすぎる文字・色の取り違えを直してから次へ進む。

## 守ること

- 変更・作成してよいのは `scripts/deck_v2/figures/` の中のこの便のファイル（`fig_job{job}.py`、`parts_job{job}.py`）と、この便の図の PNG だけ。ほかの便のスクリプトと PNG は読むだけ。仕様 JSON（spec/）、指針、構成案、`assets/formulas/` は読むだけで変えない。
- このリポジトリは公開です。個人名・ユーザー名・ホームディレクトリの絶対経路を、スクリプトや出力に書かない。
- git の commit / push はしない。PowerPoint は操作しない。
- メモリが少ない機械です（空き 2 GB 前後）。重い処理を同時に走らせない。一時ファイルは最後に消す。

## 報告

最後に、描いた図の ID の一覧、自分で見て直した点、仕様どおりに描けなかった点（あれば理由）を、日本語で簡潔に報告してください。
"""

ILLUST = """あなたは大学の測量学講義スライドの「絵」を描く担当です。作業ディレクトリは `Surveying/`。
内蔵の画像生成の機能で、下の {n} 枚の絵を 1 枚ずつ生成して保存してください（matplotlib の図ではなく、絵）。

## 絵の決まり

- 画風は {n} 枚とも同じ: 平らな塗りとやさしい線の、明るく穏やかな絵。写真調・3D 調・劇画調にしない。
- 色は次の配色を基調にする: 空と水は淡い青、草地は落ち着いた緑、地面は淡い茶（#EFE7DD〜#8D6E63）、器械と人物の服は濃い灰と青（#0B5FA5）、差し色に橙（#D9480F）。背景は白に近い明るさで、スライド（白地）に置いて浮かないこと。
- **文字・数字・記号・ロゴを絵の中に入れない**（看板や画面も無地にする）。
- 人物を描くときは、顔を細かく描かない（遠景、後ろ姿、簡単な形）。特定の人物・会社・製品に見えるものは描かない。
- 測量の道具は形を正しく: レベル（水準儀）は三脚の上の水平な小さい望遠鏡。標尺は人が鉛直に持つ、目盛の入った細長い板（高さ 3 m ほど）。トータルステーションは三脚の上の箱型の器械。
- 保存先は `<デッキ>/assets/figures/<図ID>.png`。縦横比は枠に合わせる（cover = 6.4:7.5 の縦長、目安 {cover}px。door = 1:1、目安 {door}px）。生成した画像が違う比率なら、主題が切れないように中央で切り抜いてこの比率にする（Python の Pillow を使ってよい）。1 枚 3 MB 以下の PNG にする。
- 生成に使った指示文（プロンプト）を `<デッキ>/assets/figures/生成プロンプト.md` に、図 ID ごとに追記する。
- 出来た絵を自分で開いて見て、文字や数字が紛れ込んでいないこと、道具の形がおかしくないこと、{n} 枚の画風がそろっていることを確かめ、だめなら生成し直す。

## 守ること

- 変更・作成してよいのは、両デッキの `assets/figures/` の下だけ。
- このリポジトリは公開です。個人名・ユーザー名・ホームディレクトリの絶対経路を出力に書かない。
- git の commit / push はしない。PowerPoint は操作しない。
- メモリが少ない機械です。1 枚ずつ順に作る。一時ファイルは最後に消す。

## 報告

最後に、保存したファイルと画素寸法の一覧、作り直した枚とその理由、残っている問題を、日本語で簡潔に報告してください。
"""


def main():
    args = sys.argv[1:]
    job = args.pop(0)
    illust = "--illust" in args
    ids = [a for a in args if not a.startswith("--")]
    table = load()
    if illust:
        head = f"# Codex 依頼 {int(job)}: 表紙と扉の絵 {len(ids)} 枚（画像生成）\n\n"
        body = ILLUST.format(n=len(ids), cover=PX["cover"], door=PX["door"])
    else:
        head = f"# Codex 依頼 {int(job)}: 図 {len(ids)} 枚（第7回・第8回 水準測量スライド）\n\n"
        body = COMMON.replace("{job}", job)
    parts = [head, body.split("## 描きかたの決まり")[0] if not illust else body.split("## 絵の決まり")[0]]
    parts.append(f"## 描くもの（{len(ids)} 枚）\n")
    for fid in ids:
        deck, s, f = table[fid]
        parts.append(f"### `{fid}` — 枠 {f['box']}（{BOX[f['box']]} インチ）")
        parts.append(f"- デッキ: `{deck}`　スライド `{s['id']}`（{s['layout']}）「{s['title']}」")
        parts.append(f"- 描く内容: {f['brief']}")
        if f.get("labels"):
            parts.append("- 図に入れる文字（labels）: " + " ／ ".join(f["labels"]))
        if not illust:
            fc = face(s)
            if fc:
                parts.append("- この枚で図のとなりに書かれること（図には入れない。記号と数値を合わせるための参考）:\n"
                             + "\n".join("  " + ln for ln in fc.splitlines()))
        parts.append("")
    marker = "## 絵の決まり" if illust else "## 描きかたの決まり"
    parts.append(marker + body.split(marker)[1])
    out = HERE / f"job{job}_prompt.md"
    out.write_text("\n".join(parts), encoding="utf-8")
    print(out.name, len(ids), "figures", out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
