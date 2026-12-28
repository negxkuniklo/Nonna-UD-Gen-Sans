# Nonna UD Gen Sans

**Nonna UD Gen Sans** is a Universal Design (UD) Japanese, Latin, and Esperanto sans-serif typeface (Regular & Bold) derived from **[Gen Interface JP](https://github.com/yamatoiizuka/gen-interface-jp)** (which harmonizes **Inter** and **Noto Sans JP** / **Source Han Sans**).

Designed specifically to improve legibility and prevent character misreading at small UI sizes and in bold weights, it introduces targeted typographic refinements that cannot be merged upstream into generic Noto/Inter releases.

![Nonna UD Gen Sans Preview](./documentation/preview.png)

---

## Design Highlights (Universal Design Refinements)

1. **Enlarged & Separated Kana Dakuten / Handakuten (`゛` / `゜`)**
   - All 58 voiced/semi-voiced Hiragana and Katakana pairs (`が`–`ぽ`, `ゔ`, `ゞ`, `ガ`–`ポ`, `ヴ`, `ヷ`–`ヺ`, `ヾ`), their vertical alternates (`vrt2`), and standalone/combining/halfwidth marks are enlarged and subtly offset away from the base kana.
   - Handakuten (`゜`) counters are widened significantly so pairs like `ば`/`ぱ` and `ボ`/`ポ` remain unmistakable in Bold and at small UI sizes.
   - Advance widths are gently adjusted where needed to avoid collisions with adjacent glyphs.
2. **Unmistakable `I` / `l` / `1` / `|` Disambiguation & Extended Lowercase Ascenders**
   - Activates serifed uppercase `I` (`cv08`), tailed lowercase `l` (`cv05`), and accented derivatives as default glyphs.
   - Adds a weight-matched base serif to proportional numeral `1` to harmonize with tabular `1` (`one.tf`) and fullwidth `１`.
   - Extends lowercase ascenders (`h`, `b`, `d`, `k`, `l` and accented composites) above cap height to sharpen `h`/`n` and `I`/`l` distinction.
   - Enlarges and opens the tails of `l`, `j`, `ĵ` and the upper hook curve of `f` for clarity in Bold and at small sizes.
3. **Widened Apertures (`3`, `6`, `9`, `C`, `c`, `G`, `e`, `5`, `s`, `S`)**
   - Activates open `6` and `9` (`cv03`/`cv04`) by default and cleanly trims curved terminals on `3`, `C`, `c`, `G`, `e`, `5`, `s`, `S` (and fullwidth `３`, `６`, `９`, `Ｃ`) to prevent confusion with `8`, `0`, or `o`.
4. **Extended `Q` Tail & Slashed `0` (Halfwidth & Fullwidth)**
   - Extends `Q`'s diagonal tail along its natural angle to distinguish from `O`.
   - Defaults halfwidth `0` to Inter's slashed zero (`zero` feature) and adds a matching diagonal slash to fullwidth `０` (`U+FF10`).
5. **High-Legibility Esperanto Diacritics (`Ĉ ĉ Ĝ ĝ Ĥ ĥ Ĵ ĵ Ŝ ŝ Ŭ ŭ`)**
   - Uses dedicated, enlarged circumflex and breve glyphs exclusively for the 12 Esperanto accented letters without affecting Vietnamese or other stacked-diacritic scripts, safely fitted within vertical metrics.

---

## Repository Structure

Following the [Google Fonts upstream repository structure](https://googlefonts.github.io/gf-guide/upstream.html):

| Path | Description |
| --- | --- |
| `fonts/ttf/NonnaUDGenSans-Regular.ttf` | Regular (400) TrueType binary |
| `fonts/ttf/NonnaUDGenSans-Bold.ttf` | Bold (700) TrueType binary |
| `fonts/webfonts/NonnaUDGenSans-Regular.woff2` | Regular (400) WOFF2 webfont |
| `fonts/webfonts/NonnaUDGenSans-Bold.woff2` | Bold (700) WOFF2 webfont |
| `sources/NonnaUDGenSans-Regular.ufoz` | Editable UFOZ source (Regular) |
| `sources/NonnaUDGenSans-Bold.ufoz` | Editable UFOZ source (Bold) |
| `sources/NonnaUDGenSans.designspace` | Designspace linking Regular & Bold masters |
| `sources/config.yaml` | `gftools builder` configuration |
| `sources/build.py` | Reproducible Python build script (fontTools + skia-pathops) |
| `Makefile` / `requirements.in` | Build tasks and Python dependency specification |
| `documentation/preview.png` | Before / After comparison specimen |
| `NonnaUDGenSans.css` | `@font-face` stylesheet for Web usage |
| `OFL.txt` | SIL Open Font License, Version 1.1 |
| `AUTHORS.txt` / `CONTRIBUTORS.txt` | Copyright holders and contributors |
| `FONTLOG.txt` | Detailed release history and lineage |
| `TRADEMARKS.md` | Upstream trademark attributions |

---

## Reproducible Build

Build from scratch with [`uv`](https://docs.astral.sh/uv/) (automatically fetches upstream Gen Interface JP v0.8.1 if not supplied via `--src-dir`):

```bash
uv run --python 3.12 --with fonttools --with skia-pathops --with brotli python sources/build.py
```

---

## Web Usage (jsDelivr CDN)

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/Negxkuniklo/Nonna-UD-Gen-Sans@v2.2.0/NonnaUDGenSans.css">
```

```css
body {
  font-family: "Nonna UD Gen Sans", sans-serif;
}
```

---

## 日本語概要

**Nonna UD Gen Sans**（旧称：`UD Nonna Sans JPEO`）は、**Gen Interface JP**（Regular / Bold）をベースに、視認性・判読性を高めるユニバーサルデザイン（UD）改変とエスペラント文字の視認性強化を行った日本語＋欧文＋エスペラント対応フォントです。

- **濁点・半濁点の拡大と分離**：平仮名・片仮名全58文字および縦書き用グリフ・単独/結合/半角記号の濁点・半濁点を拡大・分離し、Bold や小サイズでも `ば`/`ぱ` 等が一目で判別可能。
- **`I`・`l`・`1`・`0` の誤読防止とアセンダー強化**：上下セリフ付き `I`、下部カール強化の `l`、ベースセリフ付き `1`、斜線付き `0`（全角 `０` 含む）、小文字アセンダー（`h, b, d, k, l`）伸長、`j`/`ĵ`/`f` のカーブ開放を実施。
- **アパーチャ拡大と `Q` テール延長**：`3, 6, 9, C, c, G, e, 5, s, S`（および全角 `３, ６, ９, Ｃ`）の開口部を広げ、`Q` の棒を延長。
- **エスペラント12文字専用の大サイズ帽子**：`Ĉ ĉ Ĝ ĝ Ĥ ĥ Ĵ ĵ Ŝ ŝ Ŭ ŭ` に視認性の高い専用サーカムフレックス／ブレーヴェを適用。
- **Google Fonts 準拠化（v2.2.0）**：再現ビルド対応、GF Latin Core 100% カバー（`U+030B` 追加）、TrueType 輪郭巻き方向修正、CJK 縦メトリクス（`OS/2`/`hhea`/`BASE`）および OpenType テーブル整備を実施。

---

## License & Acknowledgments

Licensed under the **[SIL Open Font License, Version 1.1 (OFL-1.1)](./OFL.txt)**.

- **Derivative Base**: **Gen Interface JP** by Yamato Iizuka (`yamatoiizuka/gen-interface-jp`)
- **Noto Sans JP / Source Han Sans**: Copyright 2014–2021 Adobe, with Reserved Font Name `'Source'` (not used in this family name)
- **Inter**: Copyright 2016 The Inter Project Authors (`rsms/inter`)

See [OFL.txt](./OFL.txt), [AUTHORS.txt](./AUTHORS.txt), [CONTRIBUTORS.txt](./CONTRIBUTORS.txt), and [TRADEMARKS.md](./TRADEMARKS.md) for full legal notices.
