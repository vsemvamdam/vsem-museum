const mode=(()=>{
    const halls=DATA.galleries,items=DATA.items;
    let room=0,current=0,view=null,pick=null,nearby=null,aimTime=0,bookmarkOnly=false;
    const hallName=i=>pad(i+1)+'   '+(ru?halls[i].ru:halls[i].en);
    const data=()=>halls[room];
    function adjust(item,pos,yaw=0,roll=0,zoom=1){
        const obj=find('item_'+item.id);
        if(!obj?.IsValid())return false;
        const k=item.scale*zoom;
        const [dx,dy,dz]=item.center,a=yaw*Math.PI/180,b=roll*Math.PI/180;
        const u=dy*Math.cos(b)-dz*Math.sin(b);
        const v=dy*Math.sin(b)+dz*Math.cos(b);
        obj.SetModelScale(k);
        obj.Teleport({position:V(pos.x-k*(dx*Math.cos(a)-u*Math.sin(a)),
                            pos.y-k*(dx*Math.sin(a)+u*Math.cos(a)),pos.z-k*v),angles:A(yaw,0,roll)});
        return true;
    }
    function putBack(){
        if(view){
            const item=items[current];adjust(item,vec(item.pos));
        }
    }
    function stop(){
        if(!view)return;
        putBack();
        if(live(pawn))pawn.GetCustomCamera().SetMode(0);
        view=null;
    }
    function open(){stop();bookmarkOnly=false;present(true)}
    function go(i){
        stop();room=i;present(false);pick=null;aimTime=0;
        const h=data();warp(V(h.x,h.y-253,2),A(90,-10));
    }
    function close(){
        stop();present(false);pick=null;aimTime=0;
    }
    function render(){
        const obj=items[current];
        if(!adjust(obj,V(0,-982,105),view.turn,view.tilt,view.scale)){
            log('Model unavailable '+obj.id);
        }
    }
    function inspect(i){
        const item=items[i];if(!item)return;
        if(view)putBack();
        else{
            const cam=pawn.GetCustomCamera();
            cam.Teleport({position:V(0,-1130,105),angles:A()});cam.SetMode(1);
        }
        current=i;log('inspect '+(i+1));room=item.room;view={turn:0,tilt:0,scale:3.35};render();present(true);
    }
    function neighbours(direction){
        if(bookmarkOnly&&save.favs.length){
            const i=save.favs.indexOf(current);
            inspect(save.favs[cycle(i+direction,save.favs.length)]);return;
        }
        const h=data();
        inspect(h.start+cycle(current-h.start+direction,h.count));
    }
    function paint(){
        const h=data();
        if(!view){
            const opts=halls.map((g,k)=>['g'+k,hallName(k)+'   /   '+g.count,k===room]);
            opts.push(['star',tr('Favourites','Избранное')+'   '+save.favs.length],['walk',tr('Walk the gallery','Прогулка'),true]);
            drawMenu(tr('Collection','Коллекция')+'     /     '+items.length,
                tr('Choose a gallery or enter !item 125 in chat.','Выберите зал или введите !item 125 в чате.'),opts,
                tr('E   Details      F   Inspect      !menu   Galleries','E   Карточка      F   Осмотр      !menu   Залы'));return;
        }
        const item=items[current],star=save.favs.includes(current);
        const line=bookmarkOnly?tr('Favourites','Избранное'):hallName(room);
        const opts=[
            ['prev',tr('‹   Previous','‹   Назад')],['next',tr('Next   ›','Дальше   ›')],
            ['left','− 30°'],['right','+ 30°'],
            ['up',tr('Tilt up','Наклон вверх')],['down',tr('Tilt down','Наклон вниз')],
            ['in',tr('Zoom +','Ближе')],['out',tr('Zoom −','Дальше')],
            ['flip',tr('Reverse','Оборот')],['pin',star?tr('Unpin','Убрать'):tr('Pin','В избранное'),star],
            ['home',tr('All rooms','Все залы')],['back',tr('To cabinet','К витрине'),true]
        ];
        drawMenu(item.title,line+'    /    '+pad(current+1,3)+'    /    '+Math.round(view.scale/3.35*100)+'%',opts,
            ru?h.detail:h.sub,true);
    }
    function action(key){
        if(/^g[0-9]$/.test(key)){go(Number(key[1]));return}
        if(key==='walk'){close();return}
        if(key==='star'){
            if(save.favs.length){bookmarkOnly=true;inspect(save.favs[0])}
            else{close();notice(tr('Press F on an item and choose Pin.','Наведитесь на предмет, нажмите F и выберите «В избранное».'))}
            return;
        }
        if(!view)return;
        switch(key){
            case 'prev':neighbours(-1);return;
            case 'next':neighbours(1);return;
            case 'home':open();return;
            case 'back':go(room);return;
            case 'pin':{
                const i=save.favs.indexOf(current);
                if(i>=0){save.favs.splice(i,1);bookmarkOnly=false}
                else save.favs.push(current);
                store();return;
            }
            case 'left':view.turn-=30;break;
            case 'right':view.turn+=30;break;
            case 'up':view.tilt=clamp(view.tilt+15,-90,90);break;
            case 'down':view.tilt=clamp(view.tilt-15,-90,90);break;
            case 'flip':view.turn+=180;break;
            case 'out':view.scale=Math.max(1.1,view.scale-.6);break;
            case 'in':view.scale=Math.min(5.15,view.scale+.6);break;
        }
        render();
    }
    function gaze(){
        const eye=pawn.GetEyePosition(),a=pawn.GetEyeAngles(),yaw=a.yaw*Math.PI/180,pitch=a.pitch*Math.PI/180;
        const dy=Math.sin(yaw)*Math.cos(pitch);
        pick=null;nearby=null;
        for(const h of halls){
            const gap=h.y-38-eye.y;
            if(gap<-22||gap>458||Math.abs(eye.x-h.x)>549)continue;
            nearby=h;room=items[h.start].room;
            if(dy<=.1||gap<0)continue;
            const dist=gap/dy,x=eye.x+dist*Math.cos(yaw)*Math.cos(pitch),z=eye.z-dist*Math.sin(pitch);
            let radius=25;
            for(let i=h.start;i<h.start+h.count;i++){
                const it=items[i],d=Math.hypot(it.pos[0]-x,it.pos[2]-z);
                if(d<radius){pick=it;radius=d}
            }
        }
    }
    function tick(down,t){
        if(t>=aimTime||down&(USE|INSPECT)){gaze();aimTime=t+.06}
        if(down&INSPECT&&pick){bookmarkOnly=false;inspect(pick.id);return}
        if(down&USE){
            if(!pick){open();return}
            notice((ru?data().detail:data().sub)+'   ·   '+(pick.id-data().start+1)+' / '+data().count,3.2);
        }
        if(pick){
            bar(pad(pick.id+1,3)+'     '+pick.title,hallName(room),tr('E Details   /   F Inspect','E Карточка   /   F Осмотр'));
        }else{
            bar(nearby?hallName(room):'VSEM    /    MUSEUM',nearby?(ru?nearby.detail:nearby.sub):items.length+tr(' exhibits',' экспонатов'),
               tr('E Galleries   /   F Inspect','E Залы   /   F Осмотр'));
        }
    }
    function chat(text){
        const g=/^!hall\s+(10|[1-9])$/i.exec(text);
        if(g){go(Number(g[1])-1);return}
        const m=/^!item\s+(\d{1,3})$/i.exec(text);
        if(m&&items[Number(m[1])-1]){bookmarkOnly=false;inspect(Number(m[1])-1)}
    }
    function ready(){
        pawn.DestroyWeapons();pawn.GiveNamedItem('weapon_knife',true);
        save.favs=Array.isArray(save.favs)?save.favs.filter(n=>Number.isInteger(n)&&!!items[n]):[];
        for(const it of items)adjust(it,vec(it.pos));
        warp(V(0,-257,3));
    }
    return {tick,chat,action,ready,open,stop,paint,close};
})();
