import { Instance, Entities, Console } from "cs_script/point_script";

const DATA=/*PAYLOAD*/;
const now=()=>Instance.GetGameTime();
const V=(x=0,y=0,z=0)=>({x,y,z});
const A=(yaw=90,pitch=0,roll=0)=>({pitch,yaw,roll});
const vec=xyz=>V(...xyz);
const speed=v=>Math.hypot(v.x,v.y);
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
const cycle=(n,len)=>(n%len+len)%len;
const pad=(n,k=2)=>('0000'+n).slice(-k);
const find=name=>Entities.FindByName(name)[0];
const live=p=>p?.IsValid()&&p.IsAlive();
const players=()=>Instance.GetAllPlayerControllers().filter(c=>c.IsValid()&&c.IsConnected());
const USE=1<<7,FIRE=1<<8,ALT=1<<9,RELOAD=1<<10,INSPECT=1<<12;
const log=m=>Console.Log('[VSEM '+DATA.kind+'] '+m);
const cmd=m=>Console.ServerCommand(m);
let host,pawn,hud,slot=-1,menu=false,ru=true,nextPaint=0,held=0,bindAt=0,joinedAt=0,disabled=false;
let labels={},cache={},envelope={},message='',messageEnd=0,save=null,raw='',canSave=false;
const tr=(en,russian)=>ru?russian:en;
function notice(text,sec=2){message=text;messageEnd=now()+sec;nextPaint=0}
function warp(pos,angles=A()){
    pawn.Teleport({position:pos,angles:A(angles.yaw),velocity:V()});
    pawn.SetEyeAngles(angles);
}
function load(){
    envelope={};canSave=false;save={schema:'vsem1/'+DATA.kind,records:{}};
    try{
        raw=Instance.GetSaveData()||'';
        if(raw&&raw!=='{}'){
            const obj=JSON.parse(raw);
            if(!obj||typeof obj!=='object'||Array.isArray(obj))return;
            envelope=obj;
            const data=obj['vsem_'+DATA.kind]??(obj.schema===save.schema?obj:null);
            if(data&&data.schema===save.schema&&data.records&&typeof data.records==='object')save=data;
        }
        ru=save.ru!==false;
        canSave=!Instance.IsDedicatedServer();
    }catch(e){log('Session records only')}
}
function store(){
    if(!canSave)return;
    try{
        if((Instance.GetSaveData()||'')!==raw){canSave=false;return}
        envelope['vsem_'+DATA.kind]=save;
        const s=JSON.stringify(envelope);
        if(s!==raw&&s.length<=14000){Instance.SetSaveData(s);raw=s}
    }catch(e){canSave=false}
}
function best(key,value,lower=false){
    let old=save.records[key];
    if(!Number.isFinite(value)||value<=0||(Number.isFinite(old)&&(lower?old<=value:old>=value)))return false;
    save.records[key]=value;store();return true;
}
function show(id,on){hud.SetHasClassForPlayer(slot,id,'Hidden',!on)}
function fields(panel,values){
    for(const k in values){
        const v=String(values[k]),key=panel+'/'+k;
        if(cache[key]===v)continue;
        hud.SetDialogVariableStringForPlayer(slot,panel,k,v);cache[key]=v;
    }
}
function bar(line,sub,tip=''){
    if(menu||now()<nextPaint)return;
    nextPaint=now()+.075;
    fields('Live',{line,sub,tip:now()<messageEnd?message:tip});
}
function drawMenu(head,sub,choices,foot,compact=false){
    labels={};
    const vars={head,sub,foot,locale:ru?'EN':'RU'};
    hud.SetHasClassForPlayer(slot,'Menu','Compact',compact);
    for(let i=0;i<6;i++){
        show('Row'+i,i*2<choices.length);
        for(let k=2*i;k<2*i+2;k++){
            const row=choices[k];
            show('Key'+k,!!row);
            if(!row)continue;
            labels['Key'+k]=row[0];vars['v'+k]=row[1];
            hud.SetHasClassForPlayer(slot,'Key'+k,'Hot',!!row[2]);
        }
    }
    fields('Menu',vars);
}
function present(open){
    menu=open;nextPaint=0;
    show('Menu',open);show('Live',!open);
    hud.SetInputCaptureEnabled(slot,open);
    if(open)mode.paint();
}
function choose(key){
    if(!menu||!pawn||!live(pawn))return;
    if(key==='Lang'){ru=!ru;save.ru=ru;store()}
    else if(key==='Close')mode.close();
    else if(labels[key])mode.action(labels[key]);
    if(menu)mode.paint();
}
function detach(){
    if(hud?.IsValid()&&slot>=0){
        hud.SetInputCaptureEnabled(slot,false);
        show('Menu',false);show('Live',false);
    }
    if(pawn)mode.stop();
    pawn=undefined;host=undefined;slot=-1;menu=false;
}
function tick(){
    Instance.SetNextThink(now()+1/64);
    if(disabled)return;
    const humans=players().filter(c=>!c.IsBot());
    if(humans.length!==1){
        if(host)detach();
        return;
    }
    const c=humans[0];
    if(host&&host!==c)detach();
    if(!host){
        hud=find('vsem_ui');if(!hud)return;
        host=c;slot=c.GetPlayerSlot();joinedAt=now()+1.4;bindAt=now()+.45;load();
    }
    if(!hud?.IsValid()){detach();return}
    if(c.GetTeamNumber()===0&&now()>joinedAt){c.JoinTeam(2);joinedAt=now()+5;return}
    const p=c.GetPlayerPawn();
    if(!live(p)||now()<bindAt)return;
    if(pawn!==p){
        pawn=p;cache={};held=0;messageEnd=0;
        mode.ready();present(true);log('ready');
    }
    let next=0;
    for(const k of [USE,RELOAD,INSPECT,FIRE,ALT])if(p.IsInputPressed(k))next|=k;
    const down=next&~held;held=next;
    if(menu){if(down&USE)choose('Close');return}
    mode.tick(down,now());
}
Instance.OnActivate(()=>{
    if(Instance.IsDedicatedServer()){disabled=true;return}
    for(const s of DATA.cfg)cmd(s);
    Instance.SetThink(tick);Instance.SetNextThink(now()+.2);
});
Instance.OnCustomHudClicked(({player,layout,buttonId})=>{
    if(player===host&&layout===hud&&menu&&hud.IsInputCaptureEnabled(slot))choose(buttonId);
});
Instance.OnPlayerChat(({player,text})=>{
    if(player!==host||!live(pawn))return;
    if(text==='!ru'||text==='!en'){ru=text==='!ru';save.ru=ru;store();if(menu)mode.paint();return}
    if(text==='!menu'){mode.open();return}
    mode.chat?.(text);
});
Instance.OnPlayerReset(({player})=>{
    if(player.GetPlayerController()!==host)return;
    if(pawn)mode.stop();
    pawn=undefined;bindAt=now()+.42;
});
Instance.OnPlayerDisconnect(({playerSlot})=>{if(slot===playerSlot)detach()});
Instance.OnModifyPlayerDamage(e=>{
    if(!host||!pawn)return;
    return mode.damage?mode.damage(e):{abort:true};
});

