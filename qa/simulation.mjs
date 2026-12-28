// Run the actual generated scripts against a small in-memory CS2 interface.
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
function load(kind,initial=''){
    let t=0,think,pressed=0,captured=false,saved=initial,ground=true;
    const events={},fields={},names={},modes=[];
    const p={x:0,y:0,z:2},changes=[];
    const model=()=>({IsValid:()=>true,Teleport(q){this.pos=q.position},Move(q){this.pos=q.position},
        SetModelScale(n){this.scale=n},FireInput(e){changes.push(e.input)}});
    const camera={...model(),SetMode:v=>modes.push(v)};
    const pawn={...model(),pos:p,IsAlive:()=>true,SetEyeAngles(){},GetAbsOrigin(){return this.pos},
        GetEyePosition(){return {...this.pos,z:this.pos.z+64}},GetEyeAngles(){return {pitch:0,yaw:90,roll:0}},
        GetAbsVelocity:()=>({x:0,y:210,z:0}),GetGroundEntity:()=>ground?{}:undefined,GetCustomCamera:()=>camera,
        IsInputPressed:b=>!!(b&pressed),IsDucked:()=>false,GiveNamedItem(){},DestroyWeapons(){},SetHealth(){},SetArmor(){},SetHasHelmet(){}};
    const player={IsValid:()=>true,IsConnected:()=>true,IsBot:()=>false,GetPlayerSlot:()=>0,GetPlayerPawn:()=>pawn,GetTeamNumber:()=>2};
    const hud={...model(),SetHasClassForPlayer(){},SetInputCaptureEnabled(i,v){captured=v},IsInputCaptureEnabled(){return captured},
        SetDialogVariableStringForPlayer(i,key,name,v){fields[key+'/'+name]=v}};
    const api=new Proxy({GetMapName:()=>'de_mirage',TraceLine:({start,end})=>{const z=start.y>100?32:0;return {didHit:end.z<=z,normal:{z:1},end:{...end,z}}},TraceBox:()=>({didHit:false}),GetGameTime:()=>t,GetAllPlayerControllers:()=>[player],GetSaveData:()=>saved,
            SetSaveData:s=>{saved=s},SetThink:f=>{think=f},SetNextThink(){},IsDedicatedServer:()=>false},
        {get:(o,k)=>k in o?o[k]:fn=>{events[k]=fn}});
    const sandbox={Instance:api,Console:{Log(){},ServerCommand(){},GetConvarString:()=>'0',SetConvar(){}},
        Entities:{FindByName:n=>[n==='vsem_ui'?hud:(names[n]??=model())]}};
    const path=new URL('../projects/vsem_'+kind+'/source/scripts/vsem_'+kind+'.js',import.meta.url);
    let js=readFileSync(path,'utf8').replace(/^import[^\n]+\n/,'');
    if(kind==='movement')js=js.replace(/const DATA=.+;/,'const DATA={kind:"movement",cfg:[],spots:{mirage:[[0,150,32,90]]}};');
    vm.runInNewContext(js,sandbox,{filename:kind+'.js'});
    const tick=(delta=.13,key=0)=>{t+=delta;pressed=key;think()};
    const click=i=>events.OnCustomHudClicked({player,layout:hud,buttonId:'Key'+i});
    const chat=text=>events.OnPlayerChat({player,text});
    events.OnActivate();tick(.3);tick(1);
    assert(captured);
    return {tick,click,chat,events,pawn,names,fields,changes,modes,setGround:g=>ground=g,menu:()=>captured,raw:()=>saved,read:()=>JSON.parse(saved)['vsem_'+kind]};
}
{
    const g=load('museum');
    for(const id of [1,42,43,75,76,103,104,148,149,185,186,218,219,261,262,291,292,329,330,350]){
        g.chat("!item "+id);assert.equal(g.modes.at(-1),1);g.click(2);g.click(4);g.click(6);g.click(8);g.click(11);assert.equal(g.modes.at(-1),0);
    }
    g.chat('!item 350');g.click(1);g.click(9);
    assert.deepEqual(g.read().favs,[329]);
    g.click(11);assert.deepEqual(g.modes.slice(-2),[1,0]);
    assert(!g.menu());g.chat('!menu');g.click(10);assert.equal(g.modes.at(-1),1);
    g.chat('!item 0');g.chat('!item 351');g.chat('!menu');assert.equal(g.modes.at(-1),0);
}

console.log('Local script simulations OK');
