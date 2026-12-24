# 第11回 — 原文の照合係への依頼（共通）

調査係（F01〜F36）の多くが、PDF の本文を読めずに「未確認」としました。あなたは、**指定された 1 つの照合項目**について、PDF を自分で取ってきて本文を読み、値と条番号を原文で確かめます。

## PDF の読み方（WebFetch で読めないときはこの方法）

```bash
mkdir -p "C:/Users/USER/AppData/Local/Temp/claude/s11_verify/<ID>" && cd "C:/Users/USER/AppData/Local/Temp/claude/s11_verify/<ID>" && curl -L -s -o doc.pdf "<URL>" && python -I -c "import fitz,sys;d=fitz.open('doc.pdf');print(len(d));open('doc.txt','w',encoding='utf-8').write('\n'.join(f'=====p{i+1}=====\n'+p.get_text() for i,p in enumerate(d)))"
```

そのあと Grep / Read で `doc.txt` を探して読む（全部を一度に読まない。条番号や語で探す）。
取ってきた PDF とテキストは上の一時フォルダに置いたままにし、リポジトリには置かない。

## 書くもの

`C:\Users\USER\Documents\Workplace\MISC\Lecture\Surveying\notes\session11_20261224\research\<ID>.md` の 1 ファイルだけ（60 行以内）。

```
# <ID> <照合した文書>（版・日付・URL）
## 原文で確かめた値（条番号・ページつき）
- 
## 調査係の報告と食い違った点
- （どのファイルの、どの値が、原文ではどうだったか。無ければ「なし」）
## 原文でも確かめられなかった点
- 
```

## 守ること

- 原文を読んだ値だけを「確かめた」と書く。検索の要約や記憶は「未確認」と書く。
- 短い語句のほかは写さない（条文の丸写しをしない）。数値・条番号・ページを書く。
- 個人名は書かない。日本語で書く。
- 最後の返答は 2〜3 行（書いたファイル名と、食い違いの有無）。
