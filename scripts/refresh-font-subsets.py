"""Refresh reading fonts and PDF supplement from official local source fonts.
Usage: python scripts/refresh-font-subsets.py SourceHanSerifTC-Regular.otf NotoSansTC.ttf
Requires fonttools[woff] and brotli. Source fonts are not stored in the repository.
"""
from pathlib import Path
import json, sys
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
serif_path, sans_path = map(Path, sys.argv[1:])
articles = [json.loads(p.read_text()) for p in (ROOT/'data/articles').glob('article-*.json')]
# Include interface and commentary, so fonts work in every reading mode.
web_text = ''.join(p.read_text() for p in [ROOT/'index.html', *sorted((ROOT/'data/articles').glob('*.json'))])
web_codes = {ord(c) for c in web_text}
# Preserve the previously supported web glyphs as well.
for filename in ['source-han-serif-tc.woff2', 'source-han-sans-tc.woff2']:
    web_codes.update(TTFont(ASSETS/filename).getBestCmap())
pdf_text = ' 0123456789/' + ''.join(a['title']+a['author']+''.join(p['text'] for p in a['paragraphs']) for a in articles)
pdf_codes = {ord(c) for c in pdf_text if c not in '\r\n\t'}
primary_codes = set(TTFont(ASSETS/'source-han-serif-tc.ttf').getBestCmap())
# Retain the existing PDF supplement's supported characters.
pdf_extra = (pdf_codes-primary_codes) | set(TTFont(ASSETS/'source-han-serif-tc-fallback.ttf').getBestCmap())

def rename(font, family, ps):
    font['name'].names = []
    for nid, val in {1:family,2:'Regular',3:ps+'-20261202',4:family+' Regular',6:ps}.items():
        font['name'].setName(val,nid,3,1,0x409)
    font['name'].setName('Derived from Source Han Serif / Noto Sans TC; SIL Open Font License 1.1.',13,3,1,0x409)

def web_subset(font,codes,family,ps,path):
    opts=subset.Options(); opts.flavor='woff2'; opts.desubroutinize=True
    worker=subset.Subsetter(options=opts);worker.populate(unicodes=codes);worker.subset(font)
    rename(font,family,ps);font.flavor='woff2';font.save(path)
    return set(font.getBestCmap())

serif = TTFont(serif_path)
serif_cmap = serif.getBestCmap()
missing = pdf_extra-set(serif_cmap)-{0xfffd}
if missing: raise ValueError('Source font lacks: '+''.join(chr(c) for c in sorted(missing)))
# Convert only the supplemental CFF outlines to TrueType for existing PDF export.
selected={c:serif_cmap[c] for c in pdf_extra if c in serif_cmap}
glyph_order=['.notdef',*sorted(set(selected.values()))]
if 0xfffd in pdf_extra:
    glyph_order.append('replacement');selected[0xfffd]='replacement'
glyph_set=serif.getGlyphSet();glyf={};metrics={}
for name in glyph_order:
    pen=TTGlyphPen(None)
    if name=='replacement':
        # Explicitly preserve the source document's replacement character.
        # A diamond with a central opening makes this visibly distinct from an inferred character.
        for contour in [[(500,-100),(1000,400),(500,900),(0,400)],[(500,150),(250,400),(500,650),(750,400)]]:
            pen.moveTo(contour[0])
            for point in contour[1:]:pen.lineTo(point)
            pen.closePath()
        metrics[name]=(1000,0)
    else:
        glyph_set[name].draw(Cu2QuPen(pen,max_err=1.0,reverse_direction=True))
        metrics[name]=serif['hmtx'][name]
    glyf[name]=pen.glyph()
units=serif['head'].unitsPerEm
builder=FontBuilder(units,isTTF=True)
builder.setupGlyphOrder(glyph_order);builder.setupCharacterMap(selected)
builder.setupGlyf(glyf);builder.setupHorizontalMetrics(metrics)
builder.setupHorizontalHeader(ascent=serif['hhea'].ascent,descent=serif['hhea'].descent)
builder.setupNameTable({'familyName':'ReadMaud Source Serif Supplement','styleName':'Regular','uniqueFontIdentifier':'ReadMaudSourceSerifSupplement-20261202','fullName':'ReadMaud Source Serif Supplement','psName':'ReadMaudSourceSerifSupplement'})
builder.setupOS2(sTypoAscender=serif['OS/2'].sTypoAscender,sTypoDescender=serif['OS/2'].sTypoDescender,usWinAscent=serif['OS/2'].usWinAscent,usWinDescent=serif['OS/2'].usWinDescent)
builder.setupPost();builder.setupMaxp()
builder.font['name'].setName('Source Han Serif; SIL Open Font License 1.1. See SourceHanSerif-LICENSE.txt.',13,3,1,0x409)
builder.save(ASSETS/'source-han-serif-tc-fallback.ttf')
serif_codes=web_subset(TTFont(serif_path),web_codes,'ReadMaud Source Serif','ReadMaudSourceSerif',ASSETS/'source-han-serif-tc.woff2')
sans=TTFont(sans_path)
if 'fvar' in sans:sans=instantiateVariableFont(sans,{'wght':400},inplace=True)
sans_codes=web_subset(sans,web_codes,'ReadMaud Source Sans','ReadMaudSourceSans',ASSETS/'source-han-sans-tc.woff2')
fallback_codes=(web_codes-sans_codes)&serif_codes
ranges=','.join(f'U+{c:X}' for c in sorted(fallback_codes))
css_path=ROOT/'reader-pages.css';css=css_path.read_text()
import re
css=re.sub(r'(@font-face\{font-family:"ReadMaud Source Sans Fallback";[^}]*unicode-range:)[^}]+',lambda m:m[1]+ranges,css)
css_path.write_text(css)
assert not pdf_codes-(primary_codes|set(selected))
print(f'PDF supplement: {len(selected)} characters; serif web: {len(serif_codes)}; sans web: {len(sans_codes)}; sans fallback: {len(fallback_codes)}')
