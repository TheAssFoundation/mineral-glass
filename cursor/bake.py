#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Bake the MineralCursorGL gem meshes into Xcursors with offscreen Mesa."""
import argparse
import ctypes as ct
import math
import os
from pathlib import Path
import struct

from PIL import Image, ImageFilter
from shapes import ALIASES, HEADING, SIZES, shapes

# Right-handed object space, +Z toward the viewer. Vertex 0 is the click point.
V = [(0,0,0),(.36,-.64,0),(.27,-.85,0),(0,-1,0),(-.27,-.85,0),
     (-.36,-.64,0),(0,-.23,.132),(.174,-.618,.132),(0,-.826,.132),
     (-.174,-.618,.132),(0,-.60,-.305)]
F = [(5,0,10),(10,0,1),(5,10,4),(10,3,4),(2,10,1),(2,3,10),
     (1,0,6),(6,0,5),(5,4,9),(9,6,5),(7,2,1),(1,6,7),
     (3,2,8),(2,7,8),(8,4,3),(8,9,4),(8,7,6),(6,9,8)]
GEMS = [('Sapphire',(.045,.38,1.0)), ('Tourmaline',(.06,.95,.69)),
        ('Sunstone',(1.,.40,.055)), ('Amethyst',(.64,.16,1.))]
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def normal(a,b):
    x,y,z = a
    i,j,k = b
    n = y*k-z*j,z*i-x*k,x*j-y*i
    return tuple(v/math.sqrt(dot(n,n)) for v in n)
def geometry():
    verts, planes = [], []
    for face in F:
        a,b,c = [V[i] for i in face]
        n = normal(sub(b,a),sub(c,a))
        d = dot(n,a)
        assert max(dot(n,p)-d for p in V)<1e-6
        for i,p in enumerate((a,b,c)):
            verts.extend((*p,*n,float(i==0),float(i==1),float(i==2),1.))
        planes.extend((*n,d))
    return verts,planes

