#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Bake the Mineral Kite mesh into fixed-hotspot Xcursors with offscreen Mesa."""
import argparse
import ctypes as ct
import math
import os
from pathlib import Path
import struct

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
            verts.extend((*p,*n,float(i==0),float(i==1),float(i==2)))
        planes.extend((*n,d))
    return verts,planes

VS = """#version 330 core
layout(location=0) in vec3 pos;
layout(location=1) in vec3 norm;
layout(location=2) in vec3 corner;
uniform vec2 screen, tip, angle;
uniform float span;
out vec3 local, bary;
flat out vec3 face;
flat out mat3 rot;
void main(){
    float x=angle.x, y=angle.y, z=0.605;
    mat3 X=mat3(1,0,0, 0,cos(x),sin(x), 0,-sin(x),cos(x));
    mat3 Y=mat3(cos(y),0,-sin(y), 0,1,0, sin(y),0,cos(y));
    mat3 Z=mat3(cos(z),sin(z),0, -sin(z),cos(z),0, 0,0,1);
    rot=Z*X*Y;
    vec3 p=rot*pos;
    vec2 px=tip+span*p.xy*vec2(1,-1);
    gl_Position=vec4((px/screen*2.-1.)*vec2(1,-1),-p.z*.5,1);
    face=norm; local=pos; bary=corner;
}
"""
FS = """#version 330 core
in vec3 local, bary;
flat in vec3 face;
flat in mat3 rot;
uniform vec3 tint;
uniform vec4 plane[18];
uniform int wire;
uniform float span;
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
void main(){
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
    vec3 col=(.13+light*1.33+soft*.6)*tint*exp(-path*(1.-tint)*.97);
    col+=reflection*(.155+.67*fres)+vec3(.018,.04,.12)*soft;
    col+=vec3(.75,.86,1.)*pow(max(0.,dot(n,normalize(vec3(.21,.6,.79)))),22.);
    col=pow(clamp(col,0.,1.),vec3(.72));
    vec3 edge=bary/max(fwidth(bary),vec3(.00001));
    // Don't draw a seam through the flat table in polished mode.
    if(wire==0 && face.z>.999) edge.y=1000.;
    float d=min(edge.x,min(edge.y,edge.z));
    float line=1.-smoothstep(.05,.98,d);
    if(wire!=0) col=mix(vec3(.025,.06,.115)+.095*tint,vec3(.67,1.,.98),1.-smoothstep(.45,1.85,d));
    else col=mix(col,vec3(.76,.95,1.),line*(span>100.?.66:.32));
    frag=vec4(col,1.);
}
"""
# Minimal EGL and GL bindings, no Python packages required.
I,U,B,R,P,S=ct.c_int,ct.c_uint,ct.c_ubyte,ct.c_float,ct.c_void_p,ct.c_char_p
def api(lib,name,ret,*args):
    fn=getattr(lib,name)
    fn.restype,fn.argtypes=ret,args
    return fn
