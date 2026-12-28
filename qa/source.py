"""Offline checks to run separately from preparation, after play."""
from pathlib import Path
import re,json,xml.etree.ElementTree as ET,subprocess
ROOT=Path(__file__).resolve().parents[1]

def check(kind):
    name='vsem_'+kind
    f=ROOT/'projects'/name
    src=f/'source'
    vmap=(src/'maps'/(name+'.vmap')).read_text('utf8')
    data=json.loads((f/'layout.json').read_text('utf8'))
    js=(src/'scripts'/(name+'.js')).read_text('utf8')
    icons=src/'panorama/images'
    css=(src/f'panorama/styles/custom_game/{name}.css').read_text('utf8')
    tree=ET.parse(src/f'panorama/layout/custom_game/{name}.xml')
    controls=[b.attrib['id'] for b in tree.iter('Button')]
    assert set(controls)=={'Lang','Close',*('Key'+str(i) for i in range(12))}
    assert len(controls)==len(set(controls))
    assert '@' not in css and css.count('{')==css.count('}')
    assert vmap.count('"classname" "string" "worldspawn"')==1
    assert '"classname" "string" "point_script"' in vmap
    assert f'scripts/{name}.vjs' in vmap and f'panorama/layout/custom_game/{name}.vxml' in vmap
    assert not any(x in vmap+js for x in ['__WORLD__','BASE_MAP','/*PAYLOAD*/','vsem_setup','ClientCommand('])
    assert data==json.loads(js.split('const DATA=',1)[1].split(';\n',1)[0])
    ids=re.findall('"id" "elementid" "([^"]+)"',vmap)
    assert len(ids)==len(set(ids))
    for mat in set(re.findall('"([^"]+\\.vmat)"',vmap)):
        assert (src/mat).is_file() and (src/mat).with_suffix('.tga').is_file()
    if kind!='movement':assert (icons/f'overheadmaps/{name}_radar.png').is_file()
    if kind!='movement':assert (icons/f'map_icons/screenshots/1080p/{name}.png').is_file()
    if kind=='aim':
        for r in (10,16,24):
            for k in (0,1):assert f'"spot{r}_{k}"' in vmap
        assert len(re.findall('"shot[0-9]+"',vmap))==30
        assert vmap.count('"point_nav_walkable"')>=5
    if kind=='movement':
        assert len(data['spots'])==8
        assert 'info_player_terrorist' not in vmap and 'CMapMesh' not in vmap
        for m,rows in data['spots'].items():
            assert len(rows)>100 and all(len(row)==4 for row in rows)
            assert 'spawn_group_load vsem_movement' in (f/('game/cfg/maps/de_'+m+'.cfg')).read_text()
        for form in ['','_air','_left','_right','_land']:
            assert (src/f'models/vsem_movement/capy{form}.vmdl').is_file()
    if kind=='museum':
        assert len(data['galleries'])==10
        assert len(data['items'])==350
        assert sum(x['count'] for x in data['galleries'])==len(data['items'])
        for i,g in enumerate(data['galleries']):
            assert 0<g['count']<=48
            for k in range(g['start'],g['start']+g['count']):
                it=data['items'][k]
                assert it['room']==i and it['id']==k and it['scale']>0
                assert f'"item_{k}"' in vmap and 30<=it['pos'][2]<=175
    subprocess.run(['node','--input-type=module','--check'],input=js.encode('utf8'),check=True)
    print(name,'source OK')
if __name__=='__main__':
    for kind in ('museum',):check(kind)
    subprocess.run(['node',str(ROOT/'qa'/'simulation.mjs')],check=True)


