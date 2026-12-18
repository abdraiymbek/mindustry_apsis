import arc.*;
import arc.files.Fi;
import arc.struct.*;
import arc.util.serialization.*;
import arc.util.noise.Simplex;
import mindustry.content.*;
import mindustry.game.*;
import mindustry.game.EventType.ServerLoadEvent;
import mindustry.io.MapIO;
import mindustry.maps.Map;
import mindustry.server.ServerLauncher;
import mindustry.type.*;
import mindustry.world.*;
import static mindustry.Vars.*;
import static mindustry.content.Blocks.*;
import static mindustry.content.UnitTypes.*;
import static java.lang.Math.*;

/** Offline MSAV authoring. Coordinates are hundredths of the local map.
 * Each ridge/water body is an ellipse, each approach a polyline through the passes.
 * Ground ore is stamped last. Each new landing has a small, dry, guaranteed drill field.
 */
public class Terrain {
    record Site(int w,int h,int cx,int cy, int[][] roads,int[][] cliffs,int[][] lakes,int[][] forts) {}
    static int[][] pts(int... a){return shape(2,a);}
    static int[][] forms(int... a){return shape(4,a);}
    static int[][] shape(int d,int[] a){
        if(a.length%d!=0) throw new IllegalArgumentException();
        int[][] out=new int[a.length/d][d];
        for(int i=0;i<a.length;i++) out[i/d][i%d]=a[i];
        return out;
    }
    static Site[] designs={
        new Site(184,196,50,21,pts(50,90),forms(14,62,27,10, 84,62,26,11, 8,22,7,24, 91,30,10,12),forms(76,40,10,5,22,79,11,6),pts()),
        new Site(252,196,63,22,pts(80,91),forms(76,52,7,12, 38,73,22,8, 100,62,10,16,7,83,7,22),forms(16,55,12,4,52,77,5,10,89,32,6,9),pts()),
        new Site(222,232,38,19,pts(28,90,81,84),forms(52,68,10,13,8,41,13,9,88,23,9,12),forms(15,53,21,5, 54,48,27,5,89,52,17,5,72,79,4,15),pts()),
        new Site(262,222,49,25,pts(9,65,91,78),forms(51,65,18,9, 15,37,9,10,86,37,10,10, 47,94,9,10),forms(26,77,9,10,70,9,6,8,56,57,11,4),pts()),
        new Site(256,248,30,19,pts(50,90),forms(47,49,23,7, 9,73,7,23, 86,58,6,14),forms(76,30,6,13,22,61,10,5),pts(50,81)),
        new Site(288,242,50,19,pts(18,88,83,91),forms(7,47,7,15, 51,78,12,10, 92,31,7,13),forms(49,54,21,12, 12,27,7,16,89,64,12,6),pts()),
        new Site(282,262,18,46,pts(91,51),forms(47,53,8,22, 70,13,11,9, 71,88,11,10, 16,88,11,7),forms(63,47,5,11,34,14,15,5),pts(76,27,79,72)),
        new Site(288,284,49,48,pts(10,76,91,68,51,9),forms(48,76,21,7, 74,35,9,14, 24,35,10,14),forms(47,89,9,7,13,53,6,12,85,13,12,6),pts()),
        new Site(306,250,55,19,pts(11,85,82,91),forms(57,68,11,12, 9,16,7,24,90,45,11,10),forms(25,37,5,39,38,71,7,31,78,46,5,35,16,61,15,7),pts()),
        new Site(312,282,46,16,pts(51,92),forms(25,56,18,6, 70,46,15,6, 42,76,6,11,61,80,5,13),forms(13,29,10,7,87,65,8,4),pts(21,74,78,76,50,85)),
        new Site(296,310,51,22,pts(10,58,50,91,90,57),forms(32,68,9,18, 69,68,8,17, 3,29,14,10,97,27,13,8),forms(25,33,5,12,78,33,5,12,58,75,4,12),pts()),
        new Site(342,322,50,14,pts(50,93),forms(50,54,12,9, 10,62,10,11,91,62,11,11,31,31,10,5,70,31,11,5),forms(51,74,6,9,19,25,5,15,84,25,6,13),pts(26,49,74,49,32,81,68,81))
    };
    int n,w,h,cx,cy;
    Site site;
    Block base,wall,accent;
    Block mod(String k){return content.block("apsis-"+k);}
    Item item(String k){return content.item("apsis-"+k);}
    int X(int x){return x*w/100;}
    int Y(int y){return y*h/100;}
    double noise(int x,int y,double scale,int seed){
        return Simplex.noise2d(seed+n*277,3,.55,1/scale,x+335,y+199)-.5;
    }
    double edge(double x,double y,int[] b){
        return hypot((x-b[0])/b[2],(y-b[1])/b[3]);
    }
    void floor(int x,int y,Block f){
        Tile t=world.tile(x,y);
        if(t==null)return;
        t.setBlock(air); t.setFloor(f.asFloor());
    }
    void clear(int x,int y,int r,Block f){
        for(int i=-r;i<=r;i++)for(int j=-r;j<=r;j++)if(i*i+j*j<=r*r)floor(x+i,y+j,f);
    }
    void approach(int x,int y,int a,int b,int radius){
        int steps=max(abs(x-a),abs(y-b));
        for(int j=0;j<=steps;j++){
            int tx=x+(a-x)*j/steps,ty=y+(b-y)*j/steps;
            for(int i=-radius;i<=radius;i++)for(int k=-radius;k<=radius;k++){
                Tile t=world.tile(tx+i,ty+k);
                if(t!=null && (t.solid()||t.floor().isLiquid))floor(t.x,t.y,base);
            }
        }
    }
    void seam(int x,int y,int rx,int ry,String name){
        Block ore=name.equals("cu")?oreCopper:name.equals("pb")?oreLead:mod("seam-"+name);
        for(int i=-rx-3;i<=rx+3;i++)for(int j=-ry-3;j<=ry+3;j++){
            if(hypot(i/(double)rx,j/(double)ry)>1+.52*noise(x+i,y+j,5,87))continue;
            Tile t=world.tile(x+i,y+j);
            if(t==null || t.x<5 || t.y<5 || t.x>w-6 || t.y>h-6)continue;
            if(t.solid() || t.floor().isLiquid)floor(t.x,t.y,base);
            t.setOverlay(ore);
        }
    }
    void terrain(){
        base=switch(n){case 2,5,10->rhyolite;case 3,6,9->dacite;case 7,11->snow;case 8,12->mod("blue-slate");default->mod("verdigris");};
        accent=base==snow?iceSnow:base==rhyolite?roughRhyolite:base==mod("verdigris")?mod("blue-slate"):shale;
        wall=base==snow?snowWall:base==rhyolite?rhyoliteWall:base==dacite?daciteWall:shaleWall;
        for(int x=0;x<w;x++)for(int y=0;y<h;y++){
            double a=x*100.0/w,b=y*100.0/h;
            double wide=noise(x,y,38,17), fine=noise(x,y,10,15);
            Block f=wide+fine*.4>.13?accent:wide+fine*.28<-.22?stone:base,rock=air;
            double trim=min(min(x,w-1-x),min(y,h-1-y));
            if(trim<5+wide*14+fine*6)rock=wall;
            for(int[] body:site.cliffs)if(edge(a,b,body)<1+fine*.27+wide*.38)rock=wall;
            for(int[] body:site.lakes){
                double d=edge(a,b,body)-fine*.22-wide*.24;
                if(d<1){rock=air;f=d<.58?deepwater:water;}
            }
            world.tiles.set(x,y,new Tile(x,y,f,air,rock));
        }
        for(int[] dest:site.roads){
            int tx=X(dest[0]),ty=Y(dest[1]),mx=(tx+cx)/2,my=(ty+cy)/2;
            if(n==5)mx=X(74);
            if(n==7)my=Y(23);
            if(n==6)mx=tx;
            if(n==12)mx=X(33);
            approach(cx,cy,mx,my,n==1?7:6);
            approach(mx,my,tx,ty,6);
            clear(tx,ty,12,base);
            world.tile(tx,ty).setOverlay(spawn);
        }
        clear(cx,cy,24,base);
        // Landing crescent: a pumpable pond, clear exits on all four core faces, two independent coal feeds.
        for(int i=-8;i<=8;i++)for(int j=-6;j<=6;j++)
            if(hypot(i/7.,j/5.)<1+noise(i,j,6,31)*.35)floor(cx+i+20,cy+j-9,water);
        seam(cx-13,cy,6,5,"iron-sand");seam(cx+12,cy+5,5,5,"hardcoal");
        seam(cx-3,cy+15,6,4,"rock-crystal");seam(cx-11,cy-14,6,4,"cu");seam(cx+4,cy-13,6,4,"pb");
        seam(X(n==7?44:73),Y(32),9,6,"iron-sand");
        seam(X(n==7?32:27),Y(n==7?71:39),7,6,"hardcoal");
        seam(X(n==2?26:66),Y(n==2?24:61),n==2?12:6,6,"rock-crystal");
        seam(X(19),Y(60),6,5,"cu");seam(X(84),Y(55),7,5,"pb");
        if(n>=3){
            seam(X(n==3?39:32),Y(n==3?64:51),8,6,"rutile");
            seam(X(65),Y(37),6,5,"rutile");
        }
        if(n==6||n>=8){
            seam(X(77),Y(55),n==6?12:7,6,"lithia");
            if(n==6)seam(X(23),Y(51),11,6,"lithia");
        }
        if(n>=7){
            seam(X(n==7?36:n==9?68:58),Y(n==7?24:70),n==9?5:8,n==9?5:6,"osmir");
            if(n==7)seam(X(35),Y(75),11,7,"osmir");
        }
        if(n==11||n==12)seam(X(35),Y(38),7,6,"osmir");
        for(int i=-5;i<=5;i++)for(int j=-5;j<=5;j++)
            if(abs(i)+abs(j)<9)floor(cx+i,cy+j,abs(i)==5||abs(j)==5?darkPanel4:mod("flight-deck"));
        world.tile(cx,cy).setBlock(mod("anchorage"),Team.sharded);
        for(int[] p:site.forts)fort(X(p[0]),Y(p[1]));
        // Detached defenses guard the approaches. Their arrays are exposed on the back.
        int[][] pickets=switch(n){
            case 5 -> pts(34,64);
            case 7 -> pts(56,21,57,77);
            case 10 -> pts(20,56,50,62,75,54,61,88);
            case 12 -> pts(27,35,73,35,49,61,19,73,80,73);
            default -> pts();
        };
        for(int[] p:pickets){
            int x=X(p[0]),y=Y(p[1]);
            clear(x,y,8,darkPanel3);
            enemy(x,y,mod("heliostat"));
            enemy(x-3,y,mod("kestrel"));
            enemy(x+3,y,mod("prism"));
            if(n==7)enemy(x,y+4,mod("heliostat"));
            if(n>=10)enemy(x,y+4,mod(n==12?"bubble":"patch"));
            for(int i=-4;i<=4;i++)enemy(x+i,y-3,n<10?copperWall:titaniumWall);
        }
    }
    void enemy(int x,int y,Block b){world.tile(x,y).setBlock(b,Team.crux);}
    void fort(int x,int y){
        // Dual power trunks. A Kestrel or Prism runs off an adjacent dedicated array.
        int r=n==5?14:17;
        for(int i=-r;i<=r;i++)for(int j=-r;j<=r;j++){
            if(abs(i)+abs(j)>r*2-5)continue;
            floor(x+i,y+j,abs(i)<2 || abs(j)<2?metalFloor:(i+j)%9==0?darkPanel4:darkPanel3);
        }
        enemy(x,y,n==5?coreShard:n==7?coreFoundation:coreNucleus);
        for(int d:new int[]{-1,1}){
            for(int i=-r+5;i<=r-5;i++){
                if(abs(i)>2)enemy(x+i,y+r*d,n<10?copperWall:titaniumWall);
                if(abs(i)>2 && !(d==1 && n==5))enemy(x+r*d,y+i,n<10?copperWall:titaniumWall);
            }
            enemy(x-2,y+d*7,mod("heliostat"));
            enemy(x+1,y+d*7,mod("prism"));
            enemy(x-5,y+d*7,mod("kestrel"));
            if(n>5){
                enemy(x+8*d,y-1,mod("heliostat"));
                enemy(x+8*d,y+2,mod("kestrel"));
                enemy(x+8*d,y-4,mod("prism"));
                enemy(x+8*d,y+4,mod("needle"));
                if(n==7){
                    enemy(x-2,y+d*7+4*d,mod("heliostat"));
                    enemy(x+8*d+4*d,y-1,mod("heliostat"));
                }
                if(n>=10){
                    enemy(x+7*d,y+d*10,mod("heliostat"));
                    enemy(x+7*d-3,y+d*10,mod("prism"));
                    enemy(x+7*d+3,y+d*10,mod(n==12?"bubble":"patch"));
                }
            }
        }
    }
    Rules rules;
    void group(UnitType u,int start,int end,int step,int size,float scale,int cap,int shield){
        SpawnGroup g=new SpawnGroup(u);
        g.begin=start-1;g.end=end-1;g.spacing=step;g.unitAmount=size;g.unitScaling=scale;g.max=cap;
        g.shields=shield;
        rules.spawns.add(g);
    }
    void waves(int count){
        boolean attack=count==0; int last=attack?100000:count;
        group(n<6?dagger:mace,1,last,1,2+n/3,3,12,n*5);
        group(n<4?crawler:n<9?mace:fortress,4,last,2,2,3,8,n*7);
        group(n<3?flare:n<7?horizon:zenith,6,last,3,n<4?2:3,3,7,n*3);
        if(n>=3)group(n<7?fortress:spiroct,9,last,3,1,4,4,65);
        if(n>=5)group(n<8?quasar:scepter,12,last,5,1,5,3,120);
        if(n>=8)group(n==9?antumbra:vela,17,last,7,1,8,2,150);
        if(n>=10)group(antumbra,19,last,6,1,8,2,300);
        if(!attack){
            UnitType boss=switch(n){case 1->mace;case 2->spiroct;case 3->quasar;case 4->scepter;case 6->arkyid;case 8->reign;case 9->eclipse;default->toxopid;};
            group(boss,last,last,1,1,1,1,n*65);
            SpawnGroup leader=rules.spawns.peek();
            leader.effect=StatusEffects.boss;
            leader.spawn=world.tile(X(site.roads[0][0]),Y(site.roads[0][1])).pos();
        }else{
            group(n<8?fortress:arkyid,11,last,8,1,10,2,n*20);
            if(n==12)group(reign,22,last,9,1,10,2,650);
        }
    }
    void build(JsonValue spec,int num,Fi dst)throws Exception{
        n=num;site=designs[n-1];w=site.w;h=site.h;cx=X(site.cx);cy=Y(site.cy);
        logic.reset();rules=state.rules;
        int count=spec.getInt("waves");
        rules.planet=content.planet("apsis-meridian");
        rules.waves=true;rules.waveTimer=true;rules.attackMode=count==0;rules.winWave=count==0?0:count+1;
        rules.wavesSpawnAtCores=false;rules.waveSpacing=spec.getInt("seconds")*60;
        rules.initialWaveSpacing=rules.waveSpacing*(n<6?2.7f:2.4f);
        rules.solarMultiplier=spec.getFloat("sun");rules.enemyCoreBuildRadius=300;rules.unitCap=4;
        rules.spawns=new Seq<>();rules.loadout=ItemStack.list(item("iron-sand"),n==1?380:650);
        if(n>=2)rules.loadout.add(new ItemStack(item("plate"),80));
        if(n>=3)rules.loadout.add(new ItemStack(item("wafer"),70));
        if(n>=5)rules.loadout.add(new ItemStack(item("cermet"),100));
        world.loadGenerator(w,h,tiles->terrain());
        waves(count);
        StringMap tags=StringMap.of("genfilters","[]","name","Apsis / "+spec.getString("title"),"author","abdraiymbek","description","Apsis campaign sector "+n);
        Fi file=dst.child("apsis-"+spec.getString("key")+".msav");
        state.map=new Map(file,w,h,tags,true);
        fogControl.resetFog();
        MapIO.writeMap(file,state.map,false);
        System.out.println(file+" "+file.length());
    }
    public static void main(String[] args){
        Events.on(ServerLoadEvent.class,e->Core.app.post(()->{
            try{
                Terrain t=new Terrain();
                Fi root=new Fi(args[0]);
                int i=0;
                for(JsonValue spec:new JsonReader().parse(root.child("dev/sites.json")))
                    t.build(spec,++i,root.child("maps"));
                System.exit(0);
            }catch(Throwable err){err.printStackTrace();System.exit(1);}
        }));
        ServerLauncher.main(new String[0]);
    }
}