VS = """#version 330 core
layout(location=0) in vec3 pos;
layout(location=1) in vec3 norm;
layout(location=2) in vec3 corner;
layout(location=3) in float polish;
uniform vec2 screen, tip, angle;
uniform float span, heading;
out vec3 local, bary;
flat out float grade;
flat out vec3 face;
flat out mat3 rot;
void main(){
    float x=angle.x, y=angle.y, z=heading;
    mat3 X=mat3(1,0,0, 0,cos(x),sin(x), 0,-sin(x),cos(x));
    mat3 Y=mat3(cos(y),0,-sin(y), 0,1,0, sin(y),0,cos(y));
    mat3 Z=mat3(cos(z),sin(z),0, -sin(z),cos(z),0, 0,0,1);
    rot=Z*X*Y;
    vec3 p=rot*pos;
    vec2 px=tip+span*p.xy*vec2(1,-1);
    gl_Position=vec4((px/screen*2.-1.)*vec2(1,-1),-p.z*.5,1);
    face=norm; local=pos; bary=corner; grade=polish;
}
"""
FS = """#version 330 core
in vec3 local, bary;
flat in float grade;
flat in vec3 face;
flat in mat3 rot;
uniform vec3 tint;
uniform vec4 plane[18];
uniform int glyph, textured;
uniform sampler2D material;
out vec4 frag;
// Read the exit facet from the actual convex mesh. The rasterizer supplies
// the entry point, surface normal and coverage of each visible triangle.
vec3 exitNormal(inout vec3 p,vec3 ray,out float travel){
    travel=10.;
    vec3 hit=vec3(0,0,1);
    for(int i=0;i<18;i++){
        vec3 n=plane[i].xyz;
        float den=dot(n,ray);
        if(den>0.0001){
            float t=(plane[i].w-dot(n,p))/den;
            if(t>0.00001 && t<travel){travel=t;hit=n;}
        }
    }
    p+=travel*ray;
    return hit;
}
vec3 studio(vec3 d){
    vec3 l=normalize(vec3(-.55,.78,.15));
    float a=abs(dot(d,l));
    float box=1.-smoothstep(.13,.16,abs(dot(d,normalize(vec3(.84,.35,-.42)))-.23));
    float strip=1.-smoothstep(.021,.047,abs(dot(d,normalize(vec3(.3,-.83,.48)))+.12));
    return vec3(.045,.06,.13)+vec3(.54,.73,1.)*pow(a,4.)
          +vec3(1.3,1.36,1.5)*box+vec3(2.7,2.6,2.25)*strip;
}
vec3 kite(vec3 body){
    vec3 p=local;
    vec3 eye=normalize(vec3((rot*p).xy*.37-vec2(.11,-.17),-1));
    vec3 view=transpose(rot)*eye;
    vec3 ray=refract(view,face,1./1.66);
    vec3 reflection=studio(rot*reflect(view,face));
    vec3 light=vec3(.02);
    float path=0.,dist;
    for(int i=0;i<4;i++){
        vec3 n=exitNormal(p,ray,dist);
        path+=dist;
        vec3 exitRay=refract(ray,-n,1.66);
        if(dot(exitRay,exitRay)>.01){
            light+=studio(rot*exitRay)*1.55;
            break;
        }
        ray=reflect(ray,n);
        light+=studio(rot*ray)*.16;
    }
    vec3 n=rot*face;
    float fres=pow(1.-clamp(dot(-eye,n),0.,1.),4.);
    float soft=max(0.,dot(n,normalize(vec3(-.45,.8,.27))));
    vec3 col=(.13+light*1.33+soft*.6)*body*exp(-path*(1.-body)*.97);
    col+=reflection*(.155+.67*fres)+vec3(.018,.04,.12)*soft;
    col+=vec3(.75,.86,1.)*pow(max(0.,dot(n,normalize(vec3(.21,.6,.79)))),22.);
    col=pow(clamp(col,0.,1.),vec3(.72));
    // Keep the texture visible even on the bright table and in deep facets.
    return textured!=0 ? mix(body*(.74+.31*soft),col,.59) : col;
}
vec3 crown(vec3 body){
    vec3 n=face;
    float key=dot(n,normalize(vec3(-.55,.76,.32)));
    vec3 reflected=studio(reflect(vec3(0.,0.,-1.),n));
    float glint=pow(max(0.,dot(n,normalize(vec3(-.31,.52,.79)))),22.);
    float core=.95+.24*sin(5.*local.x-6.*local.y);
    vec3 col=body*(n.z>.999 ? core : .72+.66*key);
    col+=reflected*(.095+.14*(1.-n.z)) + vec3(.85,.95,1.)*(glint*.65+.18*max(0.,key));
    col=mix(col,vec3(.96,1.,1.),clamp((grade-1.)*.95,0.,.95));
    return mix(vec3(.025,.041,.085),col,min(1.,grade));
}
void main(){
    // UVs belong to the stone, not the screen. The material stays registered
    // while the original kite rolls and its internal reflections travel.
    vec2 uv=glyph!=0 ? local.xy*vec2(1.,-1.) : vec2(.5+local.x*1.21,-local.y);
    vec3 body=textured!=0 ? texture(material,clamp(.04+.92*uv+.038*face.xy,.01,.99)).rgb : tint;
    vec3 col=glyph!=0 ? crown(body) : kite(body);
    vec3 edge=bary/max(fwidth(bary),vec3(.00001));
    if(face.z>.999) {
        if(glyph!=0) edge=vec3(1000.);
        else edge.y=1000.; // no seam through the Kite's table
    }
    float d=min(edge.x,min(edge.y,edge.z));
    float line=1.-smoothstep(.3,2.1,d);
    col=mix(col,vec3(.84,.96,1.),line*(glyph!=0?.44:.75)*min(grade,1.));
    frag=vec4(col,1.);
}
"""
# Minimal EGL and GL bindings.
I,U,B,R,P,S=ct.c_int,ct.c_uint,ct.c_ubyte,ct.c_float,ct.c_void_p,ct.c_char_p
def api(lib,name,ret,*args):
    fn=getattr(lib,name)
    fn.restype,fn.argtypes=ret,args
    return fn
