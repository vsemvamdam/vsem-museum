"""Install or remove the local map. Never replace existing files."""
from pathlib import Path
import argparse,hashlib,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from capture import active

def digest(data):return hashlib.sha256(data).hexdigest()
def plan(staging,stock,store):
    for kind in ('museum',):
        name='vsem_'+kind
        base=staging/name
        for suffix in ('.vpk','_dir.vpk','_000.vpk'):
            key=name+suffix
            yield store/kind/(kind+suffix),(base/key).read_bytes()
        if kind!='movement':yield stock/'maps'/(name+'.vpk'),(base/'maps'/(name+'.vpk')).read_bytes()
        ref=(store/kind/(kind+'.vpk')).as_posix()
        if any(v in ref for v in [' ','"',';','\n','\r']):raise ValueError('Choose a simple path without spaces for --store.')
        maps=['mirage','dust2','inferno','ancient','anubis','nuke','cache','overpass'] if kind=='movement' else [kind]
        for m in maps:
            level=('de_'+m) if kind=='movement' else name
            yield stock/'cfg/vsem_trio'/(m+'.cfg'),(
                'game_type 3\ngame_mode 0\nsv_lan 1\nmap '+level+' customgamemode='+ref+'\n').encode('utf8')
        if kind=='movement':
            yield stock/'cfg/vsem_trio/movement.cfg',b'exec vsem_trio/mirage\n'
            
def install(staging,game,store,remove):
    active()
    files=dict(plan(staging,game,store))
    for dest,data in files.items():
        if dest.is_symlink() or dest.resolve()!=dest:raise ValueError('Unexpected path '+str(dest))
        if dest.exists() and (not dest.is_file() or digest(dest.read_bytes())!=digest(data)):
            raise FileExistsError(f'Existing file differs, leaving it in place: {dest}')
    created=[]
    if remove:
        for dest,data in files.items():
            if dest.exists() and dest.read_bytes()==data:dest.unlink()
        print('Removed matching map files.');return
    try:
        for dest,data in files.items():
            if dest.exists():continue
            dest.parent.mkdir(exist_ok=True,parents=True)
            with dest.open('xb') as f:
                created.append(dest);f.write(data)
        if not all(p.read_bytes()==data for p,data in files.items()):raise IOError('Installation verification failed')
    except BaseException:
        for p in created:
            if p.is_file() and p.read_bytes()==files[p]:p.unlink()
        raise
    print('Installed and verified',len(files),'files.')
    for kind in ('museum',):print('exec vsem_trio/'+kind)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'compiled')
    parser.add_argument('--game',type=Path,help='CS2 installation directory')
    parser.add_argument('--store',type=Path,help='Local path without spaces for add-on resources')
    parser.add_argument('--remove',action='store_true')
    args=parser.parse_args()
    steam,_=active()
    game=args.game or steam/'steamapps/common/Counter-Strike Global Offensive'
    install(args.source,(game/'game/csgo').resolve(strict=True),(args.store or Path.home()/'VSEM/Trio').resolve(),args.remove)

