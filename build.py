"""Build VSEM add-ons in a private staging directory on Windows, after closing CS2."""
from __future__ import annotations
import argparse
from pathlib import Path
import shutil, sys, subprocess, tempfile
from datetime import datetime
from tools.vpk import sdk_workspace,validate_vpk,pack_resources

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import guard
from capture import active
NAMES=['museum']

def guarded_compile(args,report):
    with guard.locked():
        g=guard.Guard()
        session=g.before('tools')['session']
    state='cancelled'
    try:
        active()
        state='interrupted'
        report.parent.mkdir(parents=True,exist_ok=True)
        with report.open('xb') as stream:
            rc=subprocess.run([str(x) for x in args],stdout=stream,stderr=subprocess.STDOUT,
                              creationflags=subprocess.CREATE_NO_WINDOW)
        if rc.returncode==0:state='normal'
        rc.check_returncode()
        if b'RESOURCE COMPILE ERROR' in report.read_bytes():raise RuntimeError(f'See {report}')
    finally:
        with guard.locked():
            result=g.compare(session,state)
        if result['changes'] or not result['closed']:
            raise RuntimeError('Profile or display changed during compilation. Inspect the private session records before continuing.')

def build(kind,sdk,output,logs):
    name='vsem_'+kind
    input_root=ROOT/'projects'/name
    source=sdk/'content/csgo_addons'/name
    target=sdk/'game/csgo_addons'/name
    target.mkdir(parents=True)
    shutil.copytree(input_root/'source',source)
    assets=[
        f'panorama/images/map_icons/screenshots/1080p/{name}_png.vtex',
        f'panorama/images/overheadmaps/{name}_radar_psd.vtex',
        f'materials/{name}/*.vmat',
        f'scripts/{name}.js',
        f'panorama/styles/custom_game/{name}.css',
        f'panorama/layout/custom_game/{name}.xml',
        f'maps/{name}.vmap'
    ]
    if kind=='movement':assets=['materials/vsem_movement/capy_fur.vmat','models/vsem_movement/*.vmdl']+assets[3:]
    for i,asset in enumerate(assets):
        args=[sdk/'game/bin/win64/resourcecompiler.exe','-game',sdk/'game/csgo','-addon',name,
              '-i',source/asset,'-f','-nop4']
        if asset.endswith('.vmap'):args.extend(['-nolightmap','-novis'])
        print('Compiling',asset,flush=True)
        guarded_compile(args,logs/name/(str(i)+'-'+Path(asset).suffix[1:]+'.log'))
    entries={p.relative_to(target).as_posix():p.read_bytes() for p in target.rglob('*')
             if p.is_file() and p.suffix in {'.vjs_c','.vxml_c','.vcss_c','.vmat_c','.vtex_c','.vmdl_c','.vmesh_c','.vpk'}}
    for base in [input_root/'game',source]:
        for p in base.rglob('*'):
            if p.is_file() and p.suffix in {'.txt','.cfg'}:entries[p.relative_to(base).as_posix()]=p.read_bytes()
    map_key='maps/'+name+'.vpk'
    js_key=f'scripts/{name}.vjs_c'
    required={map_key,js_key,f'panorama/layout/custom_game/{name}.vxml_c',f'panorama/styles/custom_game/{name}.vcss_c',
              'addoninfo.txt',f'cfg/{name}.cfg',f'cfg/maps/{name}.cfg',f'resource/overviews/{name}.txt'}
    required.update(p.relative_to(source).as_posix()+'_c' for p in source.rglob('*') if p.suffix in ('.vmat','.vtex'))
    if kind=='movement':
        required.discard(f'resource/overviews/{name}.txt')
        required.update('models/vsem_movement/capy'+s+'.vmdl_c' for s in ('','_left','_right','_air','_land'))
    if missing:=required-entries.keys():raise ValueError('Missing assets '+str(sorted(missing)))
    if (source/f'scripts/{name}.js').read_bytes() not in entries[js_key]:
        raise ValueError('Compiled script does not match its source')
    inside=validate_vpk(entries[map_key],{})
    if kind=='aim' and len(inside.get(f'maps/{name}.nav',b''))<200:
        raise ValueError('AIM requires generated navigation for bots')
    pack_resources(entries,name,output/name)
    (output/name/'maps').mkdir()
    (output/name/map_key).write_bytes(entries[map_key])
    print('Built',name,flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk',type=Path,help='Folder containing game and content')
    parser.add_argument('--only',choices=NAMES)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--local',action='store_true',help='Produce a standalone build with release.json')
    parser.add_argument('--version',help='Explicit X.Y.Z version for --local')
    args=parser.parse_args()
    if args.local != bool(args.version):
        parser.error('--local and --version X.Y.Z are required together')
    if args.local:
        from trio_installer import version
        version(args.version)
    steam,_=active()
    installed=(args.sdk or steam/'steamapps/common/Counter-Strike Global Offensive').resolve(strict=True)
    stamp=datetime.now().strftime('%Y%m%d-%H%M%S')
    out=(args.out or ROOT/'build'/stamp).resolve()
    logs=ROOT/'private'/'compile'/stamp
    out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='vsem-') as d:
        sdk=sdk_workspace(installed,Path(d))
        for kind in [args.only] if args.only else NAMES:
            build(kind,sdk,out,logs)
            if args.local:
                from trio_installer import write_manifest
                write_manifest(kind,out,args.version)
if __name__=='__main__':main()
