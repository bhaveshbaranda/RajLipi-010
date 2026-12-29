"""Verify RajLipi local build against an authorized source font."""
import argparse
from fontTools.ttLib import TTFont

def verify(source_path, generated_path):
    source = TTFont(source_path)
    result = TTFont(generated_path)
    for tag, fields in {
        "head": ["unitsPerEm"], "hhea": ["ascent", "descent", "lineGap"],
        "OS/2": ["sTypoAscender","sTypoDescender","sTypoLineGap","usWinAscent","usWinDescent","fsType"],
    }.items():
        for field in fields:
            assert getattr(source[tag],field) == getattr(result[tag],field), (tag,field)
    for glyph in source.getGlyphOrder():
        assert source["hmtx"][glyph] == result["hmtx"][glyph], glyph
        sc, se, _ = source["glyf"][glyph].getCoordinates(source["glyf"])
        rc, re, _ = result["glyf"][glyph].getCoordinates(result["glyf"])
        assert list(sc) == list(rc) and se == re, glyph
    assert {"GSUB", "GPOS", "GDEF"}.issubset(result.keys())
    assert result["name"].getDebugName(1) == "RajLipi 010"
    cmap = result.getBestCmap()
    assert cmap[0x007C] == cmap[0x0964]
    print(f"PASS: {len(source.getGlyphOrder())} source glyphs, metrics, shaping tables, font name and danda alias")
    print(f"Mapped Unicode entries: {len(cmap)}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("generated")
    args = p.parse_args()
    verify(args.source, args.generated)
