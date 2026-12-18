import arc.*;
import arc.assets.AssetManager;
import arc.util.Time;
import mindustry.game.*;
import mindustry.game.EventType.ServerLoadEvent;
import mindustry.server.ServerLauncher;
import mindustry.type.*;
import mindustry.content.*;
import mindustry.gen.*;
import mindustry.world.*;
import mindustry.world.blocks.campaign.LandingPad.LandingPadBuild;
import mindustry.world.blocks.production.*;
import mindustry.world.blocks.units.UnitFactory;
import mindustry.world.blocks.defense.turrets.ItemTurret;
import mindustry.world.consumers.ConsumeItems;
import java.util.*;
import static mindustry.Vars.*;

/** Loads the actual import ZIP in an isolated v160.8 server working directory. */
public class CampaignCheck {
    static void check(boolean b,String message){if(!b)throw new AssertionError(message);}
    static Block block(String k){return content.block("apsis-"+k);}
    static Item item(String k){return content.item("apsis-"+k);}
    static Building place(Block block,int x,int y){
        world.tile(x,y).setBlock(block,Team.sharded);
        return world.tile(x,y).build;
    }
    static void tick(Building b){
        Time.delta=1;Time.time++;state.updateId++;
        if(b.power!=null)b.power.status=1;
        b.updateConsumption();b.updateTile();
    }
    static void map(Sector s,int n){
        logic.reset();world.loadSector(s);logic.play();
        var r=state.rules;
        var core=r.defaultTeam.core();
        check(core!=null && core.block==block("anchorage"),"Landing core");
        check(core.items.get(item("iron-sand"))>=380 && r.sector==s,"Landing supplies");
        check(s.preset.generator.map.filters().isEmpty(),"Unexpected map filters");
        var root=s.preset.techNode;while(root.parent!=null)root=root.parent;check(root==s.planet.techTree,"Sector research");
        check(!r.waveTeam.rules().infiniteResources,"Enemy ignores supply");
        int expected=switch(n){case 5->1;case 7->2;case 10->3;case 12->4;default->0;};
        check(r.attackMode==(expected>0) && r.waveTeam.cores().size==expected,"Bad attack mode");
        check(spawner.countSpawns()>0 && r.waves && r.spawns.size>=3,"Waves");
        check(r.attackMode || r.spawns.contains(g->g.effect==StatusEffects.boss && g.getSpawned(r.winWave-2)==1 && world.tile(g.spawn).overlay()==Blocks.spawn),"Guardian");
        for(int i=0;i<(r.attackMode?60:r.winWave-1);i++){
            int num=i;check(r.spawns.contains(g->g.getSpawned(num)>0),"Empty wave");
        }
        // Flood the walkable map from the landing apron without crossing cliffs or deep water.
        boolean[] seen=new boolean[world.width()*world.height()];
        ArrayDeque<Tile> q=new ArrayDeque<>();
        q.add(core.tile.nearby(3,0));
        int routes=0,water=0;
        HashMap<Item,Integer> ores=new HashMap<>();
        while(!q.isEmpty()){
            Tile t=q.removeFirst();
            if(seen[t.array()] || t.solid() || t.floor().isDeep())continue;
            seen[t.array()]=true;
            if(t.overlay()==Blocks.spawn)routes++;
            if(t.floor().liquidDrop==Liquids.water)water++;
            if(t.drop()!=null)ores.merge(t.drop(),1,Integer::sum);
            for(int i=0;i<4;i++)if(t.nearby(i)!=null)q.add(t.nearby(i));
        }
        check(routes==spawner.countSpawns() && water>45,"Blocked route or missing water "+s);
        for(Item i:new Item[]{Items.copper,Items.lead,item("iron-sand"),item("hardcoal"),item("rock-crystal")})
            check(ores.getOrDefault(i,0)>35,"Missing "+i);
        if(n>=3)check(ores.containsKey(item("rutile")),"Rutile");
        if(n==6 || n>=8)check(ores.containsKey(item("lithia")),"Lithium");
        if(n>=7)check(ores.containsKey(item("osmir")),"Iridium");
        for(Tile t:world.tiles)check(t.wallDrop()==null,"Wall ore");
        if(n==2)check(Math.abs(r.solarMultiplier-1.8)<.001,"Sunward irradiance");
        if(n==7)check(Math.abs(r.solarMultiplier-.38)<.001,"Far Side irradiance");
        System.out.printf("%s | %dx%d | routes %d | cores %d | ores %d | sun %.0f%%%n",s.preset.name,world.width(),world.height(),routes,expected,ores.size(),100*r.solarMultiplier);
    }
    static void industry(){
        var core=Team.sharded.core();
        int x=core.tileX(),y=core.tileY();
        Building drill=place(block("auger"),x-13,y);
        for(int i=0;i<450;i++)tick(drill);
        check(drill.items.get(item("iron-sand"))>0,"Dry drill failed");
        int recipes=0,units=0;
        for(Block b:content.blocks())if(b.name.startsWith("apsis-")){
            if(b instanceof GenericCrafter f){
                Building plant=place(f,x,y+8);
                ConsumeItems inputs=f.findConsumer(c->c instanceof ConsumeItems);
                check(inputs.items.length<=3,"Too many feeds");
                for(ItemStack stack:inputs.items)plant.items.add(stack.item,stack.amount);
                if(plant.liquids!=null)plant.liquids.add(Liquids.water,80);
                for(int j=0;j<f.craftTime+3;j++)tick(plant);
                check(plant.items.get(f.outputItem.item)==f.outputItem.amount,"No output "+b);
                plant.tile.remove();recipes++;
            }
            if(b instanceof UnitFactory f){
                check(f.plans.size>0,"No plans");
                for(var plan:f.plans){
                    check(plan.requirements.length<=3 && plan.unit.techNode!=null && !plan.unit.isBanned(),"Bad plan");
                    var build=(UnitFactory.UnitFactoryBuild)place(f,x,y+8);
                    build.currentPlan=f.plans.indexOf(plan);
                    for(ItemStack stack:plan.requirements)build.items.add(stack.item,stack.amount);
                    for(int j=0;j<plan.time;j++)tick(build);
                    check(build.payload!=null && build.payload.unit.type==plan.unit,"No unit "+plan.unit);
                    build.tile.remove();units++;
                }
            }
        }
        check(recipes==10 && units==8,"Missing production plans");
        var gun=(ItemTurret)block("rivet");
        check(gun.ammoTypes.containsKey(item("iron-sand")) && gun.ammoTypes.containsKey(item("plate")),"Rivet ammunition");
        Building ring=place(block("pulse-ring"),x,y+9);
        ring.items.add(item("pellet"),15);
        for(int i=0;i<3800;i++){ring.liquids.add(Liquids.water,.5f);tick(ring);}
        check(ring.getPowerProduction()>240 && ring.items.get(item("pellet"))<10,"Fusion failed to reach full power");
        System.out.println("Dry drill, ten manufacturing cycles, eight assembly plans, Rivet ammunition and fusion startup passed.");
    }
    static void freight(Planet p){
        // Run three launches through the real export statistics, using a mock save slot.
        Sector from=state.getSector(),to=p.sectors.get(12);
        if(Core.assets==null)Core.assets=new AssetManager();
        from.save=new Saves().new SaveSlot(Core.files.local("mock-source.msav"));
        from.info.hasCore=true;from.info.destination=to;
        Item cargo=item("wafer");
        var launcher=place(block("sling"),Team.sharded.core().tileX()+10,Team.sharded.core().tileY());
        for(int i=0;i<3730;i++){
            if(i%12==0 && launcher.items.total()<100){
                launcher.items.add(cargo,1);
                from.info.handleProduction(cargo,1);
            }
            launcher.liquids.add(Liquids.water,.1f);
            tick(launcher);
            var pod=Groups.all.find(e->e instanceof LaunchPayload);
            if(pod!=null)pod.update();
            from.info.update();
        }
        System.out.println("Measured exports "+from.info.getExport(cargo)+"/s");
        from.info.prepare(from);
        logic.reset();world.loadSector(to);logic.play();
        to.info.refreshImportRates(p);
        check(Math.abs(to.info.getImportRate(p,cargo)-5)<.01,"No freight link");
        var receiver=place(block("rectenna"),Team.sharded.core().tileX(),Team.sharded.core().tileY()+10);
        tick(receiver);
        check(receiver.getPowerProduction()==0,"Dry rectenna");
        receiver.liquids.add(Liquids.water,54);
        tick(receiver);
        check(receiver.getPowerProduction()==160,"Orbital power");
        var pad=(LandingPadBuild)place(block("catch"),Team.sharded.core().tileX()+10,Team.sharded.core().tileY());
        pad.config=cargo;
        for(int i=0;i<1250;i++)tick(pad);
        check(pad.items.total()==0 && pad.arriving==null,"Landed dry");
        pad.liquids.add(Liquids.water,120);
        for(int i=0;i<160;i++)tick(pad);
        check(pad.items.get(cargo)==100 && pad.liquids.get(Liquids.water)<.01f,"Landing failed");
        System.out.println("Freight receiver took one 100-wafer shipment using 120 water.");
    }
    // A fixed-point pass over actual parsed objectives. Only mine accessible grades,
    // then craft and research using materials available up to that point.
    static void progression(Planet planet,int[] ids){
        var known=new HashSet<mindustry.ctype.UnlockableContent>();
        var captured=new HashSet<SectorPreset>();
        var raw=new HashSet<Item>();
        planet.techTree.each(node->{if(node.content.alwaysUnlocked)known.add(node.content);});
        for(int id:ids){
            var s=planet.sectors.get(id);
            check(known.contains(s.preset),"Unreachable sector "+s.preset);
            for(ItemStack cost:s.preset.generator.map.rules().loadout){
                if(id!=0)check(known.contains(cost.item),"Unavailable launch item "+cost.item);
            }
            for(var resource:s.info.resources)if(resource instanceof Item i)raw.add(i);
            captured.add(s.preset);
            int old;
            do{
                old=known.size();
                for(Block b:content.blocks())if(known.contains(b)){
                    if(b instanceof Drill d)for(Item i:raw)if(d.tier>=i.hardness)known.add(i);
                    if(b instanceof GenericCrafter f){
                        ConsumeItems inputs=f.findConsumer(c->c instanceof ConsumeItems);
                        if(Arrays.stream(inputs.items).allMatch(x->known.contains(x.item)))known.add(f.outputItem.item);
                    }
                }
                planet.techTree.each(node->{
                    if(node.parent!=null && !known.contains(node.parent.content))return;
                    for(var objective:node.objectives){
                        if(objective instanceof Objectives.SectorComplete sc && !captured.contains(sc.preset))return;
                        if(objective instanceof Objectives.Research dep && !known.contains(dep.content))return;
                    }
                    for(var cost:node.requirements)if(!known.contains(cost.item))return;
                    known.add(node.content);
                });
            }while(known.size()!=old);
        }
        planet.techTree.each(node->check(known.contains(node.content),"Unreachable research "+node.content+" "+node.objectives));
        System.out.println("Verified research and loadout material reachability through Apogee.");
    }
    public static void main(String[] args){
        Events.on(ServerLoadEvent.class,e->Core.app.post(()->{
            try{
                Planet p=content.planet("apsis-meridian");
                check(p!=null && p.hasGrid() && p.alwaysUnlocked && p.techTree!=null,"No campaign");
                HashSet<String> nodes=new HashSet<>();
                p.techTree.each(node->{
                    check(node.content.name.startsWith("apsis-"),"Vanilla research changed "+node.content);
                    check(nodes.add(node.content.name),"Duplicate research");
                });
                System.out.println("Research nodes "+nodes.size());
                check(nodes.size()==79,"Missing research");
                int[] ids={0,12,1,13,2,14,3,15,4,16,5,17};
                for(int i=0;i<ids.length;i++)map(p.sectors.get(ids[i]),i+1);
                progression(p,ids);
                logic.reset();world.loadSector(p.getStartSector());logic.play();
                industry();freight(p);
                System.out.println("PASS");System.exit(0);
            }catch(Throwable err){err.printStackTrace();System.exit(1);}
        }));
        ServerLauncher.main(new String[0]);
    }
}
