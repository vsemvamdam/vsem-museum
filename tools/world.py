"""Hammer geometry, radar, loading art and materials."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from uuid import uuid5,NAMESPACE_URL
import math, random, re
from tools import mesh

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'templates'
PALETTES={
 'aim':['10171f','192633','283947','425566','667583','f2f2eb','ff6b38','92f5db','ef4765'],
 'movement':['101526','192239','283855','395975','687ea3','f2fbf8','a5f53b','51dfee','ff805e'],
 'museum':['15151c','24232d','393641','574947','917664','fff1d4','faca75','82dbce','e88772']
}
def put(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(data.encode('utf8') if isinstance(data,str) else data)

def font(sz):
    for face in ['C:/Windows/Fonts/arialbd.ttf','DejaVuSans-Bold.ttf']:
        try:return ImageFont.truetype(face,sz)
        except OSError:pass
    return ImageFont.load_default(size=sz)

class World:
    def __init__(self,kind):
        self.kind=kind
        self.name='vsem_'+kind
        self.colors=dict(zip('ink shadow floor wall steel chalk key ice heat'.split(),['#'+c for c in PALETTES[kind]]))
        self.nodes=[];self.plan=[];self.data={}
    def box(self,x,y,z,w,d,h,c,lean=0,turn=0):
        i=len(self.nodes)+12
        self.nodes.append(mesh.box(self.name+str(i),i,(x-w/2,y-d/2,z-h/2),(x+w/2,y+d/2,z+h/2),c,lean,turn))
    def ent(self,cls,pos,ang=(0,0,0),**props):
        i=len(self.nodes)+12
        self.nodes.append(mesh.entity(self.name+str(i),i,dict(classname=cls,**props),pos,ang))
    def sign(self,text,x,y,z,size,c='chalk',yaw=0,tag='',enabled=1):
        self.ent('point_worldtext',(x,y,z),(0,yaw,90),message=text,color=(*bytes.fromhex(self.colors[c][1:]),255),
                 enabled=enabled,targetname=tag,font_name='Arial Black',font_size=96,world_units_per_pixel=size/96,
                 justify_horizontal=1,justify_vertical=1,reorient_mode=0,fullbright=1)
    def light(self,x,y,z,r=450,lm=2750,c='255 245 226'):
        self.ent('light_omni2',(x,y,z),brightness_units=1,brightness_lumens=lm,directlight=2,colormode=0,
                 color=c,range=r,castshadows=0,bouncelight=0,enabled=1)
    def nav(self,x,y,z=0):self.ent('point_nav_walkable',(x,y,z+8))
    def footprint(self,x,y,w,d,c='wall',label=''):
        self.plan.append((x,y,w,d,c,label))
    def hall(self,x,y,w,d,base=0,top=320,style='floor'):
        B=self.box; h=top-base
        B(x,y,base-16,w+32,d+32,32,style)
        B(x,y,top+12,w+32,d+32,24,'ink')
        self.footprint(x,y,w,d,'floor' if style=='floor' else 'shadow')
        for s in [-1,1]:
            B(x+s*(w/2+8),y,base+h/2,16,d,h,'shadow')
            B(x,y+s*(d/2+8),base+h/2,w+32,16,h,'shadow')
            B(x+s*(w/2-3),y,top-47,5,d,4,'ice')
            B(x+s*(w/2-5),y,base+18,8,d,6,'wall')
        for delta in range(-int(w/2)+80,int(w/2),192):
            B(x+delta,y,top-6,42,d,12,'shadow')
            B(x+delta,y,top-14,11,d-70,4,'chalk')
        for delta in range(-int(d/2)+100,int(d/2),288):
            for s in [-1,1]:
                B(x+s*(w/2-10),y+delta,(top+base)/2,20,26,h,'wall')
                B(x+s*(w/2-21),y+delta,top-105,3,10,137,'key')
    def start(self,x,y,z=0,opponents=5):
        for team,n,dy in [('terrorist',5,0),('counterterrorist',opponents,-76)]:
            for i in range(n):
                offset=(i+1)//2*(1 if i%2 else -1)*62
                self.ent('info_player_'+team,(x+offset,y+dy,z+5),(0,90,0),enabled=1,priority=0 if i==0 else 2)
        self.nav(x,y,z)
        self.ent('point_script',(x,y,z+101),targetname='vsem_script',cs_script='scripts/'+self.name+'.vjs')
        self.ent('custom_hud_layout',(x,y,z+118),targetname='vsem_ui',layout='panorama/layout/custom_game/'+self.name+'.vxml',observable='')
        self.ent('light_environment',(x,y,z+175),(62,105,0),brightness=2,color='255 248 234',skycolor='218 228 255',skybrightness=1.3)
    def write(self,src):
        raw=(T/'shell.vmap').read_text('utf8')
        if self.kind in ('movement','aim'):
            raw=raw.replace('"pvstype" "string" "10"','"pvstype" "string" "0"')
        raw=re.sub('[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}',lambda m:str(uuid5(NAMESPACE_URL,self.name+m[0])),raw)
        raw=raw.replace('0 -1000 1000','0 -180 120').replace('-0.0000000309 -999.2929077148 999.2929077148','0 -179 119.9')
        put(src/'maps'/(self.name+'.vmap'),raw.replace('__WORLD__',',\n'.join(self.nodes)).replace('BASE_MAP',self.name))
        if self.kind=='movement':return
        self.materials(src)
        self.graphics(src)
    def materials(self,src):
        for k,c in self.colors.items():
            dest=src/'materials'/self.name
            dest.mkdir(parents=True,exist_ok=True)
            rgb=bytes.fromhex(c[1:])
            tex=Image.new('RGB',(128,128),c)
            if k in ('floor','wall','shadow','steel','ink'):
                rng=random.Random(self.name+k)
                for y in range(128):
                    for x in range(128):
                        strip=(y%32==0 and k=='steel')
                        grout=k=='floor' and (x==0 or y==0)
                        shade=rng.randrange(-2,3)-9*grout-4*strip
                        if k=='wall':shade+=round(4*math.sin(y*math.pi/64))
                        tex.putpixel((x,y),tuple(max(0,v+shade) for v in rgb))
            tex.save(dest/(k+'.tga'))
            put(dest/(k+'.vmat'),'Layer0\n{\n shader "csgo_unlitgeneric.vfx"\n TextureColor "materials/'+self.name+'/'+k+'.tga"\n g_vColorTint "[1 1 1 0]"\n}\n')
    def graphics(self,src):
        C=self.colors
        xl=min(x-w/2 for x,y,w,d,*_ in self.plan);xr=max(x+w/2 for x,y,w,d,*_ in self.plan)
        yl=min(y-d/2 for x,y,w,d,*_ in self.plan);yr=max(y+d/2 for x,y,w,d,*_ in self.plan)
        scale=math.ceil(max(xr-xl,yr-yl)/960*4)/4
        left=(xl+xr)/2-512*scale;top=(yl+yr)/2+512*scale
        radar=Image.new('RGBA',(1024,1024));draw=ImageDraw.Draw(radar)
        for x,y,w,d,k,label in self.plan:
            u=(x-left)/scale;v=(top-y)/scale
            a=w/(2*scale);b=d/(2*scale)
            draw.rectangle((u-a,v-b,u+a,v+b),C[k],outline=C['steel'] if a>25 and b>25 else None,width=2)
            if label:draw.text((u,v),label,font=font(18),fill=C['ink' if k in ('key','ice','chalk') else 'chalk'],anchor='mm')
        base=src/'panorama/images/overheadmaps'
        base.mkdir(parents=True,exist_ok=True)
        radar.save(base/(self.name+'_radar.png'))
        put(base/(self.name+'_radar_psd.vtex'),(T/'radar.vtex').read_text().replace('vsem_setup',self.name))
        put(src/'resource/overviews'/(self.name+'.txt'),f'"{self.name}"\n{{\n "material" "overviews/{self.name}"\n "pos_x" "{left}"\n "pos_y" "{top}"\n "scale" "{scale}"\n "rotate" "0"\n}}\n')
        base=src/'panorama/images/map_icons/screenshots/1080p'
        base.mkdir(parents=True,exist_ok=True)
        put(base/(self.name+'_png.vtex'),(T/'loading.vtex').read_text().replace('vsem_setup',self.name))
        self.poster(base/(self.name+'.png'))

    def poster(self,out):
        C=self.colors
        im=Image.new('RGB',(1920,1080),C['ink']);d=ImageDraw.Draw(im)
        for i in range(0,1920,60):
            for j in range(0,1080,60):d.rectangle((i,j,i+2,j+2),C['wall'])
        def ring(x,y,r,k,w=5):
            d.ellipse((x-r,y-r,x+r,y+r),outline=C[k],width=w)
        def poly(pts,k):d.polygon(pts,fill=C[k])
        if self.kind=='aim':
            for i in range(11):
                ring(1440,500,75+i*54,'key' if i in (0,3,6) else 'wall',38 if i==3 else 8)
            for a in range(0,360,30):
                co,si=math.cos(math.radians(a)),math.sin(math.radians(a))
                d.line((1440+co*290,500+si*290,1440+co*326,500+si*326),C['chalk'],9)
            d.ellipse((1368,428,1512,572),fill=C['chalk'])
            for i in range(3):d.line((1010,890+i*25,1340,560+i*25),C['ice'],10)
        if self.kind=='movement':
            for i in range(7,-1,-1):
                x=935+i*147;y=923-i*117
                poly([(x,y),(x+234,y+85),(x+234,1320),(x,1320)],'shadow')
                poly([(x+234,y+85),(x+368,y+27),(x+368,1320),(x+234,1320)],'floor')
                poly([(x,y),(x+134,y-58),(x+368,y+27),(x+234,y+85)],'key' if i%3==1 else 'steel')
                d.line((x,y,x+234,y+85),C['chalk'],6)
            for i in range(3):
                x=1290+i*140;y=270-i*58
                poly([(x,y),(x+110,y-43),(x+101,y+75),(x+74,y+86),(x+78,y+7),(x,y+33)],'ice')
        if self.kind=='museum':
            for i in range(14):
                x=1080+70*i
                poly([(x,150),(x+48,127),(x+48,940),(x,963)],'wall' if i%3 else 'floor')
            for r,k in [(368,'ink'),(345,'key'),(316,'shadow'),(280,'wall'),(249,'ink')]:
                d.ellipse((1450-r,536-r,1450+r,536+r),fill=C[k])
            for i in range(8):
                a=math.pi*i/4
                def pt(theta,r):return 1450+r*math.sin(theta),536-r*math.cos(theta)
                poly([pt(a,212),pt(a+.4,84),(1450,536)],'key')
                poly([pt(a,212),pt(a-.4,84),(1450,536)],'steel')
            ring(1450,536,304,'key',5)
        n,line={'aim':('01','FLICKS     /     RECOIL     /     BOT ARENA'),'movement':('02','TIME TRIAL     /     FREE ROAM'),'museum':('03','MEDALS     /     COINS     /     TROPHIES')}[self.kind]
        d.rectangle((96,96,167,110),C['key'])
        d.text((98,157),'VSEM     /     '+n,font=font(46),fill=C['key'])
        d.text((80,477),self.kind.upper(),anchor='lm',font=font(dict(aim=260,movement=146,museum=184)[self.kind]),fill=C['chalk'],stroke_width=2)
        d.text((95,648),line,font=font(28),fill=C['ice'])
        im.save(out)

