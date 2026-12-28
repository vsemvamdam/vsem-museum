from tools.world import World,T
from collections import defaultdict
import math,re

def gallery(n):
    if n.startswith('service_medal'):return 0 if n[14:18]>='2021' else 1
    if n.startswith('maptoken_'):return 6 if n[9]<'m' else 7
    if n.startswith('collectible_pin'):return 5
    if 'trophy' in n or re.search('dhw_2014_(?!pickem)',n):return 2
    if 'premier_' in n or '_coin_' in n or re.search('pickem_202',n):return 3
    if 'fantasy' in n or 'prediction' in n:return 9
    if 'pickem' in n:return 8
    if n.startswith(('prime','coin','cupcake','5_year','10_year')):return 9
    return 4

def label(n):
    n=n.split('/')[-1]
    n=re.sub('service_medal_([0-9]+)_lvl','Service | '+r'\1 | Lv ',n)
    n=n.replace('service_medal_2015_2','Service | 2015 | Lv 2').replace('service_medal_2015','Service | 2015 | Lv 1')
    for i,name in enumerate(['Wildfire','Hydra','Shattered Web','Broken Fang','Riptide']):
        n=n.replace('operation_'+str(7+i)+'_',name+' ')
    for a,b in [('premier_season_','Premier S'),('_coin_eg',''),('maptoken_','Map | '),('collectible_pin_','Pin | '),
      ('_01',''),('pw_pickem_2024','Shanghai 2024'),('aus2025','Austin 2025'),('bud2025','Budapest 2025'),
      ('col2015','Cologne 2015'),('singapore2026','Singapore 2026'),('cologne2026','Cologne 2026'),('trophy_cs2_','CS2 | '),
      ('_coin_',' | '),('_pickem_', ' Pick Em '),('quarterfinalist','Top 8'),('semifinalist','Top 4'),('crystal','Diamond')]:
        n=n.replace(a,b)
    return n.replace('_',' ').title().replace('Cs2','CS2').replace('Csgo','CS:GO').replace('Pgl','PGL').replace('Mlg','MLG').replace('Iem','IEM')

def museum():
    import json
    w=World('museum');B,S=w.box,w.sign
    categories=[
     ('SERVICE  II','Служба II','Service medals, 2021–2027','Медали за службу с 2021 по 2027 год'),
     ('SERVICE  I','Служба I','Service medals, 2015–2020','Медали за службу с 2015 по 2020 год'),
     ('TROPHIES','Кубки','Tournament trophies and placements','Кубки и награды за места на турнирах'),
     ('MAJOR  /  PREMIER','Мейджоры','Recent event coins and Premier seasons','Монеты турниров и сезонов Premier'),
     ('OPERATIONS','Операции','Operation coins by finish','Монеты операций разных уровней'),
     ('PINS','Значки','Collectible pins from the series','Коллекционные значки разных серий'),
     ('MAPS  A–L','Карты A–L','Map coins from Abbey to Log','Монеты карт от Abbey до Log'),
     ('MAPS  M–Z','Карты M–Z','Map coins from Marquis to Zoo','Монеты карт от Marquis до Zoo'),
     ('PICK EM','Прогнозы','Early prediction contests','Награды ранних конкурсов прогнозов'),
     ('ARCHIVE','Архив','Fantasy awards, veteran and anniversary items','Награды Fantasy, ветеранские и юбилейные предметы')]
    items=json.loads((T/'collection.json').read_text())
    groups=defaultdict(list)
    for n in items:groups[gallery(n)].append(n)
    w.data.update(galleries=[],items=[])
    w.hall(0,1060,2490,3480,top=350)
    w.start(0,-257)
    # Central promenade with five pairs of open-front cabinets.
    for s in [-1,1]:
        B(s*144,1190,.25,3,3160,.5,'key')
        for y in range(-300,2720,160):B(s*163,y,.25,11,26,.5,'ice')
    B(0,2755,136,2260,50,272,'wall')
    S('V S E M     /     M U S E U M',0,2720,150,66,'key')
    for j in range(5):
        y=255+j*513
        B(0,y,266,370,26,55,'ink')
        S('%02d       /       %02d'%(2*j+1,2*j+2),0,y-14,267,25,'key')
        w.light(0,y-75,180,440,2300)
    for i,(en,ru,sub,detail) in enumerate(categories):
        s=-1 if i%2==0 else 1
        x=s*696; y=255+(i//2)*513
        color='key' if s<0 else 'ice'
        names=sorted(groups[i],key=lambda n:(re.sub('bronze|silver|gold|platinum|crystal','',n),next((j for j,c in enumerate(['bronze','silver','gold','platinum','crystal']) if c in n),0)))
        g=dict(x=x,y=y,en=en,ru=ru,sub=sub,detail=detail,start=len(w.data['items']),count=len(names))
        w.data['galleries'].append(g)
        w.footprint(x,y,980,64,color,'%02d'%(i+1))
        B(x,y+19,133,990,42,266,'shadow')
        B(x,y-5,100,960,14,190,'ink')
        B(x,y-19,220,988,40,54,'floor')
        B(x,y-40,196,988,4,5,color)
        S('%02d     /     %s'%(i+1,en),x,y-43,224,33,color)
        for side in [-1,1]:
            B(x+side*484,y-20,99,24,54,198,'wall')
            B(x+side*484,y-48,99,4,2,198,color)
            w.light(x+side*312,y-124,123,288,3300)
        w.light(x,y-120,120,280,3100)
        rows=math.ceil(len(names)/16)
        for r in range(rows):
            z=55+(r+(3-rows)/2)*57
            batch=names[r*16:r*16+16]
            B(x,y-32,z-25,955,58,8,'wall')
            B(x,y-62,z-25,954,2,2,color)
            for j,n in enumerate(batch):
                a=x+(j-(len(batch)-1)/2)*58
                idx=len(w.data['items']);scale,dx,dy,dz=items[n]
                pos=[a,y-38,z]
                w.data['items'].append(dict(id=idx,room=i,title=label(n),pos=pos,scale=scale,center=[dx,dy,dz]))
                w.ent('prop_dynamic',(a-dx*scale,y-38-dy*scale,z-dz*scale),targetname='item_'+str(idx),
                      model='models/inventory_items/'+n+'.vmdl',solid=0,spawnflags=768,clientSideEntity=0,
                      use_animgraph=0,renderamt=255,rendercolor='255 255 255',disableshadows=1)
                S('%03d'%(idx+1),a,y-64,z-25,6,'chalk')
        w.nav(x,y-202)
    # A separate lighted booth used for a single selected object at a time.
    w.hall(0,-1050,640,550,top=256)
    B(0,-883,118,512,25,236,'floor')
    B(0,-900,118,430,8,228,'shadow')
    for s in [-1,1]:
        B(s*170,-905,118,5,8,209,'key')
        w.light(s*69,-1098,100 if s==1 else 135,245,1300,'207 231 255' if s==1 else '255 233 199')
    return w

