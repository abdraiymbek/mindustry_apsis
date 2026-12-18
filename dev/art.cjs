// Original 32 px/tile vector sprites. North is up, belts flow right.
// Coordinates are normalized to a 100-unit engineering grid.
const {createCanvas}=require('@napi-rs/canvas'), fs=require('fs');
const D='#17202c',K='#263342',S='#475769',M='#708396',L='#acbfcb',W='#e3f2ed',T='#77ead4',B='#62b7ee',Y='#ffb56c',P='#d2a8ff',R='#f47760';
let g,c,key,sz;
function start(id,size=64){
  c=createCanvas(size,size); g=c.getContext('2d'); key=id;sz=size;
  g.scale(size/100,size/100);g.lineJoin='bevel';
}
function save(name=key){
  let path=name==='icon'?'icon.png':'sprites/'+name+'.png';
  fs.mkdirSync(require('path').dirname(path),{recursive:true});
  fs.writeFileSync(path,c.toBuffer('image/png'));
}
function rect(col,x,y,w,h){g.fillStyle=col;g.fillRect(x,y,w,h)}
function poly(col,...v){g.fillStyle=col;g.beginPath();for(let i=0;i<v.length;i+=2)g.lineTo(v[i],v[i+1]);g.closePath();g.fill()}
function disk(col,x,y,r){g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.fill()}
function ring(col,x,y,r,w=2){g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.stroke()}
function line(col,w,...v){g.strokeStyle=col;g.lineWidth=w;g.beginPath();for(let i=0;i<v.length;i+=2)g.lineTo(v[i],v[i+1]);g.stroke()}
function turn(deg,fn){g.save();g.translate(50,50);g.rotate(deg*Math.PI/180);g.translate(-50,-50);fn();g.restore()}
function repeat(n,fn){for(let i=0;i<n;i++)turn(i*360/n,()=>fn(i))}
function mirror(fn){fn();g.save();g.translate(100,0);g.scale(-1,1);fn();g.restore()}
function bevel(col,x,y,w,h,b=4){
  poly(col,x+b,y,x+w-b,y,x+w,y+b,x+w,y+h-b,x+w-b,y+h,x+b,y+h,x,y+h-b,x,y+b);
}
function plate(x,y,w,h,col=M,b=4){
  bevel(D,x-1,y-1,w+2,h+2,b);bevel(S,x,y,w,h,b);bevel(col,x,y,w,h-3,b);
  line(L,1.6,x+1,y+b,x+b,y+1,x+w-b,y+1);
}
function deck(ac=T){
  rect(D,0,0,100,100);bevel(S,1,1,98,98,5);bevel(M,2,2,96,94,5);bevel(K,5,5,90,90,6);bevel(D,8,8,84,84,9);
  repeat(4,()=>{plate(7,7,17,11,M,2);rect(ac,10,10,7,3);rect(S,28,4,44,3);rect(K,32,4,36,2);
    line(S,2,9,22,9,77);for(let i=0;i<4;i++)rect(M,6,34+9*i,5,4)});
}
function hub(r,ac=T,x=50,y=50){
  for(const [v,co] of [[1,D],[.92,L],[.84,M],[.7,S],[.58,D],[.45,ac],[.32,K]])disk(co,x,y,r*v);
}
function vent(x,y,w,h){bevel(D,x,y,w,h,2);for(let i=2;i<h-1;i+=4)rect(S,x+1,y+i,w-2,1.9)}
function glow(col=T){repeat(4,()=>{rect(col,42,13,16,3);rect(col,47,19,6,2)})}
function mark(ac,sh){
  if(sh==='plus')repeat(4,()=>rect(ac,43,22,14,30));
  else if(sh==='shield')poly(ac,50,17,77,29,74,59,50,82,26,59,23,29);
  else if(sh==='arrow')poly(ac,22,20,45,20,75,50,45,80,22,80,51,50);
  else ring(ac,50,50,22,8);
}
const data=folder=>fs.readdirSync('content/'+folder).filter(x=>x.endsWith('.json')&&!x.startsWith('.')).sort().map(x=>[x.slice(0,-5),JSON.parse(fs.readFileSync('content/'+folder+'/'+x))]);
function shade(hex,f){return '#'+hex.match(/../g).map(x=>Math.min(255,Math.round(parseInt(x,16)*f)).toString(16).padStart(2,'0')).join('')}
function rock(color,x,y,r){
  let a='#'+color,b=shade(color,.62),l=shade(color,1.25);
  poly(D,x-r,y,x-r*.48,y-r,x+.4*r,y-r,x+r,y-.3*r,x+r*.72,y+.84*r,x-.34*r,y+r);
  poly(b,x-.86*r,y,x-.38*r,y-.84*r,x+.29*r,y-.83*r,x+.89*r,y-.24*r,x+r*.6,y+.7*r,x-.31*r,y+.86*r);
  poly(a,x-.83*r,y,x-.38*r,y-.84*r,x+.29*r,y-.83*r,x+.88*r,y-.24*r,x+.04*r,y+.37*r);
  poly(l,x-.83*r,y,x-.38*r,y-.84*r,x+.29*r,y-.83*r,x-.04*r,y-.25*r);
}
for(const [id,d] of data('items')){
  const a='#'+d.color;
  start(id,32);
  if(d.hardness)rock(d.color,50,50,42);
  else if(id==='plate'||id==='laminate'){
    for(let j=2;j>=0;j--){let y=j*13;
      poly(D,4,30+y,58,6+y,96,27+y,96,46+y,41,71+y,4,50+y);
      poly(shade(d.color,.55),9,34+y,91,28+y,91,43+y,41,65+y,9,47+y);
      poly(a,8,31+y,58,10+y,91,28+y,41,51+y);
      line(W,3,10,31+y,41,48+y,88,28+y);
    }
  }else if(id==='pellet'||id==='coilpack'){
    disk(D,50,50,44);ring(a,50,50,32,13);disk(id==='pellet'?W:S,50,50,15);
    repeat(id==='pellet'?4:8,()=>{rect(K,43,6,14,23);rect(a,46,7,8,18)});
  }else if(id==='truss'){
    turn(-30,()=>{rect(D,9,25,82,50);line(a,7,12,32,30,68,50,32,70,68,88,32);rect(a,7,24,86,8);rect(a,68,24,25,8);rect(a,7,68,86,8)});
  }else{
    turn(id==='optic'?45:0,()=>{repeat(4,()=>{for(let j=0;j<4;j++)rect(L,26+j*14,7,7,16)});
      bevel(D,15,15,70,70,9);bevel(a,21,21,58,58,6);bevel(K,30,30,40,40,5);
      if(id==='cermet')repeat(4,()=>rect(a,32,32,15,15));else disk(a,50,50,13);});
  }
  save();
  if(d.hardness)for(let j=0;j<3;j++){
    start('blocks/environment/seam-'+id+(j+1),32);
    turn(j*90,()=>{rock(d.color,31,27,20);rock(d.color,68,43,22);rock(d.color,37,73,18);rock(d.color,80,81,10)});
    save();
  }
}
function belt(id,water){
  for(let i=0;i<(water?5:7);i++)for(let j=0;j<(water?1:4);j++){
    start(water?id+'-top-'+i:id+'-'+i+'-'+j,32);
    if(!water)rect(D,0,0,100,100);
    let openings=[[0,2],[0,3],[0,1,2],[0,1,2,3],[0,1,3],[0,2],[0,2]][i];
    repeat(4,k=>{if(!openings.includes(k))rect(S,84,0,16,100);
      else {rect(M,48,4,52,11);rect(M,48,85,52,11);rect(L,50,6,50,3);rect(K,50,90,50,4)}});
    if(water){rect(B,76,4,7,12);rect(B,76,84,7,12)}
    else {
      for(let x=-50+j*12.5;x<100;x+=50)line(S,5,x,22,x+13,50,x,78);
      line(id==='line'?Y:T,8,38,27,59,50,38,73);
    }
    save();if(!i&&!j)save(id);
    if(water){start(id+'-bottom-'+i,32);rect(D,0,0,100,100);save()}
  }
  if(water){start(id+'-cap',32);rect(M,80,6,15,88);save()}
}
function airframe(id,d){
  let v=Math.round(d.hitSize*2.65)*2,ac=({pilot:T,tender:Y,kitewing:Y,petrel:'#acdb84',albatross:B,sidereal:P,strider:Y,outrider:B,breakfront:T})[id];
  start(id,v);
  if(d.flying){
    const heavy=id==='sidereal',dart=id==='kitewing';
    mirror(()=>{
      if(heavy){poly(S,36,16,22,30,18,83,28,91,39,59);plate(20,29,10,49,L,3);rect(ac,21,71,8,4)}
      poly(S,43,21,5,dart?85:65,8,84,32,72,45,77);
      poly(L,42,24,6,dart?84:64,31,57,44,61);
      poly(M,36,50,8,78,29,68,40,72);
      if(id==='petrel'||id==='tender'){bevel(W,8,37,18,37,5);rect(ac,10,43,14,7);vent(12,55,10,15)}
      if(id==='albatross'){poly(W,15,22,11,70,22,64,21,34);rect(ac,13,42,6,8)}
      poly(ac,7,69,22,59,19,67,7,76);
      bevel(K,29,51,13,41,3);rect(ac,31,84,9,6);rect(S,31,58,9,19);
    });
    poly(S,50,3,66,46,61,88,39,88,34,46);
    poly(W,50,3,50,79,38,66,39,35);poly(L,50,3,61,35,62,66,50,79);
    poly(K,50,19,56,36,50,43,44,36);poly(ac,50,22,53,35,47,35);
    rect(D,44,66,12,13);rect(ac,46,69,8,4);
  }else{
    mirror(()=>{plate(8,22,27,56,M);rect(ac,10,30,23,7);vent(13,49,16,22)});
    plate(28,11,44,76,L,10);bevel(K,32,19,36,52,7);rect(ac,37,24,26,8);
    hub(16,ac);vent(37,71,26,10);
    if(id==='breakfront')mirror(()=>{plate(7,10,24,23,W);rect(T,11,17,16,6)});
  }
  save();
  start(id+'-cell',v);bevel('#ffffff',45,46,10,10,2);save();
  if(!d.flying){
    start(id+'-base',v);plate(14,28,72,44,S,9);save();
    start(id+'-leg',v);plate(37,22,26,62,M,8);rect(K,39,33,22,15);rect(L,40,58,21,9);save();
  }
  if(id==='tender')return;start(id+'-gun',Math.max(20,Math.round(v*.72)));
  if(id==='petrel'||id==='albatross'){plate(33,13,34,64,M);repeat(2,()=>rect(ac,39,17,22,11));vent(40,33,20,25)}
  else {rect(K,43,4,14,48);rect(L,46,5,6,38);rect(ac,42,7,16,6);plate(34,35,32,41,M);rect(K,38,44,24,20);rect(ac,42,47,16,5)}
  save();
}
for(const [id,d] of data('units'))airframe(id,d);
function cannon(id,d,a,z){
  start(id+'-base',z);deck(a);hub(41,S);save();
  start(id,z);disk(D,50,55,32);disk(S,50,55,29);
  if(id==='kestrel'||id==='zenith-array'){
    mirror(()=>{plate(12,17,32,63,M,5);bevel(D,15,20,26,51,4);
      for(let row=0;row<(id==='kestrel'?2:4);row++)for(let col=0;col<2;col++){
        let x=22+col*12,y=28+row*(id==='kestrel'?24:12);
        disk(S,x,y,5.8);disk(a,x,y,3.8);
      }});
    plate(43,26,14,57,L,3);rect(a,46,32,8,22);
  }else{
    let barrels=({rivet:1,prism:2,rake:5,needle:2,linac:2,breakwater:2})[id]||1;
    for(let i=0;i<barrels;i++){
      let wid=barrels===5?9:barrels===1?17:13,x=50+(i-(barrels-1)/2)*(wid+4)-wid/2;
      plate(x,5,wid,48,M,2);rect(L,x+1,7,wid*.3,39);rect(K,x-1,10,wid+2,7);rect(a,x,11,wid,2.5);
      if(id==='linac')for(let j=0;j<5;j++)rect(B,x,20+j*5,wid,2);
    }
    plate(22,42,56,44,M,8);plate(32,36,36,43,L,6);
    if(id==='prism')poly(T,50,16,57,44,50,62,43,44);
    else if(id==='needle')disk(a,50,56,13);
    else {vent(40,48,20,21);rect(a,40,71,20,4)}
    mirror(()=>{rect(S,25,52,6,22);rect(a,25,48,6,8)});
  }
  save();start(id+'-heat',z);mirror(()=>rect('#ffffff',36,12,7,24));save();
}
function plant(id,a,z){
  deck(a);
  if(['mill','kiln','sinter-kiln','arc-mill'].includes(id)){
    repeat(id==='arc-mill'?6:4,()=>{plate(39,7,22,26,M);rect(a,42,13,16,5)});
    hub(31,a);disk(Y,50,50,10);
    if(id==='sinter-kiln')ring(B,50,50,20,4);
  }else if(['fab','arc-fab','stepper'].includes(id)){
    plate(17,17,66,66,L,8);bevel(K,23,23,54,54,8);let cols=id==='stepper'?4:id==='fab'?2:3;
    for(let x=0;x<cols;x++)for(let y=0;y<cols;y++){
      let f=44/cols;bevel(x===y?a:S,28+x*f,28+y*f,f-2,f-2,2);
    }
    repeat(4,()=>{for(let i=0;i<7;i++)rect(M,25+i*7,10,3,10)});
  }else if(id==='loom'||id==='gantry'){
    repeat(2,()=>{plate(12,17,76,13,M);rect(a,18,19,64,3)});
    for(let i=0;i<4;i++){plate(19+i*16,31,13,38,L);rect(S,21+i*16,38,9,20)}
    if(id==='gantry'){mirror(()=>{plate(13,9,11,82,M);rect(Y,15,23,7,54)});line(a,4,25,35,42,65,58,35,75,65)}
  }else if(id==='still'){
    for(let i=0;i<3;i++){let x=13+i*25;plate(x,15,23,70,L);vent(x+4,40,15,30);hub(10,a,x+11,28)}
  }else{
    repeat(4,()=>{plate(38,11,24,30,M);rect(a,40,18,20,10)});hub(29,a);ring(P,50,50,22,3);
  }
  save();start(id+'-glow',z);glow('#ffffff');save();
}
for(const [id,d] of data('blocks')){
  let z=d.size*32,t=d.type,a=({production:Y,distribution:Y,power:Y,effect:T,defense:L,units:T,liquid:B,crafting:T,turret:Y})[d.category];
  if(t==='OreBlock'||t==='Floor')continue;
  start(id,z);
  if(t==='Conveyor'||t==='Conduit'){belt(id,t==='Conduit');continue}
  if(t.endsWith('Turret')){cannon(id,d,({prism:T,kestrel:B,linac:B,'zenith-array':P,needle:T})[id]||Y,z);continue}
  if(t==='GenericCrafter'){plant(id,({mill:Y,'arc-mill':R,loom:Y,'sinter-kiln':B,winder:P,still:R,gantry:W})[id]||T,z);continue}
  deck(a);
  if(t==='Drill'){
    hub(40,D);save();
    start(id+'-rotator',z);
    repeat(3+d.size,()=>{poly(M,45,49,32,21,48,9,60,15,59,33);poly(L,33,21,48,9,60,15,45,19);rect(Y,42,20,12,5)});
    hub(21,D);save();start(id+'-top',z);
    repeat(4,()=>{plate(5,5,19,15,M,3);rect(Y,8,8,10,4)});hub(16,K);save();
    start(id+'-item',z);disk('#ffffff',50,50,10);save();
    start(id+'-rim',z);ring('#ffffff',50,50,39,2.5);save();continue;
  }
  if(id==='rectenna'){
    repeat(4,()=>{
      plate(8,9,41,39,S);bevel(D,10,11,37,33,4);
      for(let i=0;i<5;i++)for(let j=0;j<5;j++){
        let x=15+i*6.7,y=15+j*6.3;disk(M,x,y,2.5);disk(i===j?T:L,x,y,1.3);
      }
      rect(Y,48,6,4,14);
    });
    ring(K,50,50,27,4);ring(W,50,50,27,1);hub(13,T);
    save();start(id+'-glow',z);ring('#ffffff',50,50,25,1);glow('#ffffff');save();continue;
  }else if(t==='SolarGenerator'){
    let count=id==='pv'?4:8;
    bevel('#233e68',4,4,92,92,4);
    for(let i=0;i<count;i++)for(let j=0;j<count;j++){
      let k=88/count,x=6+k*i,y=6+k*j;
      bevel(['#355887','#3b619b','#477bb3','#416b9c'][Math.floor((i+j)/2)%4],x,y,k-1,k-1,1);
      rect('#73accd',x+1,y,k-3,.9);rect('#5989bc',x+k/2,y+1,.7,k-3);
    }
    repeat(2,()=>{rect(L,46,2,8,96);rect(S,49,2,2,96);rect(Y,47,6,6,7)});
    if(id==='heliostat'){repeat(4,()=>{rect(L,12,47,76,4);plate(41,3,18,9,M,2)});hub(12,Y)}
  }else if(t==='CoreBlock'){
    repeat(4,()=>{plate(12,9,20,32,M);vent(16,14,12,19);plate(34,6,32,19,L);rect(T,39,10,22,4);rect(S,39,17,22,3)});
    turn(45,()=>plate(29,29,42,42,L));hub(21,T);
    if(id==='drydock')ring(W,50,50,34,2.5);
    save();start(id+'-team',z);repeat(4,()=>rect('#ffffff',43,23,14,5));disk('#ffffff',50,50,7);save();continue;
  }else if(t==='UnitFactory'){
    repeat(4,()=>{line(S,2,20,30,74,30);line(K,2,20,39,74,39);rect(Y,44,12,12,5)});
    ring(M,50,50,24,2);
    if(id==='hangar'||id==='slipway'){poly(S,50,25,71,66,50,56,29,66);line(T,2,38,57,50,32,62,57)}
    else {repeat(4,()=>rect(S,32,32,14,14));rect(Y,45,45,10,10)}
    save();start(id+'-out',z);rect(K,80,31,20,38);line(T,4,84,38,94,50,84,62);save();
    start(id+'-top',z);repeat(4,()=>{plate(4,4,24,21,M);vent(7,9,16,12);rect(T,24,8,2,12);line(L,2,25,16,16,16,16,25)});save();continue;
  }else if(t==='ImpactReactor'){
    hub(46,D);save(id+'-bottom');
    for(let j=0;j<4;j++){
      start(id+'-plasma-'+j,z);
      repeat(8,()=>{line('#ffffff',2,43,21+j*3,52,19+j*3,58,21+j*3);disk('#ffffff',58,21+j*3,1.6)});
      save();
    }
    start(id,z);ring(D,50,50,36,8);repeat(16,()=>{plate(44,6,12,17,M,2);rect(B,46,16,8,4);rect(L,47,9,6,3)});
    ring(T,50,50,26,1);ring(M,50,50,14,3);hub(12,T);
  }else if(t==='LaunchPad'||t==='LandingPad'){
    ring(M,50,50,37,4);ring(T,50,50,31,1.7);repeat(4,()=>{plate(38,6,24,13);rect(Y,41,10,18,3);line(L,3,45,26,50,21,55,26)});
    if(id==='catch'){line(B,6,50,30,50,64);line(B,6,36,50,50,65,64,50)}
    save();start(id+'-pod',z);disk(D,50,50,25);hub(24,T);repeat(3,()=>{plate(44,21,12,14,L);rect(Y,46,23,8,4)});save();
    if(id==='sling'){start(id+'-light',z);rect('#ffffff',42,8,16,3);save()}
    continue;
  }else if(t==='Wall'){
    plate(4,4,92,92,id==='parapet'?'#ab7864':M,7);
    repeat(4,()=>{line(S,4,9,9,33,33);rect(D,44,7,12,5)});
    bevel(K,24,24,52,52,12);bevel(id==='parapet'?'#e29b76':id==='ablator'?B:P,30,30,40,40,9);
    if(id==='returner')ring(D,50,50,14,5);
  }else if(t==='Battery'){
    save();start(id+'-power',z);for(let i=0;i<4;i++)rect('#ffffff',22+i*15,25,11,50);save();
    start(id+'-top',z);repeat(2,()=>{plate(15,8,70,15,M);rect(L,42,9,16,8)});save();continue;
  }else if(t.endsWith('Projector')){
    let emblem=id==='patch'?'plus':id==='bubble'?'shield':id==='scheduler'?'arrow':'ring';
    disk(S,50,50,39);disk(K,50,50,33);mark(a,emblem);
    if(id==='aperture'){repeat(12,()=>{plate(43,7,14,18,L,3);rect(T,45,17,10,5)});hub(18,T);ring(W,50,50,24,2)}
    save();start(id+'-top',z);mark('#ffffff',emblem);save();continue;
  }else if(t==='PowerNode'){
    hub(41,Y);repeat(id==='mast'?8:4,()=>rect(L,46,9,8,11));disk(Y,50,50,13);
  }else if(t==='ConsumeGenerator'){
    repeat(2,()=>{plate(14,13,72,17,M,4);rect(Y,20,18,60,4)});
    hub(33,Y);repeat(6,()=>poly(L,47,44,38,32,55,27,54,39));
  }else if(t==='LiquidRouter'){
    save(id+'-bottom');start(id,z);rect(S,0,0,100,100);g.globalCompositeOperation='destination-out';disk(D,50,50,32);g.globalCompositeOperation='source-over';ring(L,50,50,34,6);repeat(4,()=>rect(B,37,3,26,6));
  }else if(t==='LiquidBridge'||t==='BufferedItemBridge'){
    hub(43,a);save();start(id+'-bridge',32);rect(K,0,0,100,100);rect(M,0,4,100,12);rect(M,0,84,100,12);rect(a,0,44,100,10);save();
    start(id+'-end',32);hub(43,a);save();start(id+'-arrow',16);mark('#ffffff','arrow');save();continue;
  }else if(t==='Pump'){repeat(5,()=>poly(B,49,50,24,29,52,13,62,31));hub(24,W)}
  else if(t==='StorageBlock'){repeat(4,()=>{plate(13,13,33,33,L);rect(K,19,22,20,8)});hub(12,Y)}
  else if(t==='Sorter'){g.clearRect(28,28,44,44);repeat(4,()=>rect(M,34,11,32,13))}
  else if(t==='Unloader'){repeat(4,()=>poly(L,50,6,63,23,37,23));disk(K,50,50,24)}
  else if(t==='Junction'||t==='LiquidJunction'){repeat(4,()=>{rect(a,44,0,12,49);rect(S,31,7,8,28)});rect(K,31,28,38,42);rect(a,0,43,100,14)}
  else if(t==='OverflowGate'){line(Y,10,50,4,50,96);line(L,7,13,50,86,50);disk(Y,50,50,14)}
  else {repeat(4,()=>poly(L,50,4,64,24,36,24));disk(a,50,50,17)}
  save();
}
start('icon',256);
rect('#0c1d2a',0,0,100,100);disk('#144350',50,50,40);disk('#347d80',45,44,32);disk('#7bd5bf',41,39,25);
disk('#16394c',51,59,33);disk('#102637',55,65,27);
turn(-34,()=>{g.beginPath();g.ellipse(50,50,56,13,0,0,Math.PI*2);g.strokeStyle=W;g.lineWidth=2;g.stroke()});
poly(W,51,10,68,70,51,57,34,70);poly(L,51,10,51,57,34,70);poly(D,51,32,56,54,51,49,46,54);poly(Y,47,63,51,84,55,63);disk(Y,83,22,5);save();
for(const id of ['verdigris','blue-slate','flight-deck']){
  for(let v=1;v<=5;v++){
    start('blocks/environment/'+id+v,32);
    if(id==='flight-deck'){
      rect('#384a5b',0,0,100,100);bevel('#546776',2,2,96,96,6);rect('#697d8c',8,3,84,3);
      if(v===2)for(let i=0;i<3;i++)rect('#3a4b5b',13,20+i*9,34,5);
      if(v===4)rect('#95bcbc',8,87,21,4);
    }else{
      const base=id==='verdigris'?'405759':'374353';
      rect('#'+base,0,0,100,100);
      turn(90*(v%4),()=>{
        for(let i=0;i<5;i++){
          let x=(v*17+i*57)%88,y=(v*11+i*31)%82,k=i===2?18:8;
          poly(shade(base,1.10),x,y+6,x+k*.38,y,x+k,y,x+k*.6,y+7);
          poly(shade(base,.89),x,y+6,x+k*.6,y+7,x+k,y,x+k,y+7,x+k*.5,y+12);
        }
        if(v===1)line(shade(base,.84),3,5,20,26,28,30,44,55,63);
      });
    }
    save();
  }
}
// Distinct map glyphs for the player's path around the planet.
for(const [i,site] of require('./sites.json').entries()){
  start('sector-apsis-'+site.key,48);
  if(!site.waves){repeat(4,()=>rect(W,46,6,8,25));ring(W,50,50,28,7);disk(Y,50,50,11)}
  else if(i===0){poly(W,50,8,78,82,50,64,22,82);poly(T,50,32,56,58,44,58)}
  else if(i===1){repeat(8,()=>rect(W,47,7,6,16));disk(Y,50,50,20)}
  else {mark(W,'shield');disk(K,50,45,14);disk([B,T,Y,P][i%4],50,45,10)}
  save();
}
