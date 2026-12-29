from raj_hb import Font
from fontTools.ttLib import TTFont
import itertools,unicodedata as ud,collections
import sys,tempfile
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit('Usage: python audit.py RajLipi.ttf')
path=Path(sys.argv[1]);tmp=tempfile.TemporaryDirectory()
old=Path(tmp.name)/'old-only.ttf'
tt=TTFont(path)
for tag in ['GSUB','GPOS']:
 t=tt[tag].table;t.ScriptList.ScriptRecord=[x for x in t.ScriptList.ScriptRecord if x.ScriptTag!='dev2'];t.ScriptList.ScriptCount=len(t.ScriptList.ScriptRecord)
tt.save(old)
f=Font(path);o=Font(old)
C='कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ'
N='क़ख़ग़ज़ड़ढ़फ़य़ऱऩऴ'
V='अआइईउऊऋएऐओऔऍऑ'
M='ािीुूृेैोौंँःॅॉ्'
cases={}
def add(cat,x): cases.setdefault(cat,[]).append(x)
for c in C+N:
 add('base letters',c)
 for m in M: add('letter+vowel/mark',c+m)
 for m in 'ािीुूेैोौ':
  for t in 'ंँ':add('vowel+nasal',c+m+t)
 for m in 'ािीुूृेैोौं':add('reph', 'र्'+c+m)
 for m in 'ािीुूृेैोौं':add('rakar',c+'्र'+m)
for c in V:
 add('independent vowels',c)
 for m in 'ंँः':add('vowel+nasal',c+m)
for a,b in itertools.product(C,C):
 add('binary conjuncts',a+'्'+b)
 add('binary conjuncts+i',a+'्'+b+'ि')
for a,b in itertools.product('क्ष ज्ञ त्र श्र क्त त्त न्न द्द द्व द्ध द्य'.split(),C):
 add('multi-conjuncts',a+'्'+b)
 add('multi-conjuncts+i',a+'्'+b+'ि')
for c in C:
 add('explicit halant',c+'्')
 add('ZWNJ control',c+'्\u200cक')
 add('ZWJ control',c+'्\u200dक')
for x in ['मेरा नाम भावेश है। हितेश','श्रीमान तहसीलदार महोदय','तहसील कार्यालय दोवडा जिला डूंगरपुर','सूक्ष्मदर्शी','निर्देश','प्रक्रिया','वित्त विभाग','व्यवस्थापन','उद्देश्य','दृष्टिकोण','अध्यक्ष','कर्तव्य','स्वीकृति','कार्यवाही','अर्हता','निःशुल्क','कर्मचारी','अधिकारियों','ह्रस्व','पृष्ठ','प्रत्यर्पण','उज्ज्वल','द्वितीय','प्रोत्साहन','पंजीयन','कार्यक्रम','कार्यालयाध्यक्ष','अधीनस्थ','नियुक्ति','स्थायीकरण','निर्धारण','वेतन संरक्षण','पूर्वव्यापी संशोधन','वृद्धि','दृष्टि','कृत्रिम','पंद्रह','अर्द्ध','जिम्मेदारी','दृढ़','न्यायालय','क़ानून','फ़ाइल','ऑफिस','कॉलेज','शुल्क','राष्ट्र','ज्ञान','कर्मण्य','प्रक्रियाएँ','क़्र','फ़्र']:
 add('office words',x)
# Normalize distinct glyphs with identical original outlines & metrics.
def visual_signature(font,result):
 tt=font.tt;gl=tt['glyf'];hm=tt['hmtx'];pos=0;out=[]
 for g,adv,x,y,_ in result:
  co,ends,flags=gl[g].getCoordinates(gl)
  if co:
   out.append((tuple((int(p[0])+pos+x,int(p[1])+y) for p in co),tuple(ends)))
  pos+=adv
 return pos,tuple(out)
# First check glyph ID + offsets, and then compare coordinates for alternate glyphs.
# Full bitmap equivalence is not assumed. Marks width differences are separately documented.
stats={};examples=[];missing=[]
for cat,seqs in cases.items():
 n=0;diff=0;big=0;unsupported=0
 for s in seqs:
  a=f.shape(s);b=o.shape(s);n+=1
  if any(g[0]=='.notdef' for g in a+b): unsupported+=1;missing.append((cat,s))
  if [(x[0],x[1:4]) for x in a] != [(x[0],x[1:4]) for x in b]:
   aa,bb=visual_signature(f,a),visual_signature(o,b)
   if aa!=bb:
    diff+=1
    if abs(aa[0]-bb[0])>20:
     big+=1
    if len(examples)<65:examples.append((cat,s,[x[:4] for x in a],[x[:4] for x in b],aa[0]-bb[0]))
 stats[cat]=(n,unsupported,diff,big)
for k,v in stats.items():print(k,v)
print('TOTAL',tuple(sum(v[i] for v in stats.values()) for i in range(4)))
print('MISSING',missing[:15])
for x in examples:print('DIFF',x)
if any(v[1] or v[2] for v in stats.values()):
    raise SystemExit(1)
