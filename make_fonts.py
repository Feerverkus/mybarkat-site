#!/usr/bin/env python3
"""Builds the web fonts for mybarkat.com into src/fonts (run once; needs fonttools, brotli and the @fontsource-variable Anek packages)."""
import os, sys, importlib.util
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
V = sys.argv[1] if len(sys.argv) > 1 else 'node_modules/@fontsource-variable/'
O = 'src/fonts/'; os.makedirs(O, exist_ok=True)
LIM = {'wght': (400, 800), 'wdth': (100, 120)}
def load(src):
    f = TTFont(src); axes = {a.axisTag for a in f['fvar'].axes} if 'fvar' in f else set()
    if axes: f = instancer.instantiateVariableFont(f, {k: v for k, v in LIM.items() if k in axes})
    f.flavor = None; f.save('/tmp/_f.ttf'); return TTFont('/tmp/_f.ttf')
def out(src, name, unicodes=None, text=None, shaped=None):
    f = load(src)
    if shaped:   # keep only the glyphs these exact lines use after shaping (tiny file for a few words)
        import uharfbuzz as hb
        face = hb.Face(open('/tmp/_f.ttf', 'rb').read()); font = hb.Font(face); gids = set()
        for line in shaped:
            buf = hb.Buffer(); buf.add_str(line); buf.guess_segment_properties(); hb.shape(font, buf, {})
            gids |= {g.codepoint for g in buf.glyph_infos}
        opt = subset.Options(); opt.layout_features = ['*']; opt.layout_closure = False; opt.notdef_outline = True
        s = subset.Subsetter(opt); s.populate(glyphs=[f.getGlyphName(g) for g in gids], text=''.join(shaped)); s.subset(f)
    elif unicodes or text:
        opt = subset.Options(); opt.layout_features = ['*']; opt.notdef_outline = True
        s = subset.Subsetter(opt); s.populate(unicodes=unicodes or [], text=text or ''); s.subset(f)
    f.flavor = 'woff2'; f.save(O + name); print(name, os.path.getsize(O + name))
if __name__ == '__main__':
    sys.path.insert(0, os.getcwd()); spec = importlib.util.spec_from_file_location('b', 'build.py'); b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
    lines = sorted({t for L in b.LANGS.values() for t in (L.get('hi_line'), L.get('final_hi')) if t} | {'हिन्दी'})
    out(V + 'anek-latin/files/anek-latin-latin-wdth-normal.woff2', 'anek-latin.woff2')
    out(V + 'anek-latin/files/anek-latin-latin-ext-wdth-normal.woff2', 'anek-rs.woff2', unicodes=[0x20B9, 0x20BD])
    out(V + 'anek-devanagari/files/anek-devanagari-devanagari-wght-normal.woff2', 'anek-deva.woff2')
    out(V + 'anek-malayalam/files/anek-malayalam-malayalam-wght-normal.woff2', 'anek-mlym.woff2')
    out(V + 'anek-devanagari/files/anek-devanagari-devanagari-wght-normal.woff2', 'tag-deva.woff2', shaped=lines)
    out(V + 'anek-malayalam/files/anek-malayalam-malayalam-wght-normal.woff2', 'tag-mlym.woff2', shaped=['മലയാളം'])
    out('node_modules/@fontsource/noto-naskh-arabic/files/noto-naskh-arabic-arabic-700-normal.woff2', 'tag-naskh.woff2', text='اردو')