class View:
    def __init__(self, color, texture=None):
        # A build should work inside makepkg without a display or a GPU.
        os.environ['EGL_PLATFORM']='surfaceless'
        os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
        os.environ.setdefault('LP_NUM_THREADS','4')
        self.egl=e=ct.CDLL('libEGL.so.1')
        self.gl=g=ct.CDLL('libGL.so.1')
        for name,rt,args in [
          ('GetDisplay',P,[P]),('Initialize',U,[P,P,P]),('BindAPI',U,[U]),
          ('ChooseConfig',U,[P,P,P,I,P]),('CreatePbufferSurface',P,[P,P,P]),
          ('CreateContext',P,[P,P,P,P]),('MakeCurrent',U,[P,P,P,P]),
          ('DestroyContext',U,[P,P]),('DestroySurface',U,[P,P]),
          ('Terminate',U,[P]),('GetError',I,[])]:
            api(e,'egl'+name,rt,*args)
        def check(value):
            if not value:
                raise RuntimeError(f'Mesa EGL setup failed (0x{e.eglGetError():x}). Check Mesa software OpenGL support.')
            return value
        def attrs(*xs):
            return (I*(len(xs)+1))(*xs,0x3038)
        self.display=d=check(e.eglGetDisplay(None))
        check(e.eglInitialize(d,None,None))
        check(e.eglBindAPI(0x30a2))  # desktop OpenGL
        # Pbuffer, desktop GL, 8-bit RGBA and depth for overlapping cuts.
        cfg,count=P(),I()
        options=attrs(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24)
        check(e.eglChooseConfig(d,options,ct.byref(cfg),1,ct.byref(count)))
        check(count.value)
        self.surface=p=check(e.eglCreatePbufferSurface(d,cfg,attrs(0x3057,640,0x3056,640)))
        self.ctx=check(e.eglCreateContext(d,cfg,None,attrs(0x3098,3,0x30fb,3,0x30fd,1)))
        check(e.eglMakeCurrent(d,p,p,self.ctx))
        for name,rt,args in [
          ('CreateProgram',U,[]),('CreateShader',U,[U]),('ShaderSource',None,[U,I,P,P]),
          ('CompileShader',None,[U]),('GetShaderiv',None,[U,U,P]),('GetShaderInfoLog',None,[U,I,P,P]),
          ('AttachShader',None,[U,U]),('DeleteShader',None,[U]),('LinkProgram',None,[U]),
          ('GetProgramiv',None,[U,U,P]),('GetProgramInfoLog',None,[U,I,P,P]),('UseProgram',None,[U]),
          ('GenVertexArrays',None,[I,P]),('BindVertexArray',None,[U]),('GenBuffers',None,[I,P]),
          ('GenTextures',None,[I,P]),('BindTexture',None,[U,U]),('TexParameteri',None,[U,U,I]),
          ('TexImage2D',None,[U,I,I,I,I,I,U,U,P]),
          ('BindBuffer',None,[U,U]),('BufferData',None,[U,ct.c_ssize_t,P,U]),
          ('EnableVertexAttribArray',None,[U]),('VertexAttribPointer',None,[U,I,U,B,I,P]),
          ('GetUniformLocation',I,[U,S]),('Uniform1i',None,[I,I]),('Uniform1f',None,[I,R]),
          ('Uniform2f',None,[I,R,R]),('Uniform3f',None,[I,R,R,R]),('Uniform4fv',None,[I,I,P]),
          ('Enable',None,[U]),('Viewport',None,[I,I,I,I]),('ClearColor',None,[R,R,R,R]),
          ('Clear',None,[U]),('DrawArrays',None,[U,I,I]),('ReadPixels',None,[I,I,I,I,U,U,P]),
          ('GetError',U,[]),('GetString',S,[U])]:
            api(g,'gl'+name,rt,*args)
        pr=g.glCreateProgram()
        ok=I()
        buf=ct.create_string_buffer(4096)
        for kind,src in [(0x8B31,VS),(0x8B30,FS)]:
            sh=g.glCreateShader(kind)
            g.glShaderSource(sh,1,ct.byref(S(src.encode())),None)
            g.glCompileShader(sh)
            g.glGetShaderiv(sh,0x8B81,ct.byref(ok))
            if not ok.value:
                g.glGetShaderInfoLog(sh,len(buf),None,buf)
                raise RuntimeError(buf.value)
            g.glAttachShader(pr,sh)
            g.glDeleteShader(sh)
        g.glLinkProgram(pr)
        g.glGetProgramiv(pr,0x8B82,ct.byref(ok))
        if not ok.value:
            g.glGetProgramInfoLog(pr,len(buf),None,buf)
            raise RuntimeError(buf.value)
        g.glUseProgram(pr)
        self.loc={n:g.glGetUniformLocation(pr,n.encode()) for n in
                  ('screen','tip','angle','span','heading','plane','glyph','tint','material','textured')}
        assert min(self.loc.values())>=0
        g.glUniform3f(self.loc['tint'],*GEMS[color][1])
        g.glUniform1i(self.loc['textured'],int(texture is not None))
        g.glUniform1i(self.loc['material'],0)
        tex=U()
        g.glGenTextures(1,ct.byref(tex))
        g.glBindTexture(0x0DE1,tex)
        w,h,pixels=texture or (1,1,b'\xff'*4)
        g.glTexImage2D(0x0DE1,0,0x8058,w,h,0,0x1908,0x1401,pixels)
        for param in (0x2800,0x2801):
            g.glTexParameteri(0x0DE1,param,0x2601) # linear, no mipmaps
        verts,planes=geometry()
        self.kite=self.buffer(verts)
        self.glyph=self.buffer([])
        g.glUniform4fv(self.loc['plane'],len(F),(R*len(planes))(*planes))
        g.glEnable(0x0B44) # backface culling
        g.glEnable(0x0B71) # depth test
    def buffer(self,verts):
        g=self.gl
        vao,vbo=U(),U()
        g.glGenVertexArrays(1,ct.byref(vao))
        g.glBindVertexArray(vao)
        g.glGenBuffers(1,ct.byref(vbo))
        g.glBindBuffer(0x8892,vbo)
        g.glBufferData(0x8892,4*len(verts),(R*len(verts))(*verts),0x88E4)
        for i in range(4):
            g.glEnableVertexAttribArray(i)
            g.glVertexAttribPointer(i,1 if i==3 else 3,0x1406,0,40,12*i)
        return vao,vbo
    def close(self):
        e,d=self.egl,self.display
        e.eglMakeCurrent(d,None,None,None)
        e.eglDestroyContext(d,self.ctx)
        e.eglDestroySurface(d,self.surface)
        e.eglTerminate(d)
    def clear(self,w,h,bg=(.035,.05,.095,1)):
        g=self.gl
        g.glViewport(0,0,w,h)
        g.glUniform2f(self.loc['screen'],w,h)
        g.glClearColor(*bg)
        g.glClear(0x4000|0x0100)
    def draw(self,x,y,size,pitch,roll,heading,triangles=None):
        g,l=self.gl,self.loc
        vao,vbo=self.glyph if triangles else self.kite
        g.glBindVertexArray(vao)
        if triangles:
            verts=[]
            for tri,grade in triangles:
                a,b,c=[(u/32,-v/32,w/32) for u,v,w in tri]
                n=normal(sub(b,a),sub(c,a))
                for i,p in enumerate((a,b,c)):
                    verts.extend((*p,*n,float(i==0),float(i==1),float(i==2),grade))
            g.glBindBuffer(0x8892,vbo)
            g.glBufferData(0x8892,4*len(verts),(R*len(verts))(*verts),0x88E0)
        g.glUniform2f(l['tip'],x,y)
        g.glUniform2f(l['angle'],pitch,roll)
        g.glUniform1f(l['heading'],heading)
        g.glUniform1f(l['span'],size)
        g.glUniform1i(l['glyph'],int(bool(triangles)))
        g.glDrawArrays(4,0,len(triangles or F)*3)
    def read(self,w,h):
        data=(B*(4*w*h))()
        self.gl.glReadPixels(0,0,w,h,0x1908,0x1401,data)
        err=self.gl.glGetError()
        if err: raise RuntimeError('OpenGL error '+hex(err))
        return bytes(data)

