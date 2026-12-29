import ctypes as C, ctypes.util
from fontTools.ttLib import TTFont
H=C.CDLL(ctypes.util.find_library('harfbuzz'))
def decl(name,ret,args):
 fn=getattr(H,name);fn.restype=ret;fn.argtypes=args;return fn
P=C.c_void_p;I=C.c_int;U=C.c_uint32
blob_from_file=decl('hb_blob_create_from_file_or_fail',P,[C.c_char_p])
face_create=decl('hb_face_create',P,[P,U])
font_create=decl('hb_font_create',P,[P])
ot=decl('hb_ot_font_set_funcs',None,[P])
scale=decl('hb_font_set_scale',None,[P,I,I])
buffer_create=decl('hb_buffer_create',P,[])
buffer_destroy=decl('hb_buffer_destroy',None,[P])
buffer_add=decl('hb_buffer_add_utf8',None,[P,C.c_char_p,I,U,I])
buffer_set_script=decl('hb_buffer_set_script',None,[P,U])
script=decl('hb_script_from_string',U,[C.c_char_p,I])
guess=decl('hb_buffer_guess_segment_properties',None,[P])
shape=decl('hb_shape',None,[P,P,P,U])
length=decl('hb_buffer_get_length',U,[P])
class Info(C.Structure):_fields_=[('codepoint',U),('mask',U),('cluster',U),('var1',U),('var2',U)]
class Pos(C.Structure):_fields_=[('x_advance',I),('y_advance',I),('x_offset',I),('y_offset',I),('var',U)]
info=decl('hb_buffer_get_glyph_infos',C.POINTER(Info),[P,C.POINTER(U)])
pos=decl('hb_buffer_get_glyph_positions',C.POINTER(Pos),[P,C.POINTER(U)])
class Font:
 def __init__(self,path):
  self.tt=TTFont(path);self.names=self.tt.getGlyphOrder()
  self.b=blob_from_file(str(path).encode());self.face=face_create(self.b,0);self.font=font_create(self.face);ot(self.font);scale(self.font,1000,1000)
 def shape(self,t,sc=None):
  b=buffer_create();u=t.encode();buffer_add(b,u,len(u),0,len(u))
  if sc:buffer_set_script(b,script(sc.encode(),-1))
  guess(b);shape(self.font,b,None,0)
  n=length(b);gi=info(b,None);gp=pos(b,None)
  out=[(self.names[gi[i].codepoint],gp[i].x_advance,gp[i].x_offset,gp[i].y_offset,gi[i].cluster) for i in range(n)]
  buffer_destroy(b);return out
