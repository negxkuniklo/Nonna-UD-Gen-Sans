# Nonna UD Gen Sans

**Gen Interface JP**（Regular / Bold）をベースに、視認性・判読性を高めるユニバーサルデザイン（UD）改変とエスペラント文字の視認性強化を行った日本語＋エスペラント対応フォントです（旧称：`UD Nonna Sans JPEO`）。

![Nonna UD Gen Sans Preview](./preview.png)

## 特徴（主なUD改変内容）

1. **濁点・半濁点の拡大と分離**
   - 平仮名・片仮名の全58文字（`が`〜`ぽ`, `ゔ`, `ゞ`, `ガ`〜`ポ`, `ヴ`, `ヷ`〜`ヺ`, `ヾ`）および縦書き用グリフ（`vert`/`vrt2`）、単独・結合・半角の濁点・半濁点（`゛゜゙゚ﾞﾟ`）を対象に、文字本体から右上方向へ少し離して拡大しました。
   - 特に Bold ウェイトで潰れやすい半濁点（`゜`）の内側の白抜きを大きく開き、`ば` と `ぱ`、`ボ` と `ポ` などが小サイズでも一目で判別できるようにしています。
   - 拡大に伴う右側の余白不足を防ぐため、必要に応じて文字幅（advance width）を微調整し、隣接文字との衝突を防いでいます。
2. **`I`・`l`・`1` の判別性向上と小文字アセンダー・フックの強化**
   - Inter 由来の組み込み異体字（`cv08` 上下セリフ付き `I`、`cv05` 下部カール付き `l`、およびアクセント付き派生文字群）をデフォルト化しました。
   - プロポーショナル数字の `1` にも等幅数字（`one.tf`）や全角 `１` と調和する下部ベースセリフを追加し、`I / l / 1 / |` の誤読を徹底的に防止しています。
   - 小文字アセンダー（`h`, `b`, `d`, `k`, `l` および派生アクセント文字）をキャップハイトより高く伸ばし、`h` と `n`、`I` と `l` の視覚差を明確にしました（`ĥ` を含むすべての文字を `usWinAscent` 内に収めています）。
   - `l` のしっぽ、`j`・`ĵ` のしっぽ（左方向フック）、および `f` の上カーブを大きく開放し、特に Bold や小サイズでの視認性を大幅に高めています。
3. **`3`, `6`, `9`, `C` などの隙間（アパーチャ）の拡大**
   - `6`・`9` は Inter 由来の開放型（`cv03` / `cv04`）をデフォルト化し、`8` や `0` との誤読を防止しました。
   - `3`, `C`, `c`, `G`, `e`, `5`, `s`, `S` および全角 `３`, `６`, `９`, `Ｃ` の曲線の先端を滑らかに切り詰めて開口部を広げています。
4. **`Q` の棒（テール）の拡大**
   - `Q` の斜め棒を元の角度に沿って外側・内側へ綺麗に延長し、`O` との誤読を防止しました。
5. **`0`（ゼロ）への斜線追加**
   - 半角 `0` は Inter 由来の斜線付きゼロ（`zero` feature、等幅数字・上付き・下付き・丸囲み含む）をデフォルト化し、全角 `０`（U+FF10）にもウェイトに合わせた斜線を追加しました。
6. **エスペラントの帽子付き文字（`Ĉ ĉ Ĝ ĝ Ĥ ĥ Ĵ ĵ Ŝ ŝ Ŭ ŭ`）の帽子を拡大**
   - エスペラント12文字専用の拡大サーカムフレックス・ブレーヴェを作成・適用しました（ベトナム語など他言語の複合アクセントには影響しません）。すべてのグリフは既存の `usWinAscent`（1984）内に収まるよう配置しており、行間や上端のクリッピングを発生させません。

---

## 同梱ファイル

| ファイル名 | 用途 |
| --- | --- |
| `dist/NonnaUDGenSans-Regular.ttf` | デスクトップ・Word・文書埋め込み用（Regular） |
| `dist/NonnaUDGenSans-Bold.ttf` | デスクトップ・Word・文書埋め込み用（Bold） |
| `dist/NonnaUDGenSans-Regular.woff2` | Webフォント用（Regular） |
| `dist/NonnaUDGenSans-Bold.woff2` | Webフォント用（Bold） |
| `NonnaUDGenSans.css` | `@font-face` 読み込み用CSS（Regular / Bold） |
| `build_ud_font.py` | 再現用ビルドスクリプト |
| `OFL.txt` | SIL Open Font License 1.1 ライセンス全文 |
| `FONTLOG.txt` | 改変履歴・クレジット情報 |
| `preview.png` | 改変前後の比較プレビュー画像 |

ダウンロードは [Releases ページ](https://github.com/Negxkuniklo/Nonna-UD-Gen-Sans/releases) から行えます。

---

## Web での使い方（jsDelivr CDN）

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/Negxkuniklo/Nonna-UD-Gen-Sans@v2.1.0/NonnaUDGenSans.css">
```

```css
body {
  font-family: "Nonna UD Gen Sans", sans-serif;
}
```

---

## 再ビルド方法

`uv` を用いて再現可能です（元フォントパスは `build_ud_font.py` の `SRC_DIR` で指定）：

```powershell
uv run --python 3.12 --with fonttools --with skia-pathops --with brotli python build_ud_font.py
```

---

## ライセンス・謝辞

本フォントは **[SIL Open Font License, Version 1.1 (OFL-1.1)](./OFL.txt)** に基づき公開・利用できます（商用利用・Webサイトでの利用・再配布・改変可／フォント単体での販売不可）。

- **Derivative Base**: **Gen Interface JP** by Yamato Iizuka
- **Source Han Sans / Noto Sans JP**: `(c) 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'.`
- **Inter**: `Copyright 2016 The Inter Project Authors`
- 元の著作権表記・商標表記・Reserved Font Name (`'Source'`) を保持し、Reserved Font Name を含まない新しいフォント名 **`Nonna UD Gen Sans`** を使用しています。