def render(v,frame):
    # One supersampled master per pose. The padding lets us project the
    # original tip to each size's exact pixel centre without another GL draw.
    side=640 if frame.rock else 512
    v.clear(side,side,(0,0,0,0))
    if frame.kite:
        x,y,length,heading,roll=frame.kite
        span=length*12 or 384/.86
        pitch=.06
        tx,ty=64+x*12,64+y*12
        if frame.rock:
            # Pin the bottom of the stone (V[3]) at its neutral projection.
            # This vertex is on the roll axis. Only pitch and heading move it.
            radius=span*math.cos(pitch)
            tx=128+radius*(math.sin(HEADING)-math.sin(heading))
            ty=128+radius*(math.cos(HEADING)-math.cos(heading))
        v.draw(tx,ty,span,pitch,roll,heading)
    if frame.triangles:
        v.draw(64,64,384,0,0,0,frame.triangles)
    im=Image.frombytes('RGBA',(side,side),v.read(side,side),'raw','RGBA',0,-1)
    # A dark outer keyline and the shader's bright inner facet edges make
    # the silhouettes legible on both light and dark surfaces.
    rim=Image.new('RGBA',im.size,(8,12,25,0))
    rim.putalpha(im.getchannel('A').filter(ImageFilter.BoxBlur(9)).point(lambda x:min(255,32*x)))
    return Image.alpha_composite(rim,im).convert('RGBa')


