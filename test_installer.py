"""Tests independent of copyrighted third-party font data."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
import setup_core as core

class InstallerTests(unittest.TestCase):
    def test_wrong_inputs_and_browse_name(self):
        with tempfile.TemporaryDirectory() as td:
            invalid=Path(td)/"renamed.ttf"
            invalid.write_bytes(b"Not a font")
            self.assertFalse(core.assess_source(invalid)[0])
            # A valid but unrelated synthetic TrueType font must also be rejected.
            b=FontBuilder(1000,isTTF=True)
            b.setupGlyphOrder([".notdef","A"])
            b.setupCharacterMap({65:"A"})
            glyphs={n:TTGlyphPen(None).glyph() for n in [".notdef","A"]}
            b.setupGlyf(glyphs)
            b.setupHorizontalMetrics({n:(500,0) for n in glyphs})
            b.setupHorizontalHeader(ascent=800,descent=-200)
            b.setupNameTable({"familyName":"Synthetic Test","styleName":"Regular","uniqueFontIdentifier":"Synthetic Test","fullName":"Synthetic Test","psName":"Synthetic-Test"})
            b.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200)
            b.setupPost()
            b.save(invalid)
            self.assertFalse(core.assess_source(invalid)[0])
            self.assertFalse(core.is_target_font(invalid))

    def test_auto_finder_checks_metadata_even_renamed(self):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            p=folder/'font123.ttf'
            p.write_bytes(b'font')
            finder=core.SourceFinder()
            with patch.object(core,"registry_font_paths",return_value=[]), patch.object(core,"system_fonts_dir",return_value=folder), patch.object(core,"user_fonts_dir",return_value=folder), patch.object(core,"assess_source",return_value=(True,"match")) as check:
                self.assertEqual(finder.find(),p)
                self.assertEqual(finder.find(),p)
                check.assert_called_once()

    def test_detects_new_font_on_repeat_scan(self):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            finder=core.SourceFinder()
            with patch.object(core,"registry_font_paths",return_value=[]), patch.object(core,"system_fonts_dir",return_value=folder), patch.object(core,"user_fonts_dir",return_value=folder), patch.object(core,"assess_source",return_value=(True,"match")):
                self.assertIsNone(finder.find())
                p=folder/'K010.ttf'; p.write_bytes(b"font")
                self.assertEqual(finder.find(),p)

    def test_no_unrelated_download_urls(self):
        self.assertEqual(core.GOV_PRIMARY,"https://rajsmsa.nic.in/public/HindiFont.aspx")
        self.assertEqual(core.GOV_FALLBACK,"https://bpssc.bihar.gov.in/HFonts.htm")

if __name__=="__main__": unittest.main()
