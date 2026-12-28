#!/usr/bin/env python3
"""
Build script for Nonna UD Gen Sans (Regular & Bold).
Derived from Gen Interface JP (SIL Open Font License 1.1).

Modifications:
1. Dakuten & Handakuten: enlarged and shifted slightly away from base kana
   (horizontal, vertical vert/vrt2, standalone, combining, and halfwidth forms).
2. Disambiguation of I, l, 1, j, h, f:
   - Activates Inter's serifed uppercase I (cv08) and tailed lowercase l (cv05).
   - Adds a clean base serif to proportional numeral 1 (matching one.tf / １).
   - Extends lowercase ascenders (h, b, d, k, l) above cap height for crisp h/n & I/l clarity.
   - Enlarges & lengthens lowercase l tail, j/ĵ tail, and f's upper hook curve.
3. Open apertures for 3, 6, 9, C, c, G, e, 5, s, S (and fullwidth ３, ６, ９, Ｃ):
   activates Inter's open 6/9 (cv03/cv04) and cleanly opens curved terminals.
4. Enlarged Q tail: extends Q's diagonal tail cleanly along its natural angle.
5. Slashed 0: activates Inter's slashed zero (zero) as default + adds slash to
   fullwidth ０ (U+FF10).
6. Enlarged Esperanto diacritics: larger, well-proportioned circumflex & breve
   for Ĉ ĉ Ĝ ĝ Ĥ ĥ Ĵ ĵ Ŝ ŝ Ŭ ŭ (using dedicated marks so other scripts are unaffected).
7. Google Fonts & SIL OFL 1.1 compliance ("Nonna UD Gen Sans"):
   - Correct TrueType contour winding direction.
   - Full GF Latin Core coverage (adds combining double acute U+030B) and U+2028/U+2029.
   - Standard space glyph naming (U+0020 -> 'space').
   - OpenType GDEF mark classes, GPOS dotted-circle anchors, and unified vrt2 feature.
   - CJK vertical metrics (OS/2, hhea, BASE) and compliant name/OS/2 metadata.
"""

import argparse
import copy
import math
import os
import unicodedata
import urllib.request
import zipfile
from pathlib import Path

import pathops
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates


REPO_ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_URL = (
    "https://github.com/yamatoiizuka/gen-interface-jp/"
    "releases/download/v0.8.1/GenInterfaceJP-0.8.1.zip"
)
UPSTREAM_CACHE_DIR = REPO_ROOT / "sources" / ".upstream_cache" / "GenInterfaceJP-0.8.1"
TTF_OUT_DIR = REPO_ROOT / "fonts" / "ttf"
WOFF2_OUT_DIR = REPO_ROOT / "fonts" / "webfonts"