def sprite(master,frame,n):
    side=n
    if frame.kite and not frame.kite[2]:
        # One pixel more than the tip needs: the dark keyline (BoxBlur 9 on the
        # master) reaches about 0.75 px past the tip and was clipped at 32-48 and 96-128.
        # The scale stays that of the tilt poses, so the neutral arrow keeps its size.
        base=max(1,round(n*.026))
        step=384/(n-2*(base+.75))
        x=y=base+(not frame.rock)
        side+=not frame.rock # and one more row and column so its base is not clipped either
        origin=64
        if frame.rock:
            # Keep the nominal Xcursor size and scale. Add transparent space
            # for the tip's arc without shrinking the stone or moving the base.
            origin=128
            side+=math.ceil(n*.19)
            x+=side-n
            y+=math.ceil(n*.12)
        u,v=origin-(x+.5)*step,origin-(y+.5)*step
        box=(u,v,u+side*step,v+side*step)
    else:
        # Room for the keyline around shapes that fill the 384 px design box
        # (12 master px, as the blur spreads 9), with the hotspot kept on its spot.
        m=12
        x,y=(round((t*12+m)*n/(384+2*m)) for t in frame.hot)
        box=(64-m,64-m,448+m,448+m)
    # A box filter integrates coverage without ringing into transparent pixels.
    image=master.resize((side,side),Image.Resampling.BOX,box=box)
    return side,x,y,image.tobytes('raw','BGRa') # premultiplied little-endian ARGB


def write_cursor(path,frames,v):
    count=len(frames)*len(SIZES)
    pos=16+12*count
    file=bytearray(struct.pack('<4I',0x72756358,16,0x10000,count))
    chunks=bytearray()
    masters=[render(v,frame) for frame in frames]
    for n in SIZES:
        for master,frame in zip(masters,frames):
            side,x,y,pixels=sprite(master,frame,n)
            file+=struct.pack('<3I',0xfffd0002,n,pos+len(chunks))
            chunks+=struct.pack('<9I',36,0xfffd0002,n,1,side,side,x,y,frame.delay)+pixels
    path.write_bytes(file+chunks)


def bake(v,folder,label):
    folder.mkdir(parents=True,exist_ok=True)
    mesh=['# Mineral Kite. Vertex 1 is the tip. +Z faces the camera, +Y is up.',
          'o MineralKite']+['v %g %g %g'%p for p in V]+['s off']
    mesh+=['f %d %d %d'%tuple(t+1 for t in face) for face in F]
    (folder/'MineralKite.obj').write_text('\n'.join(mesh)+'\n')
    theme=folder/'MineralKiteMesh'
    cursors=theme/'cursors'
    cursors.mkdir(parents=True, exist_ok=True)
    (theme/'index.theme').write_text(
        '[Icon Theme]\nName=MineralCursorGL\nComment='+label+
        ' faceted cursors with optional KWin tilt\nInherits=breeze_cursors\n')
    for name,frames in shapes():
        write_cursor(cursors/name,frames,v)
    for target,names in ALIASES.items():
        for name in names.split():
            link=cursors/name
            if link.is_symlink() and os.readlink(link)==target:
                continue
            link.symlink_to(target)
    print('Baked',label,'MineralCursorGL into',theme)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    source=parser.add_mutually_exclusive_group()
    source.add_argument('--gem',choices=[g[0].lower() for g in GEMS],default='sapphire')
    source.add_argument('--material',action='store_true',help='Use the active Mineral Glass widget profile')
    args=parser.parse_args()
    color=[g[0].lower() for g in GEMS].index(args.gem)
    sample=None
    if args.material:
        from material import texture
        sample=texture()
    view=View(color,sample)
    try:
        bake(view,args.folder,'Mineral Glass' if sample else GEMS[color][0])
    finally:
        view.close()
