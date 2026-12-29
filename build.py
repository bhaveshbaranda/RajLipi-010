from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables._g_l_y_f import Glyph
from pathlib import Path
import unicodedata,sys
if len(sys.argv)!=3:
    raise SystemExit('Usage: python build.py original.ttf output.ttf')
src=Path(sys.argv[1])
out=Path(sys.argv[2])
f=TTFont(src)
source_cmap=f.getBestCmap().copy()
order=f.getGlyphOrder()[:]
glyphset=f.getGlyphSet()
hmtx=f['hmtx'].metrics
mapping={}
legacy={}
def addglyph(name,seq, cmap_char=None):
    names=[source_cmap[ord(c)] for c in seq]
    # Compose without redrawing source contours. Source widths determine each position.
    if len(names)==1:
        # preserve original hinting and glyph outline by copying
        import copy
        g=copy.deepcopy(f['glyf'][names[0]])
        metric=hmtx[names[0]]
    else:
        pen=TTGlyphPen(glyphset)
        dx=0
        for n in names:
            pen.addComponent(n,(1,0,0,1,dx,0))
            dx+=hmtx[n][0]
        g=pen.glyph()
        g.recalcBounds(f['glyf'])
        metric=(dx,g.xMin if hasattr(g,'xMin') else 0)
    f['glyf'][name]=g
    hmtx[name]=metric
    order.append(name)
    if cmap_char:
        mapping[ord(cmap_char)]=name
        legacy[cmap_char]=seq
    return name
def uni(c,s):
    return addglyph('uni%04X'%ord(c),s,c)