def ensure_source_dir(explicit_dir: str | None = None) -> Path:
    """Resolve upstream Gen Interface JP 0.8.1 TTF directory, downloading if needed."""
    candidates = []
    if explicit_dir:
        candidates.append(Path(explicit_dir))
    env_dir = os.environ.get("GEN_INTERFACE_JP_DIR")
    if env_dir:
        candidates.append(Path(env_dir))
    candidates.extend([
        UPSTREAM_CACHE_DIR / "Gen Interface JP",
        UPSTREAM_CACHE_DIR,
    ])
    for cand in candidates:
        if (cand / "GenInterfaceJP-Regular.ttf").is_file() and (cand / "GenInterfaceJP-Bold.ttf").is_file():
            return cand

    # Download official upstream release archive into cache directory
    UPSTREAM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = UPSTREAM_CACHE_DIR / "GenInterfaceJP-0.8.1.zip"
    if not zip_path.is_file():
        print(f"Downloading upstream Gen Interface JP v0.8.1 from {UPSTREAM_URL} ...")
        urllib.request.urlretrieve(UPSTREAM_URL, zip_path)
    print(f"Extracting {zip_path.name} ...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(UPSTREAM_CACHE_DIR)

    for match in UPSTREAM_CACHE_DIR.rglob("GenInterfaceJP-Regular.ttf"):
        if (match.parent / "GenInterfaceJP-Bold.ttf").is_file():
            return match.parent
    raise FileNotFoundError("Could not locate GenInterfaceJP-Regular.ttf / Bold.ttf after download.")

KANA_PAIRS = [
    # Hiragana dakuten
    ("か", "が", "d"), ("き", "ぎ", "d"), ("く", "ぐ", "d"), ("け", "げ", "d"), ("こ", "ご", "d"),
    ("さ", "ざ", "d"), ("し", "じ", "d"), ("す", "ず", "d"), ("せ", "ぜ", "d"), ("そ", "ぞ", "d"),
    ("た", "だ", "d"), ("ち", "ぢ", "d"), ("つ", "づ", "d"), ("て", "で", "d"), ("と", "ど", "d"),
    ("は", "ば", "d"), ("ひ", "び", "d"), ("ふ", "ぶ", "d"), ("へ", "べ", "d"), ("ほ", "ぼ", "d"),
    ("う", "ゔ", "d"), ("ゝ", "ゞ", "d"),
    # Hiragana handakuten
    ("は", "ぱ", "h"), ("ひ", "ぴ", "h"), ("ふ", "ぷ", "h"), ("へ", "ぺ", "h"), ("ほ", "ぽ", "h"),
    # Katakana dakuten
    ("カ", "ガ", "d"), ("キ", "ギ", "d"), ("ク", "グ", "d"), ("ケ", "ゲ", "d"), ("コ", "ゴ", "d"),
    ("サ", "ザ", "d"), ("シ", "ジ", "d"), ("ス", "ズ", "d"), ("セ", "ゼ", "d"), ("ソ", "ゾ", "d"),
    ("タ", "ダ", "d"), ("チ", "ヂ", "d"), ("ツ", "ヅ", "d"), ("テ", "デ", "d"), ("ト", "ド", "d"),
    ("ハ", "バ", "d"), ("ヒ", "ビ", "d"), ("フ", "ブ", "d"), ("ヘ", "ベ", "d"), ("ホ", "ボ", "d"),
    ("ウ", "ヴ", "d"), ("ワ", "ヷ", "d"), ("ヰ", "ヸ", "d"), ("ヱ", "ヹ", "d"), ("ヲ", "ヺ", "d"), ("ヽ", "ヾ", "d"),
    # Katakana handakuten
    ("ハ", "パ", "h"), ("ヒ", "ピ", "h"), ("フ", "プ", "h"), ("ヘ", "ペ", "h"), ("ホ", "ポ", "h"),
]


# ---------------------------------------------------------------------------
# PathOps helpers
# ---------------------------------------------------------------------------

def glyph_to_pathops(tt: TTFont, gname: str) -> pathops.Path:
    p = pathops.Path()
    tt.getGlyphSet()[gname].draw(p.getPen())
    return p


def pathops_to_ttglyph(path: pathops.Path, max_err: float = 0.5) -> Glyph:
    tt_pen = TTGlyphPen(None)
    # pathops.simplify(fix_winding=True) produces CCW outer contours (PostScript convention);
    # reverse_direction=True converts to CW outer contours required by TrueType (glyf).
    cu2qu_pen = Cu2QuPen(tt_pen, max_err=max_err, reverse_direction=True)
    path.draw(cu2qu_pen)
    g = tt_pen.glyph()
    g.recalcBounds(None)
    return g


def make_poly_path(points) -> pathops.Path:
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(points[0])
    for pt in points[1:]:
        pen.lineTo(pt)
    pen.closePath()
    return p


def cut_glyph_with_polygons(tt: TTFont, gname: str, polygons: list):
    """Subtract one or more convex cutting polygons from a glyph cleanly."""
    gp = glyph_to_pathops(tt, gname)
    for pts in polygons:
        cp = make_poly_path(pts)
        gp = pathops.op(gp, cp, pathops.PathOp.DIFFERENCE)
    gp.simplify(fix_winding=True)
    new_g = pathops_to_ttglyph(gp)
    tt["glyf"][gname] = new_g
    # Preserve advance width, update LSB from new xMin
    adv, _ = tt["hmtx"][gname]
    tt["hmtx"][gname] = (adv, new_g.xMin)


def make_angled_halfplane_box(x0, y0, x1, y1, depth_vec):
    """
    Create a rectangle starting along the cut line (x0,y0)->(x1,y1) and
    extending in direction depth_vec=(dx, dy) to cover the terminal to remove.
    """
    dx, dy = depth_vec
    return [(x0, y0), (x1, y1), (x1 + dx, y1 + dy), (x0 + dx, y0 + dy)]


# ---------------------------------------------------------------------------
# 1. Freeze Inter's built-in UD features (zero, cv03, cv04, cv05, cv08)
# ---------------------------------------------------------------------------

def get_feature_single_subst(tt: TTFont, feature_tags: set) -> dict:
    gsub = tt["GSUB"].table
    mapping = {}
    for feat in gsub.FeatureList.FeatureRecord:
        if feat.FeatureTag in feature_tags:
            for idx in feat.Feature.LookupListIndex:
                lk = gsub.LookupList.Lookup[idx]
                for st in lk.SubTable:
                    if hasattr(st, "mapping"):
                        mapping.update(st.mapping)
    return mapping


def freeze_ud_features(tt: TTFont):
    """
    Activate Inter's built-in UD alternates by default:
      - zero: slashed zero (0)
      - cv03: open six (6)
      - cv04: open nine (9)
      - cv05: lowercase l with tail (l + accented l)
      - cv08: uppercase I with serif (I + accented I)
    Updates cmap, GSUB tabular/sups/subs/fwid/pwid/ss05/ss06 lookups, and GPOS.
    """
    freeze_map = get_feature_single_subst(tt, {"zero", "cv03", "cv04", "cv05", "cv08"})
    # Verify core targets are in freeze_map
    for req in ("zero", "six", "nine", "I", "l"):
        assert req in freeze_map, f"Missing expected feature mapping for {req}"

    # 1. Remap cmap subtables
    for sub in tt["cmap"].tables:
        if sub.isUnicode():
            for cp, gn in list(sub.cmap.items()):
                if gn in freeze_map:
                    sub.cmap[cp] = freeze_map[gn]

    # 2. Update GSUB SingleSubst lookups so tnum/pnum/dnom/numr/subs/sups/fwid/pwid
    #    work seamlessly with the new default glyphs!
    gsub = tt["GSUB"].table
    # Map feature tag -> lookup indices
    tag_lookups = {}
    for feat in gsub.FeatureList.FeatureRecord:
        tag_lookups.setdefault(feat.FeatureTag, set()).update(feat.Feature.LookupListIndex)

    def add_subst_entries(tags, extra_pairs):
        for tag in tags:
            for idx in tag_lookups.get(tag, ()):
                lk = gsub.LookupList.Lookup[idx]
                for st in lk.SubTable:
                    if hasattr(st, "mapping"):
                        for k, v in extra_pairs.items():
                            if k in tt.getGlyphOrder() and v in tt.getGlyphOrder():
                                st.mapping[k] = v

    add_subst_entries(["tnum"], {
        "zero.slash": "zero.tf.slash",
        "six.ss01": "six.tf.ss01",
        "nine.ss01": "nine.tf.ss01",
    })
    add_subst_entries(["pnum", "aalt"], {
        "zero.tf.slash": "zero.slash",
        "six.tf.ss01": "six.ss01",
        "nine.tf.ss01": "nine.ss01",
    })
    add_subst_entries(["dnom"], {
        "zero.slash": "zero.dnom.slash",
        "six.ss01": "six.dnom.ss01",
        "nine.ss01": "nine.dnom.ss01",
    })
    add_subst_entries(["numr"], {
        "zero.slash": "zero.numr.slash",
        "six.ss01": "six.numr.ss01",
        "nine.ss01": "nine.numr.ss01",
    })
    add_subst_entries(["subs", "sinf"], {
        "zero.slash": "zero.subs.slash",
        "six.ss01": "six.subs.ss01",
        "nine.ss01": "nine.subs.ss01",
        "l.ss02": "l.subs",
    })
    add_subst_entries(["sups"], {
        "zero.slash": "zero.sups.slash",
        "six.ss01": "six.sups.ss01",
        "nine.ss01": "nine.sups.ss01",
        "l.ss02": "l.sups",
    })
    add_subst_entries(["fwid"], {
        "zero.slash": "uniFF10",
        "six.ss01": "uniFF16",
        "nine.ss01": "uniFF19",
        "I.1": "uniFF29",
        "l.ss02": "uniFF4C",
    })
    add_subst_entries(["pwid"], {
        "uniFF10": "zero.slash",
        "uniFF16": "six.ss01",
        "uniFF19": "nine.ss01",
        "uniFF29": "I.1",
        "uniFF4C": "l.ss02",
        "glyph16670": "zero.slash",
        "glyph16676": "six.ss01",
        "glyph16679": "nine.ss01",
        "glyph16695": "I.1",
        "glyph16730": "l.ss02",
    })
    add_subst_entries(["ss05"], {
        "I.1": "uni24BE.lat",
    })
    add_subst_entries(["ss06"], {
        "I.1": "I.squared",
    })

    # 3. Also ensure I.1 inherits SinglePos (e.g. cpsp) from I in GPOS if absent
    gpos = tt["GPOS"].table
    for lk in gpos.LookupList.Lookup:
        if lk.LookupType == 1:
            for st in lk.SubTable:
                if st.Format == 1 and st.Coverage and "I" in st.Coverage.glyphs:
                    if "I.1" not in st.Coverage.glyphs:
                        st.Coverage.glyphs.append("I.1")
                        st.Coverage.glyphs.sort(key=tt.getGlyphID)


# ---------------------------------------------------------------------------
# 1b. Add base serif to proportional numeral '1' (one)
# ---------------------------------------------------------------------------

def add_base_to_one(tt: TTFont, is_bold: bool):
    """
    Add a clean horizontal base serif to proportional numeral '1' (one),
    matching the weight and style of Inter's tabular one.tf, and recenter
    enclosed composites (one.squared, uni2460.lat).
    """
    glyf = tt["glyf"]
    g = glyf["one"]
    old_g_xmin, old_g_xmax = g.xMin, g.xMax
    old_cx = (old_g_xmin + old_g_xmax) / 2.0

    if not is_bold:
        # Original stem x=[466,653], flag left x=96, shifted +30 right
        # Base height matches one.tf (160)
        pts = [
            (96, 0),
            (96, 160),
            (496, 160),
            (496, 1314),
            (486, 1314),
            (126, 1047),
            (126, 1251),
            (450, 1490),
            (683, 1490),
            (683, 160),
            (960, 160),
            (960, 0),
        ]
        new_adv = 1070
    else:
        # Original stem x=[444,749], flag left x=93, shifted +35 right
        # Base height matches one.tf (247)
        pts = [
            (93, 0),
            (93, 247),
            (479, 247),
            (479, 1221),
            (469, 1221),
            (128, 980),
            (128, 1259),
            (457, 1490),
            (784, 1490),
            (784, 247),
            (1055, 247),
            (1055, 0),
        ]
        new_adv = 1160

    pen = TTGlyphPen(None)
    pen.moveTo(pts[0])
    for pt in pts[1:]:
        pen.lineTo(pt)
    pen.closePath()
    new_g = pen.glyph()
    new_g.recalcBounds(glyf)
    glyf["one"] = new_g
    tt["hmtx"]["one"] = (new_adv, new_g.xMin)

    # Recenter enclosed composites that reuse 'one'
    new_cx = (new_g.xMin + new_g.xMax) / 2.0
    dx_recenter = round(old_cx - new_cx)
    for comp_gn in ("one.squared", "uni2460.lat"):
        if comp_gn in glyf and glyf[comp_gn].isComposite():
            cg = glyf[comp_gn]
            for c in cg.components:
                if c.glyphName == "one":
                    c.x = getattr(c, "x", 0) + dx_recenter
            cg.recalcBounds(glyf)


# ---------------------------------------------------------------------------
# 1c. Extend lowercase ascenders (h, b, d, k, l, l.ss02) above CapHeight
# ---------------------------------------------------------------------------

def extend_ascenders(tt: TTFont, is_bold: bool, delta: int = 105):
    """
    Raise the ascender top of lowercase h, b, d, k, l, l.ss02 from 1490 to
    1490 + delta (1595) so h/n and I/l are unmistakably distinct, matching
    UD fonts like BIZ UDPGothic and Atkinson Hyperlegible.
    Also updates dependent composite diacritic/crossbar positions safely within
    usWinAscent.
    """
    glyf = tt["glyf"]
    base_targets = ("h", "b", "d", "k", "l", "l.ss02")
    for gn in base_targets:
        if gn not in glyf:
            continue
        g = glyf[gn]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        coords, endPts, flags = g.getCoordinates(glyf)
        pts = [(x, y + delta if y == 1490 else y) for (x, y) in coords]
        g.coordinates = GlyphCoordinates(pts)
        g.recalcBounds(glyf)

    # Update composites referencing extended ascender bases (hcircumflex is handled later
    # by enlarge_esperanto_hats)
    max_ascent = tt["OS/2"].usWinAscent - 4  # 1980
    base_set = set(base_targets)
    for gn in tt.getGlyphOrder():
        if gn == "hcircumflex":
            continue
        cg = glyf[gn]
        if not cg.isComposite():
            continue
        comp_names = [c.glyphName for c in cg.components]
        if not any(n in base_set for n in comp_names):
            continue
        changed = False
        for c in cg.components:
            if c.glyphName in base_set:
                continue
            mg = glyf[c.glyphName]
            mg.recalcBounds(glyf)
            cy = getattr(c, "y", 0)
            my0 = mg.yMin + cy
            my1 = mg.yMax + cy
            if c.glyphName == "crossbar" and my0 >= 1150:
                # Bar crossing the ascender stem (hbar, bbar, dcroat, dong, uni045B)
                c.y = cy + round(delta * 0.5)
                changed = True
            elif c.glyphName == "commaaccentright.cn":
                # Caron apostrophe beside ascender top (dcaron, lcaron)
                c.y = cy + delta
                changed = True
            elif my0 >= 1400:
                # Upper diacritic above ascender: lift while staying inside usWinAscent
                shift = min(delta, max(0, max_ascent - my1))
                if shift > 0:
                    c.y = cy + shift
                    changed = True
        if changed:
            cg.recalcBounds(glyf)


# ---------------------------------------------------------------------------
# 1d. Enlarge & lengthen lowercase l (l.ss02) tail
# ---------------------------------------------------------------------------

def enhance_l_tail(tt: TTFont, is_bold: bool):
    """
    Lengthen and open the curved bottom tail of l.ss02 so lowercase 'l' is
    effortlessly distinguishable from I/1/| even at small sizes and in Bold.
    """
    glyf = tt["glyf"]
    g = glyf["l.ss02"]
    coords, endPts, flags = g.getCoordinates(glyf)
    old_adv, _ = tt["hmtx"]["l.ss02"]
    top_y = g.yMax  # already extended to 1595

    if not is_bold:
        new_pts = [
            (445, -8),
            (295, -8),
            (158, 140),
            (158, 280),
            (158, top_y),
            (338, top_y),
            (338, 325),
            (338, 228),
            (385, 153),
            (455, 153),
            (500, 153),
            (545, 157),
            (563, 162),
            (599, 10),
            (565, 2),
            (495, -8),
        ]
        delta_adv = 58
    else:
        new_pts = [
            (515, -7),
            (310, -7),
            (128, 160),
            (128, 330),
            (128, top_y),
            (428, top_y),
            (428, 370),
            (428, 295),
            (475, 229),
            (545, 229),
            (585, 229),
            (635, 233),
            (658, 237),
            (708, 18),
            (665, 9),
            (575, -7),
        ]
        delta_adv = 87

    assert len(new_pts) == len(coords), f"Unexpected l.ss02 point count: {len(coords)}"
    g.coordinates = GlyphCoordinates(new_pts)
    g.recalcBounds(glyf)
    tt["hmtx"]["l.ss02"] = (old_adv + delta_adv, g.xMin)

    # Update advance width of composites built on l.ss02
    for gn in tt.getGlyphOrder():
        cg = glyf[gn]
        if not cg.isComposite():
            continue
        if any(c.glyphName == "l.ss02" for c in cg.components):
            cg.recalcBounds(glyf)
            c_adv, _ = tt["hmtx"][gn]
            tt["hmtx"][gn] = (c_adv + delta_adv, cg.xMin)


# ---------------------------------------------------------------------------
# 1e. Enlarge & lengthen j / ĵ tail (via base uni0237)
# ---------------------------------------------------------------------------

def enhance_j_tail(tt: TTFont, is_bold: bool):
    """
    Lengthen and open the leftward descender hook of dotless j (uni0237) so
    both j and Esperanto ĵ have a clear, unmistakable tail, and widen advance
    width slightly with a matching horizontal shift to prevent left collisions.
    """
    glyf = tt["glyf"]
    g = glyf["uni0237"]
    coords, endPts, flags = g.getCoordinates(glyf)
    old_adv, _ = tt["hmtx"]["uni0237"]

    if not is_bold:
        shift_x = 65
        raw_pts = [
            (157, 1118),
            (338, 1118),
            (338, -60),
            (339, -245),
            (160, -418),
            (-35, -418),
            (-135, -418),
            (-135, -252),
            (-35, -252),
            (157, -252),
            (157, -65),
        ]
    else:
        shift_x = 85
        raw_pts = [
            (127, 1118),
            (428, 1118),
            (428, -35),
            (428, -255),
            (190, -418),
            (-45, -418),
            (-185, -418),
            (-185, -186),
            (-55, -186),
            (55, -186),
            (127, -115),
            (127, -35),
        ]

    assert len(raw_pts) == len(coords), f"Unexpected uni0237 point count: {len(coords)}"
    shifted_pts = [(x + shift_x, y) for (x, y) in raw_pts]
    g.coordinates = GlyphCoordinates(shifted_pts)
    g.recalcBounds(glyf)
    tt["hmtx"]["uni0237"] = (old_adv + shift_x, g.xMin)

    # Propagate horizontal shift & advance width to all composites referencing uni0237
    # (j, jcircumflex, j.ss07, uni01F0, uni0249, ij, Lj, lj, Nj, nj, etc.)
    for gn in tt.getGlyphOrder():
        cg = glyf[gn]
        if not cg.isComposite():
            continue
        u_comps = [c for c in cg.components if c.glyphName == "uni0237"]
        if not u_comps:
            continue
        u_x = getattr(u_comps[0], "x", 0)
        for c in cg.components:
            if c.glyphName == "uni0237":
                continue
            # Shift marks belonging to the j component (not the leading base letter in ij/Lj/lj/Nj/nj)
            if u_x == 0:
                c.x = getattr(c, "x", 0) + shift_x
            else:
                # Multi-letter digraph (ij, Lj, lj, Nj, nj): only shift the dot over j (near u_x)
                if getattr(c, "x", 0) >= u_x - 100:
                    c.x = getattr(c, "x", 0) + shift_x
        cg.recalcBounds(glyf)
        c_adv, _ = tt["hmtx"][gn]
        tt["hmtx"][gn] = (c_adv + shift_x, cg.xMin)


# ---------------------------------------------------------------------------
# 1f. Enlarge lowercase f upper hook curve (matching extended ascenders)
# ---------------------------------------------------------------------------

def enhance_f_curve(tt: TTFont, is_bold: bool):
    """
    Open and enlarge the upper curve of lowercase f (and alternate f.1) in
    harmony with the extended ascenders, with a very slight crossbar drop so
    the inner counter stays wide open even in Bold, while preserving f/t harmony.
    """
    glyf = tt["glyf"]
    g = glyf["f"]
    coords, endPts, flags = g.getCoordinates(glyf)
    old_adv, _ = tt["hmtx"]["f"]

    if not is_bold:
        new_pts = [
            (690, 1104),
            (690, 950),
            (420, 950),
            (420, 0),
            (240, 0),
            (240, 950),
            (20, 950),
            (20, 1104),
            (240, 1104),
            (240, 1320),
            (240, 1435),
            (345, 1585),
            (505, 1655),
            (600, 1655),
            (675, 1655),
            (768, 1630),
            (795, 1618),
            (745, 1464),
            (728, 1470),
            (672, 1488),
            (625, 1488),
            (515, 1488),
            (420, 1390),
            (420, 1285),
            (420, 1104),
        ]
        delta_adv = 67
    else:
        new_pts = [
            (765, 1092),
            (765, 863),
            (516, 863),
            (516, 0),
            (217, 0),
            (217, 863),
            (20, 863),
            (20, 1092),
            (217, 1092),
            (217, 1265),
            (217, 1470),
            (445, 1660),
            (625, 1660),
            (710, 1660),
            (838, 1634),
            (870, 1622),
            (816, 1396),
            (795, 1403),
            (725, 1432),
            (685, 1432),
            (588, 1432),
            (516, 1350),
            (516, 1265),
            (516, 1092),
        ]
        delta_adv = 80

    assert len(new_pts) == len(coords), f"Unexpected f point count: {len(coords)}"
    g.coordinates = GlyphCoordinates(new_pts)
    g.recalcBounds(glyf)
    tt["hmtx"]["f"] = (old_adv + delta_adv, g.xMin)

    # Update composites referencing f (e.g. uni1E1F)
    for gn in tt.getGlyphOrder():
        cg = glyf[gn]
        if not cg.isComposite():
            continue
        if any(c.glyphName == "f" for c in cg.components):
            for c in cg.components:
                if c.glyphName != "f":
                    mg = glyf[c.glyphName]
                    mg.recalcBounds(glyf)
                    if mg.yMin + getattr(c, "y", 0) >= 1450:
                        c.y = getattr(c, "y", 0) + (95 if not is_bold else 100)
            cg.recalcBounds(glyf)
            c_adv, _ = tt["hmtx"][gn]
            tt["hmtx"][gn] = (c_adv + delta_adv, cg.xMin)


# ---------------------------------------------------------------------------
# 2. Fullwidth ０ (uniFF10) diagonal slash
# ---------------------------------------------------------------------------

def add_slash_to_fullwidth_zero(tt: TTFont, is_bold: bool):
    """Add a clean weight-matched diagonal slash to fullwidth zero (U+FF10)."""
    gname = "uniFF10"
    g = tt["glyf"][gname]
    g.recalcBounds(tt["glyf"])
    cx = (g.xMin + g.xMax) / 2.0
    cy = (g.yMin + g.yMax) / 2.0

    # Measure inner contour bounds to place slash cleanly inside the oval
    coords, endPts, _ = g.getCoordinates(tt["glyf"])
    inner = coords[endPts[0] + 1 : endPts[1] + 1]
    ix0, ix1 = min(p[0] for p in inner), max(p[0] for p in inner)
    iy0, iy1 = min(p[1] for p in inner), max(p[1] for p in inner)

    # Diagonal bar from bottom-left to top-right slightly overlapping inner oval wall
    p0 = (ix0 - 40, iy0 + 80)
    p1 = (ix1 + 40, iy1 - 80)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length  # perpendicular unit vector
    half_w = 82.0 if is_bold else 58.0

    bar_pts = [
        (p0[0] + nx * half_w, p0[1] + ny * half_w),
        (p1[0] + nx * half_w, p1[1] + ny * half_w),
        (p1[0] - nx * half_w, p1[1] - ny * half_w),
        (p0[0] - nx * half_w, p0[1] - ny * half_w),
    ]

    gp = glyph_to_pathops(tt, gname)
    bp = make_poly_path(bar_pts)
    merged = pathops.op(gp, bp, pathops.PathOp.UNION)
    merged.simplify(fix_winding=True)
    new_g = pathops_to_ttglyph(merged)
    tt["glyf"][gname] = new_g
    adv, _ = tt["hmtx"][gname]
    tt["hmtx"][gname] = (adv, new_g.xMin)


# ---------------------------------------------------------------------------
# 3. Enlarge Q's diagonal tail
# ---------------------------------------------------------------------------

def enlarge_Q_tail(tt: TTFont, is_bold: bool):
    """
    Extend Q's diagonal tail cleanly along its exact parallel direction vector,
    both outward (down-right) and slightly inward (up-left), so Q is
    unmistakably distinct from O.
    """
    glyf = tt["glyf"]
    g = glyf["Q"]
    coords, endPts, flags = g.getCoordinates(glyf)
    pts = list(coords)

    # Outer contour (c0): tail bottom-right tip is the two points with minimum y (y == -140 or -124)
    c0_end = endPts[0]
    min_y_c0 = min(pts[i][1] for i in range(c0_end + 1))
    outer_tip_idxs = [i for i in range(c0_end + 1) if pts[i][1] == min_y_c0]
    assert len(outer_tip_idxs) == 2, f"Unexpected Q outer tip points: {outer_tip_idxs}"

    # Compute exact tail slope from outer edge adjacent to outer_tip_idxs[0]
    # In GenInterfaceJP: idx 15=(1184,115), 16=(1376,-140), 17=(1178,-140), 18=(1049,33)
    i_right = outer_tip_idxs[0]
    i_left = outer_tip_idxs[1]
    p_before = pts[i_right - 1]
    p_tip_r = pts[i_right]
    # Direction vector pointing down-right along tail
    vx = p_tip_r[0] - p_before[0]
    vy = p_tip_r[1] - p_before[1]  # negative
    # Scale so we extend downward by ext_out units
    ext_out = 135.0 if is_bold else 125.0
    scale_out = ext_out / abs(vy)
    odx = round(vx * scale_out)
    ody = round(vy * scale_out)  # negative

    pts[i_right] = (pts[i_right][0] + odx, pts[i_right][1] + ody)
    pts[i_left] = (pts[i_left][0] + odx, pts[i_left][1] + ody)

    # Inner contour (c1): inner tail tip is the first two points (c1[0], c1[1]) with equal y (~466 or 512)
    c1_start = c0_end + 1
    assert pts[c1_start][1] == pts[c1_start + 1][1], "Unexpected Q inner tail geometry"
    ext_in = 75.0 if is_bold else 80.0
    scale_in = ext_in / abs(vy)
    idx_dx = round(-vx * scale_in)  # negative (up-left)
    idx_dy = round(-vy * scale_in)  # positive (up-left)

    pts[c1_start] = (pts[c1_start][0] + idx_dx, pts[c1_start][1] + idx_dy)
    pts[c1_start + 1] = (pts[c1_start + 1][0] + idx_dx, pts[c1_start + 1][1] + idx_dy)

    g.coordinates = GlyphCoordinates(pts)
    g.recalcBounds(glyf)

    # Give Q slightly more advance width so the extended tail has clean right sidebearing
    adv, _ = tt["hmtx"]["Q"]
    extra_adv = 65 if is_bold else 35
    tt["hmtx"]["Q"] = (adv + extra_adv, g.xMin)


# ---------------------------------------------------------------------------
# 4. Aperture widening for 3, C, c, G, e, 5, s, S (and fullwidth ３, ６, ９, Ｃ)
# ---------------------------------------------------------------------------

def widen_apertures(tt: TTFont, is_bold: bool):
    """
    Cleanly open the curved apertures of 3, C, c, G, e, 5, s, S and fullwidth
    ３, ６, ９, Ｃ using precision angled PathOps cuts.
    """
    if not is_bold:
        # ---- REGULAR ----
        # C: original top y=1021, bottom y=469 (gap 552) -> open to ~710 with subtle 10° outward angle
        cut_glyph_with_polygons(tt, "C", [
            make_angled_halfplane_box(1120, 1110, 1450, 1085, (0, -350)),  # top-right cut
            make_angled_halfplane_box(1120, 380, 1450, 405, (0, 350)),     # bottom-right cut
        ])
        # c: original top (893,774)-(1066,823), bottom (898,343)-(1070,294)
        cut_glyph_with_polygons(tt, "c", [
            make_angled_halfplane_box(840, 825, 1120, 895, (0, -300)),
            make_angled_halfplane_box(840, 285, 1120, 215, (0, 300)),
        ])
        # G: match C's open upper-right aperture (leave lower bar untouched!)
        cut_glyph_with_polygons(tt, "G", [
            make_angled_halfplane_box(1120, 1110, 1450, 1085, (0, -250)),
        ])
        # three (3): original upper-left y=1115, lower-left y=376; middle bar y=681..846
        # Open both upper-left and lower-left tips cleanly with outward-facing perpendicular angle
        cut_glyph_with_polygons(tt, "three", [
            make_angled_halfplane_box(80, 1175, 420, 1215, (0, -280)),     # upper-left cut
            make_angled_halfplane_box(80, 325, 420, 285, (0, 280)),        # lower-left cut
        ])
        # five (5): original lower-left y=376, middle hook y=730
        cut_glyph_with_polygons(tt, "five", [
            make_angled_halfplane_box(80, 320, 400, 280, (0, 260)),
        ])
        # e: original lower-right (902,308)-(1076,260), crossbar bottom y=498
        cut_glyph_with_polygons(tt, "e", [
            make_angled_halfplane_box(850, 248, 1140, 185, (0, 250)),
        ])
        # S: original top-right y=1114, bottom-left y=390
        cut_glyph_with_polygons(tt, "S", [
            make_angled_halfplane_box(930, 1165, 1260, 1140, (0, -240)),
            make_angled_halfplane_box(60, 345, 370, 370, (0, 240)),
        ])
        # s: original top-right (795,821)-(958,863), bottom-left (108,271)-(279,312)
        cut_glyph_with_polygons(tt, "s", [
            make_angled_halfplane_box(755, 860, 1020, 912, (0, -220)),
            make_angled_halfplane_box(60, 222, 320, 274, (0, 220)),
        ])
        # Fullwidth Ｃ (uniFF23): widen right aperture slightly
        cut_glyph_with_polygons(tt, "uniFF23", [
            make_angled_halfplane_box(1135, 1190, 1380, 1345, (140, -180)),
            make_angled_halfplane_box(1145, 305, 1390, 155, (140, 180)),
        ])
        # Fullwidth ３ (uniFF13): widen upper-left and lower-left apertures slightly
        cut_glyph_with_polygons(tt, "uniFF13", [
            make_angled_halfplane_box(150, 1295, 390, 1165, (-140, -180)),
            make_angled_halfplane_box(130, 220, 370, 355, (-140, 180)),
        ])
        # Fullwidth ６ (uniFF16) & ９ (uniFF19): retract top-right / bottom-left hook slightly
        cut_glyph_with_polygons(tt, "uniFF16", [
            make_angled_halfplane_box(1040, 1210, 1250, 1340, (160, -160)),
        ])
        cut_glyph_with_polygons(tt, "uniFF19", [
            make_angled_halfplane_box(190, 155, 400, 285, (-160, 160)),
        ])
    else:
        # ---- BOLD ----
        # C: original top y=981, bottom y=510 (gap ONLY 471!) -> open to ~665 (+41%)
        cut_glyph_with_polygons(tt, "C", [
            make_angled_halfplane_box(1040, 1085, 1480, 1055, (0, -350)),
            make_angled_halfplane_box(1040, 405, 1480, 435, (0, 350)),
        ])
        # c: original top (846,708)-(1125,760), bottom (848,409)-(1127,358) (inner gap ONLY 299!)
        cut_glyph_with_polygons(tt, "c", [
            make_angled_halfplane_box(790, 778, 1180, 855, (0, -320)),
            make_angled_halfplane_box(790, 338, 1180, 260, (0, 320)),
        ])
        # G: match C's open upper-right aperture
        cut_glyph_with_polygons(tt, "G", [
            make_angled_halfplane_box(1040, 1085, 1480, 1055, (0, -220)),
        ])
        # three (3): original upper-left y=1077, lower-left y=418; middle bar y=646..873
        cut_glyph_with_polygons(tt, "three", [
            make_angled_halfplane_box(50, 1140, 480, 1190, (0, -260)),
            make_angled_halfplane_box(50, 355, 480, 305, (0, 260)),
        ])
        # five (5): original lower-left y=418, middle hook y=660
        cut_glyph_with_polygons(tt, "five", [
            make_angled_halfplane_box(50, 350, 440, 305, (0, 240)),
        ])
        # e: original lower-right (854,336)-(1126,285), crossbar bottom y=481 (gap ONLY 145!)
        cut_glyph_with_polygons(tt, "e", [
            make_angled_halfplane_box(800, 270, 1190, 200, (0, 260)),
        ])
        # S: original top-right y=1065, bottom-left y=462
        cut_glyph_with_polygons(tt, "S", [
            make_angled_halfplane_box(890, 1130, 1300, 1100, (0, -240)),
            make_angled_halfplane_box(40, 395, 430, 425, (0, 240)),
        ])
        # s: original top-right (777,787)-(1043,834), bottom-left (78,306)-(357,354)
        cut_glyph_with_polygons(tt, "s", [
            make_angled_halfplane_box(735, 835, 1100, 895, (0, -220)),
            make_angled_halfplane_box(40, 245, 395, 305, (0, 220)),
        ])
        # Fullwidth Ｃ (uniFF23)
        cut_glyph_with_polygons(tt, "uniFF23", [
            make_angled_halfplane_box(1110, 1145, 1410, 1365, (160, -200)),
            make_angled_halfplane_box(1125, 370, 1425, 150, (160, 200)),
        ])
        # Fullwidth ３ (uniFF13)
        cut_glyph_with_polygons(tt, "uniFF13", [
            make_angled_halfplane_box(120, 1305, 420, 1125, (-160, -200)),
            make_angled_halfplane_box(100, 215, 400, 405, (-160, 200)),
        ])
        # Fullwidth ６ (uniFF16) & ９ (uniFF19)
        cut_glyph_with_polygons(tt, "uniFF16", [
            make_angled_halfplane_box(1010, 1165, 1280, 1360, (180, -180)),
        ])
        cut_glyph_with_polygons(tt, "uniFF19", [
            make_angled_halfplane_box(160, 150, 430, 345, (-180, 180)),
        ])


# ---------------------------------------------------------------------------
# 5. Enlarged Esperanto Hats (Ĉ ĉ Ĝ ĝ Ĥ ĥ Ĵ ĵ Ŝ ŝ Ŭ ŭ)
# ---------------------------------------------------------------------------

def add_new_glyph(tt: TTFont, gname: str, glyph: Glyph, adv: int = 0):
    """Safely add a new glyph to glyphOrder, glyf, hmtx, vmtx (if present), post."""
    order = tt.getGlyphOrder()
    if gname not in order:
        order.append(gname)
        tt.setGlyphOrder(order)
    tt["glyf"][gname] = glyph
    glyph.recalcBounds(tt["glyf"])
    tt["hmtx"][gname] = (adv, glyph.xMin if glyph.numberOfContours != 0 else 0)
    if "vmtx" in tt:
        # Use same vertical metrics as uni0302
        tt["vmtx"][gname] = tt["vmtx"].metrics.get("uni0302", (2048, 0))


def build_enlarged_circumflex(tt: TTFont, src_name: str, scale_x: float, scale_y: float, thickness_scale: float) -> Glyph:
    """
    Build a cleanly enlarged 9-point circumflex based on Inter's uni0302,
    keeping stroke thickness balanced (not overly bloated) while enlarging
    overall width and height noticeably.
    """
    glyf = tt["glyf"]
    g = copy.deepcopy(glyf[src_name])
    coords, endPts, flags = g.getCoordinates(glyf)
    pts = list(coords)
    # Inter uni0302 9 points:
    # 0:(inner-L, y0), 1:(outer-L, y0), 2:(outer-L, y0+eps),
    # 3:(top-L, y1),   4:(top-R, y1),
    # 5:(outer-R, y0+eps), 6:(outer-R, y0), 7:(inner-R, y0), 8:(apex-inner, y_mid)
    x_min = pts[1][0]
    x_max = pts[6][0]
    y_min = pts[1][1]
    y_max = pts[3][1]
    cx = (x_min + x_max) / 2.0
    orig_w = x_max - x_min
    orig_h = y_max - y_min
    orig_leg_w = pts[0][0] - pts[1][0]
    orig_top_w = pts[4][0] - pts[3][0]
    orig_eps = pts[2][1] - pts[1][1]
    orig_apex_drop = y_max - pts[8][1]

    new_w = orig_w * scale_x
    new_h = orig_h * scale_y
    new_leg_w = orig_leg_w * thickness_scale
    new_top_w = orig_top_w * thickness_scale
    new_apex_drop = orig_apex_drop * thickness_scale

    nx0 = round(cx - new_w / 2.0)
    nx1 = round(cx + new_w / 2.0)
    ny0 = y_min
    ny1 = round(y_min + new_h)
    ntL = round(cx - new_top_w / 2.0)
    ntR = round(cx + new_top_w / 2.0)
    niL = round(nx0 + new_leg_w)
    niR = round(nx1 - new_leg_w)
    n_apex_y = round(ny1 - new_apex_drop)
    cx_r = round(cx)

    new_pts = [
        (niL, ny0),
        (nx0, ny0),
        (nx0, ny0 + orig_eps),
        (ntL, ny1),
        (ntR, ny1),
        (nx1, ny0 + orig_eps),
        (nx1, ny0),
        (niR, ny0),
        (cx_r, n_apex_y),
    ]
    g.coordinates = GlyphCoordinates(new_pts)
    g.recalcBounds(glyf)
    return g


def build_enlarged_breve(tt: TTFont, src_name: str, scale_x: float, scale_y: float, thickness_scale: float) -> Glyph:
    """
    Build a cleanly enlarged breve based on Inter's uni0306 (16-point U-arc),
    scaling overall width and height while keeping stroke thickness balanced.
    """
    glyf = tt["glyf"]
    g = copy.deepcopy(glyf[src_name])
    coords, endPts, flags = g.getCoordinates(glyf)
    pts = list(coords)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    cx = (x_min + x_max) / 2.0

    # Original arm thickness at top: pts[5].x - pts[4].x; bottom thickness: pts[8].y - pts[0].y
    orig_arm = pts[5][0] - pts[4][0]
    orig_bot = pts[8][1] - pts[0][1]
    new_arm = orig_arm * thickness_scale
    new_bot = orig_bot * thickness_scale

    # Outer points are indices 0..4 and 12..15; inner points are indices 5..11
    outer_idxs = {0, 1, 2, 3, 4, 12, 13, 14, 15}
    inner_idxs = {5, 6, 7, 8, 9, 10, 11}

    new_w = (x_max - x_min) * scale_x
    new_h = (y_max - y_min) * scale_y
    orig_inner_w = pts[11][0] - pts[5][0]
    orig_inner_h = y_max - pts[8][1]
    new_inner_w = max(40.0, new_w - 2.0 * new_arm)
    new_inner_h = max(40.0, new_h - new_bot)
    in_sx = new_inner_w / orig_inner_w
    in_sy = new_inner_h / orig_inner_h

    new_pts = []
    for i, (x, y) in enumerate(pts):
        if i in outer_idxs:
            nx = round(cx + (x - cx) * scale_x)
            ny = round(y_min + (y - y_min) * scale_y)
        else:
            nx = round(cx + (x - cx) * in_sx)
            # Anchor inner curve to top y_max -> y_min + new_h
            ny = round((y_min + new_h) - (y_max - y) * in_sy)
        new_pts.append((nx, ny))

    g.coordinates = GlyphCoordinates(new_pts)
    g.recalcBounds(glyf)
    return g


def enlarge_esperanto_hats(tt: TTFont, is_bold: bool):
    """
    Create dedicated enlarged Esperanto circumflex & breve glyphs and update
    all 12 Esperanto letters (Ĉ ĉ Ĝ ĝ Ĥ ĥ Ĵ ĵ Ŝ ŝ Ŭ ŭ) + alternates
    (Gcircumflex.1, ubreve.1), keeping every glyph safely within usWinAscent=1984.
    """
    glyf = tt["glyf"]

    # Slightly smaller thickness multiplier in Bold so hats look crisp & balanced
    t_scale = 1.07 if is_bold else 1.12

    c_uc = build_enlarged_circumflex(tt, "uni0302", scale_x=1.34, scale_y=1.34, thickness_scale=t_scale)
    c_lc = build_enlarged_circumflex(tt, "uni0302", scale_x=1.28, scale_y=1.28, thickness_scale=t_scale)
    # Dedicated compact-height circumflex for tall lowercase h (extended ascender yMax=1595)
    # so ĥ keeps its bold wide hat + clean stem gap without exceeding usWinAscent (1984)
    c_h  = build_enlarged_circumflex(
        tt, "uni0302",
        scale_x=1.28,
        scale_y=1.08 if is_bold else 1.12,
        thickness_scale=1.02 if is_bold else 1.06,
    )
    b_uc = build_enlarged_breve(tt, "uni0306", scale_x=1.32, scale_y=1.32, thickness_scale=t_scale)
    b_lc = build_enlarged_breve(tt, "uni0306", scale_x=1.28, scale_y=1.28, thickness_scale=t_scale)

    add_new_glyph(tt, "uni0302.eo.uc", c_uc, adv=0)
    add_new_glyph(tt, "uni0302.eo.lc", c_lc, adv=0)
    add_new_glyph(tt, "uni0302.eo.h",  c_h,  adv=0)
    add_new_glyph(tt, "uni0306.eo.uc", b_uc, adv=0)
    add_new_glyph(tt, "uni0306.eo.lc", b_lc, adv=0)

    # Original uni0302 / uni0306 centers & bottom
    def bbox_info(gn):
        g = glyf[gn]
        g.recalcBounds(glyf)
        return g.xMin, g.yMin, g.xMax, g.yMax, (g.xMin + g.xMax) / 2.0

    # Target y_bottom for UC marks: cap height is ~1501..1510, usWinAscent is 1984.
    # Compute exact y_shift so top <= 1980 AND gap above base stays crisp!
    max_ascent = tt["OS/2"].usWinAscent - 4  # 1980

    # List of (composite_glyph_name, new_mark_name, is_upper_or_tall, align_mode)
    eo_specs = [
        ("Ccircumflex",   "uni0302.eo.uc", True,  "preserve_cx"),
        ("Gcircumflex",   "uni0302.eo.uc", True,  "preserve_cx"),
        ("Gcircumflex.1", "uni0302.eo.uc", True,  "preserve_cx"),
        ("Hcircumflex",   "uni0302.eo.uc", True,  "preserve_cx"),
        ("Jcircumflex",   "uni0302.eo.uc", True,  "preserve_cx"),
        ("Scircumflex",   "uni0302.eo.uc", True,  "preserve_cx"),
        ("Ubreve",        "uni0306.eo.uc", True,  "preserve_cx"),
        ("ccircumflex",   "uni0302.eo.lc", False, "preserve_cx"),
        ("gcircumflex",   "uni0302.eo.lc", False, "preserve_cx"),
        ("hcircumflex",   "uni0302.eo.h",  True,  "h_stem"),
        ("jcircumflex",   "uni0302.eo.lc", False, "preserve_cx"),
        ("scircumflex",   "uni0302.eo.lc", False, "preserve_cx"),
        ("ubreve",        "uni0306.eo.lc", False, "preserve_cx"),
        ("ubreve.1",      "uni0306.eo.lc", False, "preserve_cx"),
    ]

    for comp_gn, new_mark, is_tall, align_mode in eo_specs:
        if comp_gn not in glyf:
            continue
        cg = glyf[comp_gn]
        if not cg.isComposite():
            continue
        # Find the mark component (uni0302 or uni0306)
        base_comp = None
        mark_comp = None
        for comp in cg.components:
            if comp.glyphName in ("uni0302", "uni0306"):
                mark_comp = comp
            else:
                base_comp = comp
        if mark_comp is None or base_comp is None:
            continue

        orig_mx0, orig_my0, orig_mx1, orig_my1, orig_mcx = bbox_info(mark_comp.glyphName)
        old_x = getattr(mark_comp, "x", 0)
        old_y = getattr(mark_comp, "y", 0)
        old_center_x = orig_mcx + old_x

        new_mx0, new_my0, new_mx1, new_my1, new_mcx = bbox_info(new_mark)
        new_h = new_my1 - new_my0

        # Base glyph yMax
        _, _, _, base_ymax, _ = bbox_info(base_comp.glyphName)
        base_ymax += getattr(base_comp, "y", 0)

        # Horizontal centering: preserve original optical center of the mark!
        new_x = round(old_center_x - new_mcx)
        if align_mode == "h_stem":
            # On lowercase h, nudge slightly right (+28) so enlarged circumflex
            # stays cleanly over the ascender stem without excessive left overhang
            new_x += 28

        # Vertical placement: clean gap above base, clamped safely under usWinAscent
        if is_tall:
            desired_bottom = base_ymax + (95 if not is_bold else 88)
            if desired_bottom + new_h > max_ascent:
                desired_bottom = max_ascent - new_h
        else:
            # Lowercase x-height (~1118..1132): generous clearance ~120..135
            desired_bottom = base_ymax + (135 if not is_bold else 125)

        new_y = round(desired_bottom - new_my0)

        mark_comp.glyphName = new_mark
        mark_comp.x = new_x
        mark_comp.y = new_y
        cg.recalcBounds(glyf)


# ---------------------------------------------------------------------------
# 6. Enlarge and separate Kana Dakuten & Handakuten
# ---------------------------------------------------------------------------

def contour_bboxes(glyf, gname: str):
    g = glyf[gname]
    coords, endPts, _ = g.getCoordinates(glyf)
    boxes = []
    start = 0
    for end in endPts:
        pts = coords[start : end + 1]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
        start = end + 1
    return boxes


def find_mark_contour_indices(glyf, base_gn: str, voiced_gn: str) -> list:
    bb = contour_bboxes(glyf, base_gn)
    vb = contour_bboxes(glyf, voiced_gn)
    pairs = []
    for bi, b in enumerate(bb):
        for vi, v in enumerate(vb):
            dist = abs(b[0] - v[0]) + abs(b[1] - v[1]) + abs(b[2] - v[2]) + abs(b[3] - v[3])
            pairs.append((dist, bi, vi))
    pairs.sort()
    matched_b, matched_v = set(), set()
    for _, bi, vi in pairs:
        if bi not in matched_b and vi not in matched_v:
            matched_b.add(bi)
            matched_v.add(vi)
    return sorted(set(range(len(vb))) - matched_v)


def transform_mark_in_glyph(
    tt: TTFont,
    gname: str,
    mark_indices: list,
    kind: str,
    is_bold: bool,
    shift_away: bool = True,
    adjust_advance: bool = True,
):
    """
    Enlarge dakuten ('d') or handakuten ('h') contours inside a glyph and
    (for combined kana) shift them slightly up-right away from the base kana,
    while preserving right-side margin via advance width / subtle base nudge.
    """
    glyf = tt["glyf"]
    g = glyf[gname]
    if g.isComposite() or g.numberOfContours <= 0:
        return

    coords, endPts, flags = g.getCoordinates(glyf)
    pts = list(coords)

    # Build contour slices
    slices = []
    start = 0
    for end in endPts:
        slices.append((start, end + 1))
        start = end + 1

    # Gather mark bounding box
    mark_pts_all = []
    for ci in mark_indices:
        s, e = slices[ci]
        mark_pts_all.extend(pts[s:e])
    mx0 = min(p[0] for p in mark_pts_all)
    my0 = min(p[1] for p in mark_pts_all)
    mx1 = max(p[0] for p in mark_pts_all)
    my1 = max(p[1] for p in mark_pts_all)
    mcx = (mx0 + mx1) / 2.0
    mcy = (my0 + my1) / 2.0
    mw = mx1 - mx0
    mh = my1 - my0

    if kind == "d":
        # Dakuten: two slanted strokes
        # Boost slightly smaller dakuten (e.g. ば, ぼ) a bit more so all feel uniform & clear
        target_min_w = 575.0 if is_bold else 535.0
        base_scale = 1.18 if is_bold else 1.22
        scale = max(base_scale, min(1.30, target_min_w / max(mw, 1.0)))

        # Sort the two strokes left-to-right so we can slightly widen the gap between them
        c_info = []
        for ci in mark_indices:
            s, e = slices[ci]
            c_xs = [pts[i][0] for i in range(s, e)]
            c_info.append((sum(c_xs) / len(c_xs), ci))
        c_info.sort()
        gap_push = 16.0 if is_bold else 8.0  # push left stroke slightly left, right stroke right

        dx = (56.0 if is_bold else 52.0) if shift_away else 0.0
        dy = (58.0 if is_bold else 54.0) if shift_away else 0.0

        for rank, (_, ci) in enumerate(c_info):
            s, e = slices[ci]
            stroke_dx = (-gap_push if rank == 0 else gap_push) if len(c_info) == 2 else 0.0
            for i in range(s, e):
                x, y = pts[i]
                nx = round(mcx + (x - mcx) * scale + dx + stroke_dx)
                ny = round(mcy + (y - mcy) * scale + dy)
                pts[i] = (nx, ny)
    else:
        # Handakuten: outer circle + inner hole
        # Determine which contour is outer vs inner by bbox area
        areas = []
        for ci in mark_indices:
            s, e = slices[ci]
            cxs = [pts[i][0] for i in range(s, e)]
            cys = [pts[i][1] for i in range(s, e)]
            area = (max(cxs) - min(cxs)) * (max(cys) - min(cys))
            areas.append((area, ci))
        areas.sort(reverse=True)
        outer_ci = areas[0][1]
        inner_ci = areas[1][1] if len(areas) > 1 else None

        # Target generous handakuten outer diameter + wide-open inner hole!
        target_diam = 555.0 if is_bold else 530.0
        outer_scale = max(1.26 if is_bold else 1.28, min(1.38, target_diam / max(mw, 1.0)))
        # Open the inner hole proportionally MORE in Bold so it NEVER clogs up!
        inner_scale = outer_scale * (1.16 if is_bold else 1.05)

        dx = (62.0 if is_bold else 56.0) if shift_away else 0.0
        dy = (62.0 if is_bold else 56.0) if shift_away else 0.0

        for ci in mark_indices:
            sc = inner_scale if ci == inner_ci else outer_scale
            s, e = slices[ci]
            for i in range(s, e):
                x, y = pts[i]
                nx = round(mcx + (x - mcx) * sc + dx)
                ny = round(mcy + (y - mcy) * sc + dy)
                pts[i] = (nx, ny)

    # Check new mark xMax and yMax to keep everything cleanly inside ascent and avoid right collision
    new_mark_pts = []
    for ci in mark_indices:
        s, e = slices[ci]
        new_mark_pts.extend(pts[s:e])
    new_mx1 = max(p[0] for p in new_mark_pts)
    new_my1 = max(p[1] for p in new_mark_pts)

    # Clamp yMax safely below usWinAscent (1984)
    max_y_allowed = tt["OS/2"].usWinAscent - 24  # 1960
    if new_my1 > max_y_allowed:
        pull_down = new_my1 - max_y_allowed
        for ci in mark_indices:
            s, e = slices[ci]
            for i in range(s, e):
                pts[i] = (pts[i][0], pts[i][1] - pull_down)

    # Keep proportional right-side breathing room:
    # If mark grew past original mx1, nudge base slightly left (up to 35 units if room)
    # and add any remaining growth to advance width so neighboring characters never collide!
    if shift_away and adjust_advance:
        overflow_x = new_mx1 - mx1
        if overflow_x > 0:
            base_indices = [ci for ci in range(len(slices)) if ci not in mark_indices]
            if base_indices:
                base_x0 = min(pts[i][0] for ci in base_indices for i in range(*slices[ci]))
                # Subtle left nudge of the ENTIRE glyph (keeps extra clearance intact while saving advance width)
                shift_left = min(30, max(0, base_x0 - 80), overflow_x // 2)
                if shift_left > 0:
                    pts = [(p[0] - shift_left, p[1]) for p in pts]
                    overflow_x -= shift_left
            adv, _ = tt["hmtx"][gname]
            # Add partial advance width so right margin stays healthy without excessive tracking
            tt["hmtx"][gname] = (adv + round(overflow_x * 0.85), min(p[0] for p in pts))

    g.coordinates = GlyphCoordinates(pts)
    g.recalcBounds(glyf)
    if not (shift_away and adjust_advance):
        adv, _ = tt["hmtx"][gname]
        tt["hmtx"][gname] = (adv, g.xMin)


def process_kana_dakuten(tt: TTFont, is_bold: bool):
    """Process all 58 horizontal kana pairs, 58 vertical kana pairs, and standalone marks."""
    cmap = tt.getBestCmap()
    glyf = tt["glyf"]

    # Build vert mapping from GSUB
    vert_map = {}
    for feat in tt["GSUB"].table.FeatureList.FeatureRecord:
        if feat.FeatureTag == "vert":
            for idx in feat.Feature.LookupListIndex:
                lk = tt["GSUB"].table.LookupList.Lookup[idx]
                for st in lk.SubTable:
                    if hasattr(st, "mapping"):
                        vert_map.update(st.mapping)

    # 1. All 58 horizontal voiced/semi-voiced kana
    for base_ch, voiced_ch, kind in KANA_PAIRS:
        bgn = cmap[ord(base_ch)]
        vgn = cmap[ord(voiced_ch)]
        m_idx = find_mark_contour_indices(glyf, bgn, vgn)
        assert len(m_idx) == 2, f"Expected 2 mark contours for {voiced_ch}, got {m_idx}"
        transform_mark_in_glyph(tt, vgn, m_idx, kind, is_bold, shift_away=True, adjust_advance=True)

        # 2. Vertical (vert/vrt2) form if distinct
        vbgn = vert_map.get(bgn)
        vvgn = vert_map.get(vgn)
        if vbgn and vvgn and vvgn != vgn:
            vm_idx = find_mark_contour_indices(glyf, vbgn, vvgn)
            if len(vm_idx) == 2:
                transform_mark_in_glyph(tt, vvgn, vm_idx, kind, is_bold, shift_away=True, adjust_advance=False)

    # 3. Standalone, combining, and halfwidth dakuten/handakuten marks
    standalone = [
        (0x309B, "d"),  # ゛
        (0x309C, "h"),  # ゜
        (0x3099, "d"),  # combining ゛
        (0x309A, "h"),  # combining ゜
        (0xFF9E, "d"),  # halfwidth ﾞ
        (0xFF9F, "h"),  # halfwidth ﾟ
    ]
    for cp, kind in standalone:
        gn = cmap.get(cp)
        if gn and glyf[gn].numberOfContours == 2:
            transform_mark_in_glyph(tt, gn, [0, 1], kind, is_bold, shift_away=False, adjust_advance=False)
            vgn = vert_map.get(gn)
            if vgn and vgn != gn and glyf[vgn].numberOfContours == 2:
                transform_mark_in_glyph(tt, vgn, [0, 1], kind, is_bold, shift_away=False, adjust_advance=False)


# ---------------------------------------------------------------------------
# 7. Google Fonts Technical & QA Compliance Fixes
# ---------------------------------------------------------------------------

def _insert_gpos_base_anchor(st, glyph_order_idx: dict, gname: str, anchor_x: int, anchor_y: int):
    """Insert a base glyph with anchor into a MarkBasePos (format 1) subtable in GID order."""
    bases = st.BaseCoverage.glyphs
    if gname in bases:
        return
    target_gid = glyph_order_idx[gname]
    insert_pos = 0
    while insert_pos < len(bases) and glyph_order_idx.get(bases[insert_pos], -1) < target_gid:
        insert_pos += 1
    bases.insert(insert_pos, gname)

    rec = otTables.BaseRecord()
    rec.BaseAnchor = []
    for _ in range(st.ClassCount):
        anc = otTables.Anchor()
        anc.Format = 1
        anc.XCoordinate = int(round(anchor_x))
        anc.YCoordinate = int(round(anchor_y))
        rec.BaseAnchor.append(anc)
    st.BaseArray.BaseRecord.insert(insert_pos, rec)
    st.BaseArray.BaseCount = len(st.BaseArray.BaseRecord)


def _insert_gpos_mark_anchor(st, glyph_order_idx: dict, gname: str, mark_class: int, anchor_x: int, anchor_y: int):
    """Insert a mark glyph with anchor into a MarkBasePos (format 1) subtable in GID order."""
    marks = st.MarkCoverage.glyphs
    if gname in marks:
        return
    target_gid = glyph_order_idx[gname]
    insert_pos = 0
    while insert_pos < len(marks) and glyph_order_idx.get(marks[insert_pos], -1) < target_gid:
        insert_pos += 1
    marks.insert(insert_pos, gname)

    mrec = otTables.MarkRecord()
    mrec.Class = mark_class
    anc = otTables.Anchor()
    anc.Format = 1
    anc.XCoordinate = int(round(anchor_x))
    anc.YCoordinate = int(round(anchor_y))
    mrec.MarkAnchor = anc
    st.MarkArray.MarkRecord.insert(insert_pos, mrec)
    st.MarkArray.MarkCount = len(st.MarkArray.MarkRecord)


def fix_space_glyph(tt: TTFont):
    """Ensure U+0020 maps to 'space' while preserving Gen Interface JP's space advance width."""
    if "space.sub" in tt["hmtx"].metrics and "space" in tt["hmtx"].metrics:
        tt["hmtx"]["space"] = tt["hmtx"]["space.sub"]
        if "vmtx" in tt and "space.sub" in tt["vmtx"].metrics:
            tt["vmtx"]["space"] = tt["vmtx"]["space.sub"]
        tt["glyf"]["space"] = copy.deepcopy(tt["glyf"]["space.sub"])
    for st in tt["cmap"].tables:
        if st.isUnicode() and 0x0020 in st.cmap:
            st.cmap[0x0020] = "space"


def add_missing_required_glyphs(tt: TTFont):
    """
    Add missing Google Fonts required codepoints:
    - U+030B (COMBINING DOUBLE ACUTE ACCENT) for 100% GF Latin Core coverage.
    - U+2028 (LINE SEPARATOR) and U+2029 (PARAGRAPH SEPARATOR).
    """
    cmap = tt.getBestCmap()
    glyf = tt["glyf"]
    hmtx = tt["hmtx"]
    vmtx = tt["vmtx"] if "vmtx" in tt else None
    go = list(tt.getGlyphOrder())

    def add_to_unicode_cmaps(cp: int, gname: str):
        for st in tt["cmap"].tables:
            if not st.isUnicode():
                continue
            if st.format == 4 and cp > 0xFFFF:
                continue
            st.cmap[cp] = gname

    # 1. U+030B: Combining Double Acute Accent (derived from hungarumlaut U+02DD)
    if 0x030B not in cmap and "hungarumlaut" in glyf and "acutecomb" in glyf:
        gname = "uni030B"
        if gname not in glyf:
            go.append(gname)
            tt.setGlyphOrder(go)

        src = copy.deepcopy(glyf["hungarumlaut"])
        src.recalcBounds(glyf)
        ref = glyf["acutecomb"]
        ref.recalcBounds(glyf)

        # Center horizontally around acutecomb's horizontal center, match top y alignment
        src_cx = (src.xMin + src.xMax) / 2.0
        ref_cx = (ref.xMin + ref.xMax) / 2.0
        dx = round(ref_cx - src_cx)
        dy = round(ref.yMin - src.yMin)
        if src.numberOfContours > 0:
            coords = [(x + dx, y + dy) for (x, y) in src.coordinates]
            src.coordinates = GlyphCoordinates(coords)
            src.recalcBounds(glyf)
        glyf[gname] = src
        hmtx[gname] = (0, src.xMin)
        if vmtx is not None and "acutecomb" in vmtx.metrics:
            vmtx[gname] = vmtx["acutecomb"]
        add_to_unicode_cmaps(0x030B, gname)

        # Attach uni030B to the top-mark GPOS subtable that contains acutecomb
        if "GPOS" in tt:
            glyph_order_idx = {g: i for i, g in enumerate(tt.getGlyphOrder())}
            gpos = tt["GPOS"].table
            for lk in gpos.LookupList.Lookup:
                for raw_st in lk.SubTable:
                    st = raw_st.ExtSubTable if lk.LookupType == 9 else raw_st
                    if hasattr(st, "MarkCoverage") and "acutecomb" in st.MarkCoverage.glyphs:
                        # Prefer the main Latin top-mark lookup (large base count)
                        if len(st.BaseCoverage.glyphs) > 100:
                            ai = st.MarkCoverage.glyphs.index("acutecomb")
                            ref_mrec = st.MarkArray.MarkRecord[ai]
                            cx = round((src.xMin + src.xMax) / 2.0)
                            _insert_gpos_mark_anchor(
                                st,
                                glyph_order_idx,
                                gname,
                                ref_mrec.Class,
                                cx,
                                ref_mrec.MarkAnchor.YCoordinate,
                            )

    # 2. U+2028 (Line Separator) & U+2029 (Paragraph Separator)
    for cp, gname in ((0x2028, "uni2028"), (0x2029, "uni2029")):
        if cp not in cmap:
            if gname not in glyf:
                go = list(tt.getGlyphOrder())
                go.append(gname)
                tt.setGlyphOrder(go)
                glyf[gname] = Glyph()
                hmtx[gname] = (0, 0)
                if vmtx is not None:
                    vmtx[gname] = (0, 0)
            add_to_unicode_cmaps(cp, gname)


def fix_gdef_and_dotted_circle(tt: TTFont):
    """
    1. Populate GDEF GlyphClassDef with all Nonspacing Marks (Mn) and zero-width PUA combining marks.
    2. Attach dotted circle (uni25CC) as a base in GPOS mark lookups so combining marks anchor cleanly.
    """
    cmap = tt.getBestCmap()
    hmtx = tt["hmtx"]

    if "GDEF" not in tt:
        return
    gdef = tt["GDEF"].table
    if gdef.GlyphClassDef is None:
        gdef.GlyphClassDef = otTables.GlyphClassDef()
        gdef.GlyphClassDef.classDefs = {}
    class_defs = gdef.GlyphClassDef.classDefs

    for cp, gname in cmap.items():
        cat = unicodedata.category(chr(cp))
        adv, _ = hmtx[gname]
        if cat in ("Mn", "Me"):
            if adv == 0 or cat == "Me":
                class_defs[gname] = 3
        elif adv == 0 and 0xE000 <= cp <= 0xF8FF:
            # PUA zero-width combining alternates (e.g., *comb, uni0358.ss07, uni20DB.ss07)
            if "comb" in gname.lower() or ".ss07" in gname:
                class_defs[gname] = 3

    # Also ensure GPOS mark glyphs with zero width are class 3 in GDEF
    if "GPOS" in tt:
        gpos = tt["GPOS"].table
        for lk in gpos.LookupList.Lookup:
            for raw_st in lk.SubTable:
                st = raw_st.ExtSubTable if lk.LookupType == 9 else raw_st
                if hasattr(st, "MarkCoverage"):
                    for mg in st.MarkCoverage.glyphs:
                        if hmtx[mg][0] == 0:
                            class_defs[mg] = 3

    # Add uni25CC (dotted circle) base anchors to GPOS mark lookups
    if "GPOS" in tt and "uni25CC" in tt["glyf"]:
        dc = tt["glyf"]["uni25CC"]
        dc.recalcBounds(tt["glyf"])
        dc_cx = round((dc.xMin + dc.xMax) / 2.0)
        dc_top = dc.yMax
        dc_bot = dc.yMin
        glyph_order_idx = {g: i for i, g in enumerate(tt.getGlyphOrder())}

        gpos = tt["GPOS"].table
        mark_lookups = set()
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag == "mark":
                mark_lookups.update(fr.Feature.LookupListIndex)

        for idx in sorted(mark_lookups):
            lk = gpos.LookupList.Lookup[idx]
            for raw_st in lk.SubTable:
                st = raw_st.ExtSubTable if lk.LookupType == 9 else raw_st
                if not hasattr(st, "MarkCoverage") or not hasattr(st, "BaseCoverage"):
                    continue
                marks = set(st.MarkCoverage.glyphs)
                if len(st.BaseCoverage.glyphs) == 0:
                    continue
                # Determine top vs bottom anchor height from existing base anchors
                ys = [
                    anc.YCoordinate
                    for brec in st.BaseArray.BaseRecord
                    for anc in brec.BaseAnchor
                    if anc is not None
                ]
                avg_y = sum(ys) / len(ys) if ys else 0
                if marks & {"gravecomb", "acutecomb", "uni0307", "uni030C", "uni030B"}:
                    if len(st.BaseCoverage.glyphs) > 100:
                        _insert_gpos_base_anchor(st, glyph_order_idx, "uni25CC", dc_cx, dc_top)
                elif avg_y < 400:
                    _insert_gpos_base_anchor(st, glyph_order_idx, "uni25CC", dc_cx, min(0, dc_bot))
                else:
                    _insert_gpos_base_anchor(st, glyph_order_idx, "uni25CC", dc_cx, dc_top)


def fix_vert_and_vrt2(tt: TTFont):
    """
    Merge 'vert' lookups into 'vrt2' and remove 'vert' from GSUB per OpenType spec
    ('vrt2' is a superset of 'vert' and both must not coexist in GSUB).
    """
    if "GSUB" not in tt:
        return
    gsub = tt["GSUB"].table
    feat_records = gsub.FeatureList.FeatureRecord

    vert_lookups = []
    vrt2_indices = []
    vert_indices = set()
    for i, fr in enumerate(feat_records):
        if fr.FeatureTag == "vert":
            vert_indices.add(i)
            vert_lookups.extend(fr.Feature.LookupListIndex)
        elif fr.FeatureTag == "vrt2":
            vrt2_indices.append(i)

    if not vert_indices or not vrt2_indices:
        return

    # Merge vert lookups into all vrt2 feature records
    for i in vrt2_indices:
        merged = sorted(set(feat_records[i].Feature.LookupListIndex) | set(vert_lookups))
        feat_records[i].Feature.LookupListIndex = merged
        feat_records[i].Feature.LookupCount = len(merged)

    # Rebuild FeatureList without 'vert' and remap ScriptList indices
    old_to_new = {}
    new_records = []
    for old_i, fr in enumerate(feat_records):
        if old_i in vert_indices:
            continue
        old_to_new[old_i] = len(new_records)
        new_records.append(fr)

    primary_vrt2_new = old_to_new[vrt2_indices[0]]
    gsub.FeatureList.FeatureRecord = new_records
    gsub.FeatureList.FeatureCount = len(new_records)

    def remap_langsys(langsys):
        if langsys is None:
            return
        if langsys.ReqFeatureIndex != 0xFFFF:
            langsys.ReqFeatureIndex = old_to_new.get(langsys.ReqFeatureIndex, 0xFFFF)
        new_fi = []
        saw_vert = False
        for idx in langsys.FeatureIndex:
            if idx in vert_indices:
                saw_vert = True
                continue
            if idx in old_to_new:
                new_fi.append(old_to_new[idx])
        if saw_vert and primary_vrt2_new not in new_fi:
            new_fi.append(primary_vrt2_new)
        langsys.FeatureIndex = sorted(set(new_fi))
        langsys.FeatureCount = len(langsys.FeatureIndex)

    for srec in gsub.ScriptList.ScriptRecord:
        remap_langsys(srec.Script.DefaultLangSys)
        for lrec in srec.Script.LangSysRecord:
            remap_langsys(lrec.LangSys)


def fix_cjk_vertical_metrics(tt: TTFont, win_ascent: int, win_descent: int):
    """
    Align OS/2, hhea, and BASE tables with Google Fonts CJK vertical metrics specification:
    - OS/2.fsSelection bit 7 (USE_TYPO_METRICS) and bit 8 (WWS) enabled.
    - OS/2.usWinAscent / usWinDescent set to true family glyph bounding extents (prevent clipping).
    - OS/2.sTypoAscender / sTypoDescender and hhea.ascent / descent aligned for CJK.
    - BASE table includes horizontal/vertical 'idtp' and compliant vertical 'icft'.
    """
    upem = tt["head"].unitsPerEm  # 2048
    os2 = tt["OS/2"]
    hhea = tt["hhea"]

    # Google Fonts CJK vertical metrics (UPEM=2048):
    # sTypoAscender=1984 (within [1904, 2007] and matching original Gen Interface JP),
    # sTypoDescender=-400 (within [-451, -348])
    typo_asc = 1984
    typo_desc = -400
    os2.sTypoAscender = typo_asc
    os2.sTypoDescender = typo_desc
    os2.sTypoLineGap = 0

    hhea.ascent = typo_asc
    hhea.descent = typo_desc
    hhea.lineGap = 0

    os2.usWinAscent = int(win_ascent)
    os2.usWinDescent = int(win_descent)

    # Enable USE_TYPO_METRICS (bit 7 = 0x80) and WWS (bit 8 = 0x100)
    os2.fsSelection |= 0x0080 | 0x0100

    # Fix BASE table: add 'idtp' to HorizAxis & VertAxis and calibrate VertAxis 'icft'
    if "BASE" in tt:
        base = tt["BASE"].table
        horiz_idtp = round(upem * 0.88)  # 1802 (ideo -246 + 2048 = 1802)
        vert_idtp = upem                 # 2048
        # Fontspector expects vertical icft ≈ 1820..1839 (around 89.5% of UPEM)
        vert_icft = round(upem * 0.895)  # 1833

        for axis_name, idtp_val, new_icft in (
            ("HorizAxis", horiz_idtp, None),
            ("VertAxis", vert_idtp, vert_icft),
        ):
            ax = getattr(base, axis_name, None)
            if ax is None or ax.BaseTagList is None:
                continue
            tags = list(ax.BaseTagList.BaselineTag)
            if "idtp" not in tags:
                # Insert 'idtp' in alphabetical tag order
                new_tags = sorted(tags + ["idtp"])
                insert_idx = new_tags.index("idtp")
                ax.BaseTagList.BaselineTag = new_tags
                ax.BaseTagList.BaseTagCount = len(new_tags)
                for srec in ax.BaseScriptList.BaseScriptRecord:
                    bv = srec.BaseScript.BaseValues
                    if bv is None:
                        continue
                    if bv.DefaultIndex >= insert_idx:
                        bv.DefaultIndex += 1
                    bc = otTables.BaseCoord()
                    bc.Format = 1
                    bc.Coordinate = idtp_val
                    bv.BaseCoord.insert(insert_idx, bc)
                    bv.BaseCount = len(bv.BaseCoord)

            # Update VertAxis icft if requested
            if new_icft is not None and "icft" in ax.BaseTagList.BaselineTag:
                icft_idx = ax.BaseTagList.BaselineTag.index("icft")
                for srec in ax.BaseScriptList.BaseScriptRecord:
                    bv = srec.BaseScript.BaseValues
                    if bv is not None and icft_idx < len(bv.BaseCoord):
                        bv.BaseCoord[icft_idx].Coordinate = new_icft


def update_name_table(tt: TTFont, weight_name: str):
    """
    Update name table and OS/2 metadata for 'Nonna UD Gen Sans' in compliance with
    SIL OFL 1.1 and Google Fonts Fontspector profile:
    - Single-line copyright notice matching Google Fonts format (full upstream attribution
      is preserved in OFL.txt, AUTHORS.txt, FONTLOG.txt, and TRADEMARKS.md).
    - No line breaks in name table entries.
    - Required nameID=9 (Designer) included; Description <= 200 chars.
    - Removes redundant nameID 16/17 for basic Regular/Bold 2-weight family.
    """
    tt["head"].fontRevision = 2.2
    tt["OS/2"].fsType = 0
    tt["OS/2"].achVendID = "NONE"

    name_tbl = tt["name"]
    family = "Nonna UD Gen Sans"
    ps_name = f"NonnaUDGenSans-{weight_name}"
    full_name = f"{family} {weight_name}"
    version = "Version 2.200"
    unique_id = f"2.200;NONE;{ps_name}"

    copyright_str = (
        "Copyright 2026 The Nonna UD Gen Sans Project Authors "
        "(https://github.com/negxkuniklo/Nonna-UD-Gen-Sans)"
    )
    trademark_str = (
        "Source is a trademark of Adobe in the United States and/or other countries. "
        "Inter is a trademark of rsms."
    )
    manufacturer_str = "Nonna UD Gen Sans Project"
    designer_str = "Nonna Negkuniklo, Yamato Iizuka, Rasmus Andersson, Ryoko Nishizuka"
    description_str = (
        "Universal Design Japanese and Esperanto sans-serif based on Gen Interface JP, "
        "with enlarged kana dakuten, disambiguated I/l/1/0, open apertures, and clear Esperanto diacritics."
    )
    license_str = (
        "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
        "This license is available with a FAQ at: https://openfontlicense.org"
    )
    license_url = "https://openfontlicense.org"

    updates_en = {
        0: copyright_str,
        1: family,
        2: weight_name,
        3: unique_id,
        4: full_name,
        5: version,
        6: ps_name,
        7: trademark_str,
        8: manufacturer_str,
        9: designer_str,
        10: description_str,
        13: license_str,
        14: license_url,
    }
    updates_ja = {
        1: family,
        2: weight_name,
        4: full_name,
    }

    # Remove redundant/stale entries (vendor URL 11, unnecessary 16/17 for Regular/Bold)
    name_tbl.names = [r for r in name_tbl.names if r.nameID not in (11, 16, 17)]

    for nid, val in updates_en.items():
        name_tbl.setName(val, nid, 3, 1, 0x0409)
    for nid, val in updates_ja.items():
        name_tbl.setName(val, nid, 3, 1, 0x0411)

    # Recalculate OS/2 xAvgCharWidth accurately
    tt["OS/2"].recalcAvgCharWidth(tt)


# ---------------------------------------------------------------------------
# Main build pipeline
# ---------------------------------------------------------------------------

def _measure_font_extents(tt: TTFont) -> tuple[int, int]:
    """Compute true (max_y, max_neg_y) across all glyphs in the font."""
    glyf = tt["glyf"]
    y_max = 0
    y_min = 0
    for gname in tt.getGlyphOrder():
        g = glyf[gname]
        if g.numberOfContours != 0:
            g.recalcBounds(glyf)
            if g.yMax > y_max:
                y_max = g.yMax
            if g.yMin < y_min:
                y_min = g.yMin
    return int(y_max), int(-y_min)


def build_variant(src_dir: Path, src_filename: str, weight_name: str, is_bold: bool) -> TTFont:
    src_path = src_dir / src_filename
    print(f"\nBuilding NonnaUDGenSans-{weight_name} from {src_path.name} ...")
    tt = TTFont(str(src_path))

    print("  [1/12] Freezing Inter UD alternates (0, 6, 9, I, l) ...")
    freeze_ud_features(tt)

    print("  [2/12] Adding base serif to numeral 1 ...")
    add_base_to_one(tt, is_bold)

    print("  [3/12] Extending lowercase ascenders (h, b, d, k, l) ...")
    extend_ascenders(tt, is_bold, delta=105)

    print("  [4/12] Enlarging & lengthening lowercase l tail ...")
    enhance_l_tail(tt, is_bold)

    print("  [5/12] Enlarging & lengthening j / ĵ tail ...")
    enhance_j_tail(tt, is_bold)

    print("  [6/12] Enlarging lowercase f upper hook curve ...")
    enhance_f_curve(tt, is_bold)

    print("  [7/12] Adding diagonal slash to fullwidth zero (０) ...")
    add_slash_to_fullwidth_zero(tt, is_bold)

    print("  [8/12] Enlarging Q tail ...")
    enlarge_Q_tail(tt, is_bold)

    print("  [9/12] Widening apertures (3, C, c, G, e, 5, s, S, ３, ６, ９, Ｃ) ...")
    widen_apertures(tt, is_bold)

    print("  [10/12] Enlarging Esperanto hats (Ĉ ĉ Ĝ ĝ Ĥ ĥ Ĵ ĵ Ŝ ŝ Ŭ ŭ) & kana dakuten ...")
    enlarge_esperanto_hats(tt, is_bold)
    process_kana_dakuten(tt, is_bold)

    print("  [11/12] Applying Google Fonts QA fixes (space, U+030B, GDEF/GPOS, vrt2) ...")
    fix_space_glyph(tt)
    add_missing_required_glyphs(tt)
    fix_gdef_and_dotted_circle(tt)
    fix_vert_and_vrt2(tt)

    print("  [12/12] Updating name table & OS/2 metadata ...")
    update_name_table(tt, weight_name)
    return tt


def export_ufoz_source(ttf_path: Path, ufoz_path: Path, weight_name: str):
    """Export an editable .ufoz source (with sanitized features.fea) from a built TTF."""
    import extractor
    import ufoLib2

    print(f"  Exporting editable UFOZ source: {ufoz_path.name} ...")
    ufo = ufoLib2.Font()
    extractor.extractUFO(
        str(ttf_path),
        ufo,
        doGlyphs=True,
        doInfo=True,
        doKerning=False,
        doFeatures=False,
    )

    tt = TTFont(str(ttf_path))
    has_mgs = "GDEF" in tt and getattr(tt["GDEF"].table, "MarkGlyphSetsDef", None) is not None
    if not has_mgs:
        for tag in ("GSUB", "GPOS"):
            if tag in tt:
                for lk in tt[tag].table.LookupList.Lookup:
                    if lk.LookupFlag & 0x0010:
                        lk.LookupFlag &= ~0x0010
                        if hasattr(lk, "MarkFilteringSet"):
                            delattr(lk, "MarkFilteringSet")
    try:
        from fontFeatures.ttLib import unparse
        fea_lines = unparse(tt).asFea().splitlines()
        cleaned = [ln for ln in fea_lines if "[]" not in ln]
        ufo.features.text = "\n".join(cleaned) + "\n"
    except Exception as exc:
        print(f"  Warning: skipped features.fea extraction ({type(exc).__name__}: {exc})")

    ufo.info.familyName = "Nonna UD Gen Sans"
    ufo.info.styleName = weight_name
    ufo.info.styleMapFamilyName = "Nonna UD Gen Sans"
    ufo.info.styleMapStyleName = "regular" if weight_name == "Regular" else "bold"
    ufo.info.versionMajor = 2
    ufo.info.versionMinor = 200
    ufo.info.openTypeOS2WeightClass = 400 if weight_name == "Regular" else 700
    ufo.save(str(ufoz_path), structure="zip", overwrite=True)
    print(f"  Saved: {ufoz_path}")


def main():
    parser = argparse.ArgumentParser(description="Build Nonna UD Gen Sans (Regular & Bold)")
    parser.add_argument(
        "--src-dir",
        help="Path to directory containing GenInterfaceJP-Regular.ttf and GenInterfaceJP-Bold.ttf",
    )
    parser.add_argument(
        "--export-ufoz",
        action="store_true",
        help="Also export editable .ufoz source archives into sources/",
    )
    args = parser.parse_args()

    src_dir = ensure_source_dir(args.src_dir)
    TTF_OUT_DIR.mkdir(parents=True, exist_ok=True)
    WOFF2_OUT_DIR.mkdir(parents=True, exist_ok=True)

    variants = [
        ("GenInterfaceJP-Regular.ttf", "Regular", False),
        ("GenInterfaceJP-Bold.ttf", "Bold", True),
    ]
    built = [(w, build_variant(src_dir, fn, w, b)) for fn, w, b in variants]

    # Measure family-wide vertical extents (satisfies family/vertical_metrics & family/win_ascent_and_descent)
    extents = {w: _measure_font_extents(tt) for w, tt in built}
    fam_win_asc = max(e[0] for e in extents.values())
    fam_win_desc = max(e[1] for e in extents.values())
    print(f"\nVertical extents per weight: {extents} -> family winAscent={fam_win_asc}, winDescent={fam_win_desc}")

    for weight_name, tt in built:
        fix_cjk_vertical_metrics(tt, fam_win_asc, fam_win_desc)
        ttf_path = TTF_OUT_DIR / f"NonnaUDGenSans-{weight_name}.ttf"
        woff2_path = WOFF2_OUT_DIR / f"NonnaUDGenSans-{weight_name}.woff2"
        tt.flavor = None
        tt.save(str(ttf_path))
        print(f"  Saved: {ttf_path}")
        tt.flavor = "woff2"
        tt.save(str(woff2_path))
        print(f"  Saved: {woff2_path}")
        if args.export_ufoz:
            ufoz_path = REPO_ROOT / "sources" / f"NonnaUDGenSans-{weight_name}.ufoz"
            export_ufoz_source(ttf_path, ufoz_path, weight_name)

    print("\nBuild complete!")


if __name__ == "__main__":
    main()
