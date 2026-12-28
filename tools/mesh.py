"""VSEM Hammer geometry and materials."""
from pathlib import Path
import math
from uuid import NAMESPACE_URL, uuid5


ROOT=Path(__file__).resolve().parent
CENTER=(0,0,0)
PALETTE={"floor":(48,55,60),"rail":(32,38,42),"panel":(65,73,79),"inset":(22,26,30),
         "amber":(237,111,34),"white":(209,215,209),"mint":(109,185,164)}


def val(v):
    if isinstance(v,(tuple,list)):return " ".join(val(x) for x in v)
    if isinstance(v,float):return f"{v:.5f}".rstrip("0").rstrip(".") or "0"
    return str(v)


def prop(k,t,v):return f'"{k}" "{t}" "{val(v)}"'
def arr(k,t,values):return f'"{k}" "{t}_array" ['+",".join('"'+val(v)+'"' for v in values)+']'
def uuid(key):return str(uuid5(NAMESPACE_URL,"vsem-trio/"+key))
def block(k,t,parts):return f'"{k}" "{t}" {{'+"\n".join(parts)+'}' if k else f'"{t}" {{'+"\n".join(parts)+'}'
def ident(key):return prop("id","elementid",uuid(key))
def els(k,entries):return f'"{k}" "element_array" ['+",\n".join(entries)+']'
def world(p):return [round(a+b,4) for a,b in zip(CENTER,p)]


def streams(name,key,count,defs):
    stream=[]
    for sem,kind,values,flags in defs:
        stream.append(block(None,"CDmePolygonMeshDataStream",[
            ident(key+"/"+name+"/"+sem),prop("name","string",sem+":0"),prop("standardAttributeName","string",sem),
            prop("semanticName","string",sem),prop("semanticIndex","int",0),prop("vertexBufferLocation","int",0),
            prop("dataStateFlags","int",flags),prop("subdivisionBinding","element",""),arr("data",kind,values)]))
    return block(name,"CDmePolygonMeshDataArray",[ident(key+"/"+name),prop("size","int",count),els("streams",stream)])


def box(key,node,a,b,material,lean=0,turn=0):
    x,y,z=a;xx,yy,zz=b
    pts=[(x,y,z),(xx,y,z),(xx,yy,z),(x,yy,z),(x,y,zz),(xx,y,zz),(xx,yy,zz),(x,yy,zz)]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    normals=[(0,0,-1),(0,0,1),(0,-1,0),(1,0,0),(0,1,0),(-1,0,0)]
    transform=rotation(lean,turn)
    centre=[(u+v)/2 for u,v in zip(a,b)]
    original=pts
    pts=[tuple(t+c for t,c in zip(transform(tuple(u-v for u,v in zip(p,centre))),centre)) for p in pts]
    normals=[transform(n) for n in normals]
    half=[(f[i],f[(i+1)%4]) for f in faces for i in range(4)]
    pair={p:i for i,p in enumerate(half)}
    undirected={p:i for i,p in enumerate(dict.fromkeys(tuple(sorted(e)) for e in half))}
    uv=[];tangents=[];axisu=[];axisv=[]
    for sx,sy,sz in [(0,0,-1),(0,0,1),(0,-1,0),(1,0,0),(0,1,0),(-1,0,0)]:
        u=(0,1,0) if sx else (1,0,0)
        v=(0,1,0) if sz else (0,0,1)
        axisu.append((*transform(u),0));axisv.append((*transform(v),0))
        face=faces[len(axisu)-1]
        for i in range(4):
            p=original[face[(i+1)%4]]
            uv.append((sum(a*b for a,b in zip(u,p))/64,sum(a*b for a,b in zip(v,p))/64))
            tangents.append((*transform(u),1))
    topology={"vertexEdgeIndices":[next(i for i,(a,_) in enumerate(half) if a==n) for n in range(8)],
              "vertexDataIndices":range(8),"edgeVertexIndices":[b for a,b in half],"edgeOppositeIndices":[pair[(b,a)] for a,b in half],
              "edgeNextIndices":[i//4*4+(i+1)%4 for i in range(24)],"edgeFaceIndices":[i//4 for i in range(24)],
              "edgeDataIndices":[undirected[tuple(sorted(e))] for e in half],"edgeVertexDataIndices":range(24),
              "faceEdgeIndices":range(0,24,4),"faceDataIndices":range(6)}
    mesh=[ident(key+"/poly"),prop("name","string","meshData"),*(arr(k,"int",v) for k,v in topology.items()),
          arr("materials","string",["materials/BASE_MAP/"+material+".vmat"]),
          streams("vertexData",key,8,[("position","vector3",pts,3)]),
          streams("faceVertexData",key,24,[("texcoord","vector2",uv,1),("normal","vector3",[n for n in normals for _ in range(4)],1),("tangent","vector4",tangents,1)]),
          streams("edgeData",key,12,[("flags","int",[0]*12,3)]),
          streams("faceData",key,6,[("textureScale","vector2",[(.25,.25)]*6,0),("textureAxisU","vector4",axisu,0),
                ("textureAxisV","vector4",axisv,0),("materialindex","int",[0]*6,8),("flags","int",[0]*6,3),("lightmapScaleBias","int",[0]*6,1)]),
          block("subdivisionData","CDmePolygonMeshSubdivisionData",[ident(key+"/sub"),arr("subdivisionLevels","int",[0]*24),els("streams",[])])]
    return block(None,"CMapMesh",[ident(key),prop("nodeID","int",node),els("children",[]),prop("physicsType","string","default"),
          prop("tintColor","color",(255,255,255,255)),prop("renderAmt","int",255),prop("bakelighting","bool",0),prop("smoothingAngle","float",0),
          block("meshData","CDmePolygonMesh",mesh),prop("origin","vector3",(0,0,0)),prop("angles","qangle",(0,0,0)),prop("scales","vector3",(1,1,1))])


def entity(key,node,props,origin,angles=(0,0,0),children=(),connections=()):
    return block(None,"CMapEntity",[ident(key),prop("nodeID","int",node),els("children",children),els("connectionsData",connections),
        block("entity_properties","EditGameClassProps",[ident(key+"/props"),*(prop(k,"string",v) for k,v in props.items())]),
        prop("origin","vector3",origin),prop("angles","qangle",angles),prop("scales","vector3",(1,1,1)),prop("editorOnly","bool",0)])




def rotation(lean,turn):
    # Slope around +Y, then yaw around +Z. Geometry and normals share the transform.
    a,b=map(math.radians,(lean,turn))
    ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
    def transform(p):
        x,y,z=p
        u=ca*x+sa*z
        return cb*u-sb*y,sb*u+cb*y,ca*z-sa*x
    return transform