# Core Devanagari letters.
vowels=dict(zip('अआइईउऊऋएऐओऔ',['v','vk','b','bZ','m','Å','_',',',',s','vks','vkS']))
cons=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',['d','[k','x','?k','³','p','N','t','>','¥','V','B','M','<','.k','r','Fk','n','/k','u','i','Q','c','Hk','e',';','j','y','o',"'k",'"k','l','g','G']))
marks={'ँ':'¡','ं':'a','ः':'%','़':'+','ा':'k','ि':'f','ी':'h','ु':'q','ू':'w','ृ':'`','े':'s','ै':'S','ो':'ks','ौ':'kS','्':'~','ॅ':'W','ॉ':'‚'}
for c,s in (vowels|cons|marks).items(): uni(c,s)
# Additional common vowels and punctuation.
for c,s in {'ऑ':'v‚','ऍ':',W','।':'A','॥':'AA','०':'å','१':'ƒ','२':'„','३':'…','४':'†','५':'‡','६':'ˆ','७':'‰','८':'Š','९':'‹','ऽ':'·','॰':'ñ'}.items():

    uni(c,s)
# Map ASCII vertical bar to the same outline and metrics as Unicode danda.
mapping[0x007C]=mapping[0x0964]
# Common punctuation backed by the original font. The original legacy
# percent key is a colon; do NOT map that to Unicode percent.
for c,seq in {**{str(i):str(i) for i in range(10)},' ':' ','\u00a0':'\u00a0','!':'!',',':']',';':'(',':':'%','.':'-','-':'&','/':'@','?':'\\','(':'¼',')':'½','{':'¿','}':'À','+':'$','=':'¾','÷':'»','–':'&','—':'&','‘':'^','’':'*','“':'Þ','”':'ß','•':'Û',chr(39):'*',chr(34):'ß','‐':'&','−':'&'}.items():
    mapping[ord(c)]=source_cmap[ord(seq)]
# Half forms. Only verified/recognizable existing forms used.
half={'क':'D','ख':'[','ग':'X','घ':'?','च':'P','ज':'T','ण':'.','त':'R','थ':'F','ध':'/','न':'U','प':'I','ब':'C','भ':'H','म':'E','ल':'Y','व':'O','श':"'",'ष':'"','स':'L','य':'¸','फ':'¶'}
# Nukta letters form composition with legacy marks. 
nukta_bases={'क़':'क','ख़':'ख','ग़':'ग','ज़':'ज','ड़':'ड','ढ़':'ढ','फ़':'फ','य़':'य','ऱ':'र','ऩ':'न','ऴ':'ळ'}
nukta_seq={c:cons[b]+'+' for c,b in nukta_bases.items()}
nukta_seq['ख़']='[+k'
for c,b in nukta_bases.items(): uni(c,nukta_seq[c])
cons.update(nukta_seq)
for c,b in nukta_bases.items():
    if b in half: half[c]=half[b]+'+'
def U(c): return mapping[ord(c)]
vir=U('्')
half_g={c:addglyph(f'half{ord(c):04X}',s) for c,s in half.items()}
# Standalone glyphs for contextual substitutions.
reph=addglyph('reph','Z')
# legacy rakar marks composed into original base positions
rakars={}
for c,s in cons.items():
    if c=='र': continue
    rs={'क':'Ø','त':'=','द':'æ','प':'Á','श':'J','ह':'ºz','ट':'Vª','ड':'Mª','ढ':'<ª','फ':'Ý','ख':'£','क़':'Ø+','ख़':'£+','फ़':'Ý+'}.get(c,s+'z')
    rakars[c]=addglyph(f'rakar{ord(c):04X}',rs)
# Legacy direct ligature outlines. 
ligatures={'क्ष':'{k','त्र':'=','ज्ञ':'K','श्र':'J','क्त':'Dr','त्त':'Ùk','द्ध':')','द्व':'}','द्य':'|','ह्न':'à','ह्य':'á','ह्म':'ã','हृ':'â','द्र':'æ','क्र':'Ø','प्र':'Á','फ्र':'Ý','रु':'#','रू':':','दृ':'–','कृ':'—','न्न':'é','द्द':'í','ट्ट':'ê','ट्ठ':'ë','ड्ड':'ì','ड्ढ':'ï','ठ्ठ':'ð','छ्य':'Nî','ट्य':'Vî','ठ्य':'Bî','ड्य':'Mî','ढ्य':'<î'}
# Some extended shapes are ambiguous across Kruti Dev versions. Retain known forms only.

lig_g={s:addglyph('lig_'+ '_'.join(f'{ord(c):04X}' for c in s),v) for s,v in ligatures.items()}
# Original stand-alone half conjuncts (no vertical stem).
akhn_half={seq:addglyph('halfLig_'+'_'.join('%04X'%ord(c) for c in seq),src)
           for seq,src in {'क्ष':'{','त्र':'«'}.items()}
# These common half+base combinations should be joined AFTER half/rakar
# formation, so that longer sequences such as क्त्र are not split early.
late_ligatures={'क्त','त्त','न्न'}
# If a preformed conjunct is followed by another rakar, preserve the
# conjunct and append the original below-base RA design rather than split it.
lig_rakar={}
for seq,src in ligatures.items():
    if '्' in seq and seq not in late_ligatures:
        g=addglyph('ligRakar_'+'_'.join('%04X'%ord(c) for c in seq),src+'z')
        lig_rakar[lig_g[seq]]=g
        if seq.endswith('्र') and seq[0] in rakars:
            lig_rakar[rakars[seq[0]]]=g
# Build explicit spacing/non-spacing classes and anchor positions.
# Kruti legacy marks have negative side bearings: place their origins at the
# preceding base's advance, exactly as in the original visual string.
mark_above=[U(c) for c in 'ँंेैॅ']+[reph]
mark_below=[U(c) for c in '़ुूृ्']
legacy_mark_adv={g:hmtx[g][0] for g in mark_above+mark_below}
for g in mark_above+mark_below:
    hmtx[g]=(0,hmtx[g][1])
# Old Indic engines implement below-base RA via blwf and vatu.
rakar_mark=addglyph('rakar_mark','z')
legacy_mark_adv[rakar_mark]=hmtx[rakar_mark][0]
hmtx[rakar_mark]=(0,hmtx[rakar_mark][1])
mark_below.append(rakar_mark)
# Zero-width join controls used in Unicode shaping.
for cp in [0x200C,0x200D,0x200B]:
    name='uni%04X'%cp
    f['glyf'][name]=Glyph()
    hmtx[name]=(0,0)
    order.append(name);mapping[cp]=name
# Dotted circle for isolated combining characters.
# Construct from original dot outline; not from the reference font.
import math
pen=TTGlyphPen(None)
for i in range(8):
    x=275+155*math.cos(2*math.pi*i/8)
    y=330+155*math.sin(2*math.pi*i/8)
    x=round(x);y=round(y);r=22
    pen.moveTo((x+r,y));pen.qCurveTo((x+r,y+r),(x,y+r));pen.qCurveTo((x-r,y+r),(x-r,y))
    pen.qCurveTo((x-r,y-r),(x,y-r));pen.qCurveTo((x+r,y-r),(x+r,y));pen.closePath()
g=pen.glyph();g.recalcBounds(f['glyf'])
f['glyf']['uni25CC']=g;hmtx['uni25CC']=(550,g.xMin);order.append('uni25CC');mapping[0x25CC]='uni25CC'
# Provide generic fallback ligatures for software that handles OpenType but
# fails to invoke the specialized Indic shaper. Do not apply these to deva.
generic_i={c:addglyph('genericI%04X'%ord(c),'f'+seq) for c,seq in cons.items()}
generic_vir={c:addglyph('explicitVir%04X'%ord(c),seq+'~') for c,seq in cons.items()}
generic_conj={}
for c,g in rakars.items():
    generic_conj[c+'्र']=g
for seq,g in lig_g.items():
    if '्' in seq:generic_conj[seq]=g
# Register all script systems and build separate feature lookups.
features=['languagesystem DFLT dflt;','languagesystem deva dflt;','languagesystem dev2 dflt;']
def feature(tag,rules,scripts=('deva','dev2')):
    if rules:
        # Define lookup outside feature to avoid accidental default registration.
        lookup='L_'+tag
        lines=['lookup '+lookup+' {']+rules+['} '+lookup+';','feature '+tag+' {']
        for script in scripts:
            lines+=['script '+script+';','language dflt;','lookup '+lookup+';']
        lines+=['} '+tag+';'];features.append('\n'.join(lines))
# DFLT fallback only (word processors outside Indic shaping).
fallback=[f'sub {" ".join(U(c) for c in seq)} by {g};' for seq,g in generic_conj.items()]
fallback += [f'sub {U(c)} {U("ि")} by {g};' for c,g in generic_i.items()]
feature('ccmp',fallback,('DFLT',))
feature('nukt',[f'sub {U(b)} {U("़")} by {U(c)};' for c,b in nukta_bases.items()])
# Required conjuncts, including श्री, त्र and other RA combinations with
# dedicated outlines. This is independent of modern rkrf support.
feature('akhn',[f'sub {" ".join(U(c) for c in seq)} by {g};' for seq,g in lig_g.items() if '्' in seq and seq not in late_ligatures])
feature('rphf',[f'sub {U("र")} {vir} by {reph};'])
feature('rkrf',[f'sub {U(c)} {vir} {U("र")} by {g};' for c,g in rakars.items()] + [f'sub {base} {vir} {U("र")} by {g};' for base,g in lig_rakar.items()],('dev2',))
feature('blwf',[f'sub {U("र")} {vir} by {rakar_mark};',
                f'sub {vir} {U("र")} by {rakar_mark};'],('deva',))
feature('half',[f'sub {U(c)} {vir} by {g};' for c,g in half_g.items()] +
               [f'sub {lig_g[seq]} {vir} by {g};' for seq,g in akhn_half.items()])
feature('pres',[f'sub {half_g[seq[0]]} {U(seq[-1])} by {lig_g[seq]};' for seq in sorted(late_ligatures)] + [f'sub {base} {rakar_mark} by {g};' for base,g in lig_rakar.items()])
feature('vatu',[f'sub {U(c)} {rakar_mark} by {g};' for c,g in rakars.items()] + [f'sub {base} {rakar_mark} by {g};' for base,g in lig_rakar.items()],('deva',))
# Preserve fallback explicit halants for syllable-final consonants.
feature('haln',[f'sub {U(c)} {vir} by {g};' for c,g in generic_vir.items()])
special_vowel=[f'sub {" ".join(U(c) for c in seq)} by {g};' for seq,g in lig_g.items() if '्' not in seq]
feature('blws',special_vowel)
feature('psts',special_vowel)
# Classify spacing vowel signs as base glyphs, as in the Mangal reference.
# Non-spacing marks retain source contour coordinates, with zero advances.
bases=set(mapping.values())-set(mark_above+mark_below)
bases.update(half_g.values());bases.update(akhn_half.values())
ligs=set(lig_g.values())|set(rakars.values())|set(generic_i.values())|set(generic_vir.values())|set(lig_rakar.values())
bases-=ligs
def arr(glyphs):return '['+' '.join(sorted(glyphs))+']'
features.append('table GDEF { GlyphClassDef '+arr(bases)+', '+arr(ligs)+', '+arr(mark_above+mark_below)+', []; } GDEF;')
for n,group in [('ABOVE',mark_above),('BELOW',mark_below)]:
    for g in group:
        features.append(f'markClass {g} <anchor 0 0> @{n};')
# GPOS: use the right-edge origins of the original legacy placement; no
# changes to base glyph widths or outlines. The same original offsets work
# for independent bases, spacing matras, ligatures and half forms.
# Use explicit class-2 ligature attachments for conjuncts.
for tag,n in [('abvm','ABOVE'),('blwm','BELOW')]:
    rules=[]
    for g in sorted(bases):
        rules.append(f'pos base {g} <anchor {hmtx[g][0]} 0> mark @{n};')
    for g in sorted(ligs):
        rules.append(f'pos ligature {g} <anchor {hmtx[g][0]} 0> mark @{n};')
    base_rules=[r for r in rules if r.startswith('pos base')]
    lig_rules=[r for r in rules if r.startswith('pos ligature')]
    lines=['feature '+tag+' {']
    advance_rules=[f'pos {g} <0 0 {legacy_mark_adv[g]} 0>;' for g in (mark_above if n=='ABOVE' else mark_below) if legacy_mark_adv[g]]
    for suffix,group in [('base',base_rules),('lig',lig_rules),('adv',advance_rules)]:
        ln='L_'+tag+'_'+suffix
        lines+=['lookup '+ln+' {']+group+['} '+ln+';']
    for script in ['deva','dev2','DFLT']:
        lines+=['script '+script+';','language dflt;','lookup L_'+tag+'_base;','lookup L_'+tag+'_lig;','lookup L_'+tag+'_adv;']
    lines+=['} '+tag+';'];features.append('\n'.join(lines))
# Install generated Unicode cmap.
f.setGlyphOrder(order)
f['maxp'].numGlyphs=len(order)
f['cmap'].tables=[]
for platform,encoding in [(0,3),(3,1)]:
    t=CmapSubtable.newSubtable(4)
    t.platformID=platform;t.platEncID=encoding;t.language=0;t.cmap=mapping.copy()
    f['cmap'].tables.append(t)
# hdmx table contains source-only widths; remove stale device table. Retain original glyph hints.
if 'hdmx' in f: del f['hdmx']
fea='\n'.join(features)
out.with_suffix('.fea').write_text(fea)
addOpenTypeFeaturesFromString(f,fea)
# New identity; preserve original copyright and license fields, if any.
names=f['name']
for rec in names.names[:]:
    if rec.nameID in [1,2,3,4,5,6,16,17]:
        names.removeNames(rec.nameID,rec.platformID,rec.platEncID,rec.langID)
for nid,s in {1:'RajLipi 010',2:'Regular',3:'RajLipi 010 Regular v0.3.1',4:'RajLipi 010',5:'Version 0.3.1',6:'RajLipi010-Regular',16:'RajLipi 010',17:'Regular'}.items():
    names.setName(s,nid,3,1,0x409)
    names.setName(s,nid,1,0,0)
os=f['OS/2'];os.recalcUnicodeRanges(f);os.recalcCodePageRanges(f)
# This font has no Latin alphabet and must not advertise a Western codepage.
os.ulCodePageRange1=0;os.ulCodePageRange2=0
os.usFirstCharIndex=min(mapping);os.usLastCharIndex=max(mapping)
# Original font metrics and rights flags stay untouched.
f['head'].fontRevision=0.301
f.save(out)
print('saved',out,'mapped',len(mapping),'glyphs',len(order))