class View:
    def __init__(self):
        # A build should work inside makepkg without a display or a GPU.
        os.environ['EGL_PLATFORM']='surfaceless'
        os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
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
        # Pbuffer, desktop GL, 8-bit RGBA. The largest bake is 128 * 4.
        cfg,count=P(),I()
        options=attrs(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8)
        check(e.eglChooseConfig(d,options,ct.byref(cfg),1,ct.byref(count)))
        check(count.value)
        self.surface=p=check(e.eglCreatePbufferSurface(d,cfg,attrs(0x3057,512,0x3056,512)))
        self.ctx=check(e.eglCreateContext(d,cfg,None,attrs(0x3098,3,0x30fb,3,0x30fd,1)))
        check(e.eglMakeCurrent(d,p,p,self.ctx))
        for name,rt,args in [
          ('CreateProgram',U,[]),('CreateShader',U,[U]),('ShaderSource',None,[U,I,P,P]),
          ('CompileShader',None,[U]),('GetShaderiv',None,[U,U,P]),('GetShaderInfoLog',None,[U,I,P,P]),
          ('AttachShader',None,[U,U]),('DeleteShader',None,[U]),('LinkProgram',None,[U]),
          ('GetProgramiv',None,[U,U,P]),('GetProgramInfoLog',None,[U,I,P,P]),('UseProgram',None,[U]),
          ('GenVertexArrays',None,[I,P]),('BindVertexArray',None,[U]),('GenBuffers',None,[I,P]),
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
        self.loc={n:g.glGetUniformLocation(pr,n.encode()) for n in ('screen','tip','angle','span','plane','wire','tint')}
        assert min(self.loc.values())>=0
        verts,planes=geometry()
        vao,vbo=U(),U()
        g.glGenVertexArrays(1,ct.byref(vao))
        g.glBindVertexArray(vao)
        g.glGenBuffers(1,ct.byref(vbo))
        g.glBindBuffer(0x8892,vbo)
        g.glBufferData(0x8892,4*len(verts),(R*len(verts))(*verts),0x88E4)
        for i in range(3):
            g.glEnableVertexAttribArray(i)
            g.glVertexAttribPointer(i,3,0x1406,0,36,12*i)
        g.glUniform4fv(self.loc['plane'],len(F),(R*len(planes))(*planes))
        # The gem is closed and convex, so only one front face covers each sample.
        g.glEnable(0x0B44)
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
        g.glClear(0x4000)
    def draw(self,x,y,size,pitch,roll,gem=0,wire=False):
        g,l=self.gl,self.loc
        g.glUniform2f(l['tip'],x,y)
        g.glUniform2f(l['angle'],pitch,roll)
        g.glUniform1f(l['span'],size)
        g.glUniform1i(l['wire'],int(wire))
        g.glUniform3f(l['tint'],*GEMS[gem][1])
        g.glDrawArrays(4,0,len(F)*3)
    def read(self,w,h):
        data=(B*(4*w*h))()
        self.gl.glReadPixels(0,0,w,h,0x1908,0x1401,data)
        err=self.gl.glGetError()
        if err: raise RuntimeError('OpenGL error '+hex(err))
        return bytes(data)

def sprite(v,n,color,roll):
    # 4x supersampling. Keep the black keyline narrow on the smallest sizes.
    q=4
    s=n*q
    hot=max(1,round(n*.026))
    v.clear(s,s,(0,0,0,0))
    v.draw((hot+.5)*q,(hot+.5)*q,(s-2*(hot+.75)*q)/.86,.06,roll,color)
    raw=v.read(s,s)
    step=s*4
    rgba=b''.join(raw[y*step:(y+1)*step] for y in range(s-1,-1,-1))
    rows=[int.from_bytes(bytes(bool(t) for t in rgba[i*step+3:(i+1)*step:4]),'little') for i in range(s)]
    r=max(3,round(.024*s))
    rim=[]
    for i in range(s):
        bits=0
        for row in rows[max(0,i-r):min(s,i+r+1)]: bits|=row
        rim.append((bits<<8*r)|(bits>>8*r))
    pixels=bytearray()
    for y in range(0,s,q):
        for x in range(0,s,q):
            count=red=green=blue=0
            for j in range(y,y+q):
                for i in range(x,x+q):
                    t=j*step+i*4
                    if rgba[t+3]:
                        red+=rgba[t]; green+=rgba[t+1]; blue+=rgba[t+2]; count+=1
                    elif (rim[j]>>(8*i))&1:
                        red+=9; green+=13; blue+=30; count+=1
            # Premultiplied ARGB, in little-endian byte order.
            pixels.extend((blue//16,green//16,red//16,255*count//16))
    return hot,pixels

def bake(v,folder,color=0):
    folder.mkdir(parents=True,exist_ok=True)
    mesh=['# Mineral Kite. Vertex 1 is the tip. +Z faces the camera, +Y is up.',
          'o MineralKite']+['v %g %g %g'%p for p in V]+['s off']
    mesh+=['f %d %d %d'%tuple(t+1 for t in face) for face in F]
    (folder/'MineralKite.obj').write_text('\n'.join(mesh)+'\n')
    theme=folder/'MineralKiteMesh'
    cursors=theme/'cursors'
    cursors.mkdir(parents=True, exist_ok=True)
    (theme/'index.theme').write_text(
        '[Icon Theme]\nName=Mineral Kite Mesh\nComment='+GEMS[color][0]+
        ' pointer with optional KWin tilt\nInherits=breeze_cursors\n')
    sizes=[24,32,40,48,64,72,96,128]
    for tilt in range(-6,7):
        pos=16+12*len(sizes)
        file=bytearray(struct.pack('<4I',0x72756358,16,0x10000,len(sizes)))
        chunks=bytearray()
        for n in sizes:
            hot,pix=sprite(v,n,color,.04+tilt*.05)
            file+=struct.pack('<3I',0xfffd0002,n,pos+len(chunks))
            chunks+=struct.pack('<9I',36,0xfffd0002,n,1,n,n,hot,hot,0)+pix
        name='left_ptr' if tilt==0 else f'kite-{tilt+6}'
        (cursors/name).write_bytes(file+chunks)
    for name in ['default','arrow','top_left_arrow']:
        link=cursors/name
        if link.is_symlink() and os.readlink(link)=='left_ptr':
            continue
        link.symlink_to('left_ptr')
    print('Baked',GEMS[color][0],'Mineral Kite into',theme)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--gem',choices=[g[0].lower() for g in GEMS],default='sapphire')
    args=parser.parse_args()
    view=View()
    try:
        bake(view,args.folder,[g[0].lower() for g in GEMS].index(args.gem))
    finally:
        view.close()
