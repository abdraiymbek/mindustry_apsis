import arc.*;
import arc.backend.sdl.*;
import arc.graphics.*;
import arc.util.*;
import mindustry.*;
import mindustry.type.*;
import mindustry.world.*;
import mindustry.content.*;
import mindustry.game.*;
import mindustry.game.EventType.*;
import static mindustry.Vars.*;
public class ClientCheck extends ClientLauncher {
    static int tick=-1;
    @Override public void update(){
        super.update();
        if(tick<0)return;
        tick++;
        if(tick==40){
            ScreenUtils.saveScreenshot(Core.files.local("start.png"));
            ui.research.show();
        }
        if(tick==90){
            ScreenUtils.saveScreenshot(Core.files.local("tree.png"));
            ui.research.hide();
            Core.settings.put("campaignselect",true);ui.planet.show();ui.planet.viewPlanet(content.planet("apsis-meridian"),true);
        }
        if(tick==140)ui.planet.selectSector(content.planet("apsis-meridian").getStartSector());
        if(tick==180){
            ScreenUtils.saveScreenshot(Core.files.local("globe.png"));
            finishLaunch();System.out.println("CLIENT PASS");System.exit(0);
        }
    }
    public static void main(String[] args) {
        SdlConfig cfg = new SdlConfig();
        cfg.initialVisible=false; cfg.disableAudio=true;cfg.width=1100;cfg.height=740;cfg.title="Apsis graphics test";
        Events.on(ClientLoadEvent.class,e->Core.app.post(()->{
            try{
                Planet p=content.planet("apsis-meridian");
                System.out.println("CLIENT loaded "+p+" "+p.mesh+" "+p.techTree.localizedName());
                if(mods.hasContentErrors())throw new IllegalStateException("Content errors");
                for(Block b:content.blocks())if(b.name.startsWith("apsis-")){
                    if(!b.uiIcon.found())throw new AssertionError("MISSING UI "+b);
                    for(var r:b.getGeneratedIcons())if(!r.found())throw new AssertionError("MISSING region "+b);
                    b.checkStats();
                }
                for(UnitType u:content.units())if(u.name.startsWith("apsis-")){
                    if(!u.uiIcon.found())throw new AssertionError("MISSING "+u);
                    u.checkStats();
                }
                System.out.println("LOADOUT "+schematics.getDefaultLoadout((mindustry.world.blocks.storage.CoreBlock)p.defaultCore).requirements());
                logic.reset();world.loadSector(p.getStartSector());logic.play();
                control.saves.saveSector(p.getStartSector());
                if(!p.getStartSector().hasBase())throw new AssertionError("No campaign save");
                if(!content.item("apsis-wafer").isOnPlanet(p))throw new AssertionError("Wafer missing");
                System.out.println("CORE "+state.rules.defaultTeam.core()+" "+state.rules.defaultTeam.core().items);
                Core.camera.position.set(state.rules.defaultTeam.core());
                System.out.println("AVAILABLE "+content.blocks().select(b->b.isPlaceable() && b.isOnPlanet(p) && b.unlockedNow()));
                System.out.println("core load "+p.getStartSector().preset.generator.map.rules().loadout);
                tick=0;
            }catch(Throwable ex){ex.printStackTrace();System.exit(1);}
        }));
        new SdlApplication(new ClientCheck(),cfg);
    }
}
