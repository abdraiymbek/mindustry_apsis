"""Authoring tables for Apsis. Run from the repo root. The game only reads generated data."""
import json
from pathlib import Path

def write(path, value):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

def put(folder, key, **data):
    write(f'content/{folder}/{key}.json', data)

write('mod.json', dict(name='apsis', displayName='Apsis', version='1.0.0', author='abdraiymbek',
    minGameVersion='160.8', iosCompatible=True,
    description='Build a launch economy on a tidally locked world. Twelve sectors, surface mining, orbital freight and autonomous strike wings. Start at First Light.'))
put('planets','meridian',name='Apsis',parent='sun',radius=1.04,sectorSize=1,orbitRadius=31.8,
    alwaysUnlocked=True,accessible=True,tidalLock=True,updateLighting=False,allowLaunchToNumbered=False,
    allowLaunchSchematics=False,allowLaunchLoadout=False,allowSectorInvasion=False,clearSectorOnLose=True,
    prebuildBase=False,enemyInfiniteItems=False,defaultCore='core-shard',startSector=0,generator={},allowCampaignRules=True,
    atmosphereColor='62bdbd',iconColor='87e2d4',landCloudColor='9ce0d9',atmosphereRadIn=.035,atmosphereRadOut=.23,
    mesh=dict(type='NoiseMesh',radius=1.04,seed=137,divisions=5,octaves=5,persistence=.57,scale=2.8,mag=.045,
        color1='1a3c51',color2='87cabc',colorOct=5,colorPersistence=.55,colorScale=2.35,colorThreshold=.5),
    cloudMesh=dict(type='HexSkyMesh',seed=47,speed=.38,radius=.15,divisions=4,color='fff1cc66',
        octaves=5,persistence=.52,scale=1.85,thresh=.48),
    rules=dict(hideBannedBlocks=True,coreIncinerates=True,unitCapVariable=True))
# Keys double as map names. All costs and factory rates are expressed in real resources and game ticks.
sites = [
('first-light','First Light',0,16,75,1.0,'','',
 'The old launch range is still transmitting. Hold the northern pass. Feed iron sand to Rivets and send a second line to the core. Stock 1,000 copper and 800 lead here for each future launch.'),
('sunward','Sunward Shelf',12,21,81,1.8,'1','plate/110',
 'A clear western terrace gets 180% sunlight. Put the grid there or burn anthracite to save space. Keep this sector making wafers after capture. It can power a whole fleet of cargo pads.'),
('blue-cut','Blue Cut',1,25,85,.85,'2','wafer/140',
 'Rutile lies across the river. Protect the crossings and leave room for pumped water. Ship the first cermet back to the Shelf to fit its flight hardware.'),
('crosswind','Crosswind',13,29,90,1.1,'3','cermet/160 wafer/220',
 'Two approaches. Bombers cross the saddle while armor follows the roads. Commission the walker works here and train a screening force. Build a freight route before the first offensive.'),
('dead-reckoning','Dead Reckoning',2,0,130,.8,'4','cermet/220 plate/350',
 'First offensive. A single command core controls the airstrip. Its perimeter guns leave a gap on the east flank. Lead with walkers or use a wing of interceptors to cut the power.'),
('salt-mirror','Salt Mirror',14,32,94,1.45,'5','laminate/160',
 'Brine left lithium seams on both shores. Pumps and isotope separation compete with the guns for grid capacity. Save a dry site for fusion and reserve the brightest bank for restart power.'),
('far-side','Far Side',3,0,120,.38,'5','laminate/160',
 'Two relay forts sit in permanent shadow. Start with turbines or import fuel. Cut an outer battery and walk siege guns up behind the ridge. The iridium beds will supply your coil winders.'),
('ignition','Ignition Basin',15,35,90,.6,'6 7','coilpack/200 pellet/140',
 'The two freight branches meet here. Start a pulse ring before the armored column arrives. Keep isotope production on an independent grid so a single brownout cannot stall the whole basin.'),
('high-water','High Water',4,34,94,1.25,'8','optic/150 coilpack/180',
 'The landing delta has room for an aerospace yard but little iridium. Bring coils from Far Side or secure the exposed northern seam. Watch the water for low flying raiders.'),
('long-baseline','Long Baseline',16,0,115,.95,'9','optic/260 laminate/400',
 'Three tracking stations guard the backbone. Stage the attack from the middle shelf. Send a strike wing over the ridges and keep your bombardment walkers behind cover.'),
('mass-driver','Mass Driver',5,38,91,.7,'10','truss/120',
 'Hold the launch bed against converging assault groups. Assemble orbital trusses here or feed the project from old industrial districts. Set aside room for the final array.'),
('apogee','Apogee',17,0,105,1.05,'11','truss/360 optic/360 coilpack/450',
 'Four cores control the far end of the launch corridor. Break the nearer pair to open a staging ground. Watch for the counterattack. After victory, reopen the launch corridor and research orbital power for your oldest factories.')]
def stacks(s): return s.split()
def capture(s): return dict(type='SectorComplete',preset=sites[int(s)-1][0])
def tech(parent,price='',gate=0):
    r=dict(parent='apsis-'+parent,planet='meridian',requirements=stacks(price))
    if gate: r['objectives']=[capture(gate)]
    return r
for n,(key,title,index,waves,seconds,sun,prev,cost,desc) in enumerate(sites,1):
    req=tech(sites[int(prev.split()[0])-1][0] if prev else 'anchorage',cost)
    req['objectives']=[capture(s) for s in prev.split()]
    put('sectors',key,name=f'{n:02}  {title}',planet='meridian',sector=index,alwaysUnlocked=n==1,
        showHidden=n==1,description=desc,research=req,difficulty=min(10,n),captureWave=waves+1 if waves else 0,
        noLighting=True,addStartingItems=True,isLastSector=n==12,startWaveTimeMultiplier=2.7 if n<6 else 2.4)
write('dev/sites.json',[dict(key=s[0],title=s[1],waves=s[3],seconds=s[4],sun=s[5]) for s in sites])

# Raw deposits use a separate ore overlay. No wall resource, cliff drill or resource-bearing floor is needed.
materials=[
 ('iron-sand','Iron sand','ed856b',1,'Fine magnetite grains. Feed them directly into a Rivet or reduce them to steel.'),
 ('hardcoal','Anthracite','878496',1,'Dense carbon for turbine fuel, steel and wafer furnaces.'),
 ('rock-crystal','Quartz','d8eeff',1,'High purity silica for electronics and solar cells.'),
 ('rutile','Rutile','6eaffe',3,'Titanium feedstock. The rotary drill can cut it.'),
 ('lithia','Lithium salts','efa1c4',4,'Source of lithium for the tritium breeding blankets in fusion capsules.'),
 ('osmir','Iridium','afa1ff',4,'Corrosion-resistant metal for high-current contacts and precision optics.'),
 ('plate','Rolled steel','b3c4cd',0,'Structural stock and kinetic penetrators.'),
 ('wafer','Logic wafer','6fe2c6',0,'Silicon circuits for control surfaces and guidance.'),
 ('cermet','Titanium cermet','669be1',0,'Hard ceramic particles in a metal matrix. Used in armor and hot sections.'),
 ('laminate','Carbon laminate','c6ae7d',0,'High stiffness airframe skin with a cermet heat shield.'),
 ('coilpack','Field coil','dc92ff',0,'Cooled windings with iridium contacts. Used for magnetic confinement and launch rails.'),
 ('pellet','Fusion capsule','ffb180',0,'A deuterium charge with a lithium breeding jacket. Keep the pulse ring supplied.'),
 ('optic','Photonic processor','72f5fc',0,'Optical guidance and real-time industrial scheduling.'),
 ('truss','Orbital truss','fff2c4',0,'Prefabricated beam with attitude control and magnetic latches for orbital assembly.')]
for key,title,color,h,desc in materials:
    put('items',key,name=title,description=desc,color=color,hardness=h,cost=1 if h else 1.4,shownPlanets=['meridian'],
        **({'flammability':.82} if key=='hardcoal' else {}))
    if h: put('blocks','seam-'+key,type='OreBlock',itemDrop=key,variants=3,wallOre=False,shownPlanets=['meridian'])

def block(key,title,kind,cat,sz,cost,desc,parent='anchorage',gate=0,price=None,**more):
    initial=price==''
    if price is None:
        price=' '.join(f'{itm}/{int(num)*3}' for itm,num in (x.split('/') for x in cost.split()))
    research=tech(parent,price,gate) if parent else dict(root=True,name='Apsis',planet='meridian',requirements=[])
    put('blocks',key,name=title,type=kind,category=cat,size=sz,requirements=stacks(cost),description=desc,
        alwaysUnlocked=initial,shownPlanets=['meridian'],research=research,**more)
def draw(*layers): return dict(type='DrawMulti',drawers=[dict(type=x) if isinstance(x,str) else x for x in layers])
def power(p): return dict(consumes=dict(power=p),hasPower=True)
def wet(p,d): return dict(consumes=dict(power=p,liquid=dict(liquid='water',amount=d)),hasPower=True,hasLiquids=True,liquidCapacity=80)
block('anchorage','Anchorage','CoreBlock','effect',4,'iron-sand/800 plate/480','Landing core. Keep a reserve of copper and lead for the next launch. Adjacent holds extend storage.',None,price='',health=5400,itemCapacity=6500,unitCapModifier=16,unitType='pilot',isFirstTier=True,buildVisibility='coreZoneOnly')
block('drydock','Drydock','CoreBlock','effect',5,'plate/1700 cermet/900 wafer/1100','Upgrade the landing core to support larger squadrons and store freight.',gate=4,health=9800,itemCapacity=13000,unitCapModifier=30,unitType='pilot')
block('hold','Freight hold','StorageBlock','effect',2,'plate/48 iron-sand/90','Connect to the core or use as a buffer for cargo launches.',parent='dry-sort',itemCapacity=1200)
block('offload','Extractor','Unloader','distribution',1,'plate/8 wafer/6','Tap to select one item. Pulls it from a core, hold or machine. Leave room for an output belt.',parent='hold',speed=5)
for key,title,sz,tier,speed,cost,parent,gate,drawpower in [
 ('auger','Auger',2,2,145,'iron-sand/10','anchorage',0,0),
 ('rotary','Rotary drill',3,3,125,'plate/45 wafer/32','auger',2,1.6),
 ('caisson','Caisson drill',4,5,94,'cermet/65 laminate/30 wafer/40','rotary',4,4.5)]:
    uses=dict(liquid=dict(liquid='water',amount=.04*sz,optional=True,booster=True))
    if drawpower: uses['power']=drawpower
    block(key,title,'Drill','production',sz,cost,'Mines exposed ground deposits. Connect water for a speed boost.',parent,gate,'' if sz==2 else None,
        tier=tier,drillTime=speed,hardnessDrillMultiplier=24,itemCapacity=sz*8,liquidBoostIntensity=1.55,
        consumes=uses,hasPower=bool(drawpower),drawRim=True)
for key,title,speed,cost,parent,gate in [('line','Belt',.052,'iron-sand/1','auger',0),('express','Express belt',.13,'plate/1 wafer/1','line',2)]:
    block(key,title,'Conveyor','distribution',1,cost,'Moves solids. Drag across another belt for a crossing or over a gap for a bridge.',parent,gate,'' if not gate else 'plate/95 wafer/85',
        speed=speed,displayedSpeed=round(speed*140,1),junctionReplacement='crossing',bridgeReplacement='span')
block('crossing','Crossing','Junction','distribution',1,'iron-sand/3','Cross two independent belts.','line',price='',speed=12,capacity=12)
block('fork','Divider','Router','distribution',1,'iron-sand/3','Splits a belt between open neighbors.','line',price='')
block('span','Belt bridge','BufferedItemBridge','distribution',1,'iron-sand/6','Carries goods over six tiles of other lines or terrain.','crossing',price='',range=6,speed=18,bufferCapacity=30)
block('dry-sort','Filter','Sorter','distribution',1,'iron-sand/4','The selected item passes straight through. All others turn sideways.','fork',price='')
block('spill','Spillway','OverflowGate','distribution',1,'plate/3','Feeds the main line first. Place one before a cargo pad to export surplus.','dry-sort',price='plate/28')
block('siphon','Shore pump','Pump','liquid',2,'iron-sand/18','Place on open water. Supplies cooling without grid power.','auger',price='',pumpAmount=.17,liquidCapacity=65,drawer=dict(type='DrawDefault'))
block('main','Water main','Conduit','liquid',1,'iron-sand/1','Delivers water to machinery.','siphon',price='',liquidCapacity=24,liquidPressure=1.2,junctionReplacement='pipe-cross',bridgeReplacement='aqueduct')
block('pipe-cross','Pipe crossing','LiquidJunction','liquid',1,'iron-sand/4','Carries independent flows across each other.','main',price='')
block('aqueduct','Aqueduct','LiquidBridge','liquid',1,'iron-sand/7','Crosses a busy factory with up to seven tiles between ends.','pipe-cross',price='',range=7,hasPower=False,liquidCapacity=55)
block('manifold','Manifold','LiquidRouter','liquid',1,'iron-sand/3','Distributes water to adjacent pipes and blocks.','main',price='',liquidCapacity=50)
block('cistern','Cistern','LiquidRouter','liquid',3,'plate/46','Stores cooling water. Leave a reserve at receiving pads and reactors.','manifold',liquidCapacity=2200)
block('tower','Pylon','PowerNode','power',1,'iron-sand/5','Connect nearby buildings into a power grid.',price='',maxNodes=12,laserRange=10)
block('mast','Transmission mast','PowerNode','power',2,'plate/22 wafer/12','Span terrain and leave the factory floor open.','tower',maxNodes=20,laserRange=30)
block('bank','Flywheel bank','Battery','power',2,'plate/26 wafer/14','Bridges peak loads and helps bring reactors to ignition.','tower',consumes=dict(powerBuffered=38000))
block('burner','Carbon turbine','ConsumeGenerator','power',2,'iron-sand/20','Burns one anthracite every three seconds. Enough power for several furnaces.','tower',price='',hasItems=True,itemDuration=180,powerProduction=4,consumes=dict(items=['hardcoal/1']))
block('pv','Solar raft','SolarGenerator','power',2,'plate/15 wafer/8','Produces 54 power per second at reference light. Tile a field edge to edge so the panels share power.','burner',powerProduction=.9)
block('heliostat','Tracking array','SolarGenerator','power',4,'cermet/64 wafer/85 laminate/35','A two-axis array. At Sunward Shelf each one delivers 864 power per second.','pv',4,powerProduction=8)
block('pulse-ring','Pulse ring','ImpactReactor','power',6,'cermet/380 coilpack/170 laminate/240','Supply 1,500 grid power, 30 water per second and a capsule every six seconds. Give the isotope plant its own grid. Net output at full power is 13,500 per second.','bank',7,
    powerProduction=250,itemDuration=360,warmupSpeed=.0022,hasItems=True,itemCapacity=25,liquidCapacity=320,
    consumes=dict(power=25,items=['pellet/1'],liquid=dict(liquid='water',amount=.5)),explosionRadius=17)
block('sling','Cargo sling','LaunchPad','effect',4,'plate/145 wafer/90','Feed a single material, tap the arrow and select another base. Launches 100 units every 20 seconds. Run several cycles before leaving.','spill',2,
    buildVisibility='campaignOnly',launchTime=1200,itemCapacity=100,**wet(6,.1))
block('catch','Recovery pad','LandingPad','effect',3,'plate/80 wafer/50','Select an incoming item and supply 120 water per landing. Run a belt from the edge to storage or a factory.','sling',2,
    buildVisibility='campaignOnly',itemCapacity=100,liquidCapacity=400,consumeLiquidAmount=120,cooldownTime=180)

# Route planning. Each plant has one output and at most three solid feeds.
recipes=[
 ('mill','Reduction mill',2,'iron-sand/38','burner',0,'iron-sand/3 hardcoal/1','plate/3',90,1,0,'Rolls steel for construction and penetrator ammunition.'),
 ('fab','Wafer furnace',2,'iron-sand/35 plate/20','mill',0,'rock-crystal/3 hardcoal/1','wafer/2',75,1.4,0,'Reduces silica with carbon. Keep a separate carbon line when switching to solar.'),
 ('sinter-kiln','Sinter kiln',3,'plate/62 wafer/50','fab',2,'rutile/3 plate/1','cermet/3',96,3,.1,'Water quenches the titanium ceramic before the binder separates.'),
 ('loom','Tape press',3,'cermet/38 wafer/55','sinter-kiln',3,'hardcoal/3 cermet/1','laminate/2',90,3.5,0,'Lays carbon tapes in alternating directions for lightweight armor.'),
 ('still','Isotope plant',4,'laminate/65 cermet/90 wafer/65','loom',5,'lithia/2 plate/1','pellet/2',165,6,.3,'Separates heavy hydrogen from water and seals it in a lithium breeding jacket. One plant sustains four pulse rings.'),
 ('winder','Coil winder',3,'laminate/48 wafer/65 cermet/55','loom',5,'osmir/2 plate/2 wafer/1','coilpack/3',130,4,.12,'Bonds iridium contacts to magnetic windings under water cooling.'),
 ('stepper','Optical stepper',4,'laminate/90 coilpack/60 cermet/90','winder',7,'wafer/3 rock-crystal/2 osmir/1','optic/2',125,10,.18,'Prints light guides on logic wafers. Scale this line for autonomous capital ships.'),
 ('gantry','Orbital assembly hall',6,'optic/155 laminate/220 coilpack/130','stepper',9,'laminate/3 coilpack/2 optic/1','truss/2',200,26,.22,'Tests magnetic joints under load. Send trusses to the core for the last two launches and the orbital array.'),
 ('arc-mill','Induction mill',4,'cermet/110 wafer/80','mill',4,'iron-sand/6','plate/5',90,8,.15,'Reduce magnetite with electrolytic hydrogen. Trades power and water for a completely carbon-free steel line.'),
 ('arc-fab','Plasma wafer line',4,'coilpack/90 cermet/90','fab',7,'rock-crystal/6','wafer/5',100,12,.18,'Electrolytic silicon refining eliminates the last carbon belt from your solar field.')]
for key,title,sz,cost,parent,gate,inputs,out,ticks,p,q,desc in recipes:
    use=dict(power=p,items=stacks(inputs))
    if q: use['liquid']=dict(liquid='water',amount=q)
    block(key,title,'GenericCrafter','crafting',sz,cost,desc,parent,gate,'' if key=='mill' else None,
        craftTime=ticks,itemCapacity=32,liquidCapacity=110,hasPower=True,hasLiquids=bool(q),consumes=use,outputItem=out,
        drawer=draw('DrawDefault',dict(type='DrawGlowRegion',color='ffc277' if key in ('mill','sinter-kiln','arc-mill') else '74f7ee')))
block('parapet','Iron barricade','Wall','defense',1,'iron-sand/5','Cheap, repairable cover for the first lines.',price='',health=420)
block('ablator','Ablative wall','Wall','defense',2,'plate/20 cermet/12','Ceramic tiles absorb beams and blunt heavy fire.','parapet',2,health=3700,absorbLasers=True)
block('returner','Induction wall','Wall','defense',2,'laminate/18 coilpack/12','A magnetic skin can deflect light projectiles.','ablator',7,health=5500,chanceDeflect=42)
block('patch','Repair station','MendProjector','effect',2,'plate/42 wafer/32','Repairs nearby buildings in pulses.','bank',1,range=83,reload=190,healPercent=11,**power(2))
block('bubble','Field screen','ForceProjector','effect',3,'coilpack/55 laminate/50 wafer/75','Stops incoming rounds. Feed water to dissipate heat.','patch',7,shieldHealth=2400,radius=122,cooldownNormal=3,**power(7))
block('scheduler','Dispatch computer','OverdriveProjector','effect',3,'optic/65 cermet/80','Coordinates nearby machines for 45% extra speed. Check power headroom before switching on.','stepper',8,speedBoost=1.45,range=90,hasBoost=False,**power(9))
block('aperture','Orbital timing array','OverdriveProjector','effect',7,'truss/420 optic/260 coilpack/330','Synchronizes a 62-tile-wide district at double speed. Budget 3,600 power per second plus the extra machine load. Build one in a captured sector and feed the frontier.','scheduler',10,range=248,speedBoost=2,hasBoost=False,**power(60))

def slug(d,s,t,**kw):
    return dict(type='BasicBulletType',damage=d,speed=s,lifetime=t,width=7,height=12,frontColor='fff9df',backColor='ffb273',**kw)
def missile(d,r,s,t):
    return dict(type='MissileBulletType',damage=d,splashDamage=d*.65,splashDamageRadius=r,speed=s,lifetime=t,
        homingPower=.095,homingRange=140,trailLength=13,trailWidth=2,trailColor='70e6dc',hitEffect='blastExplosion',despawnEffect='blastExplosion')
def laser(d,r):
    return dict(type='LaserBulletType',length=r,damage=d,width=17,colors=['4e93d280','7cf2e2','ffffff'])
def shell(d,r,s,t):
    return dict(type='ArtilleryBulletType',speed=s,lifetime=t,splashDamage=d,splashDamageRadius=r,
        hitEffect='blastExplosion',despawnEffect='blastExplosion',width=16,height=16,trailLength=12,trailWidth=2.8)
def gun(key,title,sz,cost,desc,parent,gate,reach,reload,sound,p=0,ammo=None,bullet=None,**extra):
    use=dict(coolant=dict(amount=.13))
    if p: use['power']=p
    if ammo: extra.update(ammoTypes=ammo,maxAmmo=45)
    else: extra.update(shootType=bullet)
    block(key,title,'ItemTurret' if ammo else 'PowerTurret','turret',sz,cost,desc,parent,gate,'' if key=='rivet' else None,
        range=reach,reload=reload,rotateSpeed=7 if sz<3 else 4,health=sz*sz*270,shootSound=sound,
        hasPower=bool(p),hasLiquids=True,liquidCapacity=40,consumes=use,**extra)
gun('rivet','Rivet',1,'iron-sand/18','A compact dual-purpose gun. Feed iron sand early. Steel punches through the first target.','parapet',0,168,16,'shootDuo',
    ammo={'iron-sand':slug(15,4,44,ammoMultiplier=4),'plate':slug(31,5,35,pierce=True,pierceCap=2,ammoMultiplier=5)})
gun('prism','Prism',2,'plate/45 wafer/26','Cuts a line through ground formations. Keep a reserve in the flywheels.','rivet',1,154,73,'shootLancer',3,bullet=laser(148,162),targetAir=False)
gun('kestrel','Kestrel',2,'plate/35 wafer/20','Radar-guided bursts track fast aircraft and detonate inside the formation.','rivet',1,212,32,'shootMissile',2.2,bullet=missile(36,26,4.9,51),
    shoot=dict(type='ShootPattern',shots=2,shotDelay=5),targetGround=False)
gun('breakwater','Breakwater',3,'plate/90 cermet/55 wafer/35','Ballistic fire reaches over cover. Keep a short-range gun inside the minimum radius.','prism',2,284,86,'shootRipple',
    ammo={'plate':shell(132,37,4,74),'cermet':shell(247,46,4,74)},minRange=68,targetAir=False,shoot=dict(type='ShootPattern',shots=2,shotDelay=9))
block('needle','Needle','PointDefenseTurret','turret',2,'wafer/55 laminate/34','Intercepts missiles and shells in flight. Overlap two fields above the power plant.','kestrel',4,range=157,bulletDamage=115,reload=7,color='94f7ed',**power(2.8))
gun('rake','Rake',3,'laminate/67 cermet/85','Five kinetic darts sweep a breach. Angle down the road for penetrating fire.','breakwater',5,182,36,'shootSalvo',
    ammo={'plate':slug(51,7,28,pierce=True,pierceCap=3,ammoMultiplier=6),'laminate':slug(94,7,28,pierce=True,pierceCap=5,ammoMultiplier=8)},shoot=dict(type='ShootSpread',shots=5,spread=5))
gun('linac','Linac',4,'coilpack/110 cermet/140 wafer/140','A linear accelerator. Fires a steel penetrator through a whole column. Stores little energy between shots.','rake',7,356,145,'shootForeshadow',16,
    ammo={'plate':slug(1050,18,21,pierce=True,pierceCap=7,pierceBuilding=True,trailLength=14,trailWidth=4,trailColor='83dff7',ammoMultiplier=1)},ammoPerShot=3)
gun('zenith-array','Zenith battery',5,'truss/64 optic/110 coilpack/125','A fusion-powered missile battery. Fires a ten-round guided salvo. Shield its blind spot.','linac',10,440,118,'shootMissile',38,bullet=missile(213,42,6,85),
    minRange=92,shoot=dict(type='ShootPattern',shots=10,shotDelay=4),inaccuracy=18)
# Units are assembled directly. Each plan occupies one pad with a clear exit.
for k,t,sz,cost,parent,gate,p in [
 ('works','Walker works',3,'plate/125 wafer/65','fab',2,3.2),
 ('hangar','Flight line',4,'cermet/95 wafer/110 plate/110','works',3,5),
 ('heavy-yard','Heavy yard',5,'laminate/175 coilpack/100 cermet/140','works',7,11),
 ('slipway','Orbital slipway',7,'truss/110 coilpack/160 optic/100','heavy-yard',10,32)]:
    block(k,t,'UnitFactory','units',sz,cost,'Choose a chassis, feed the listed materials and keep the launch side clear. Tap to set a rally point.',parent,gate,**power(p))
def unit(k,title,air,sz,hp,armor,speed,bullet,reload,sound,desc,yard=None,gate=0,inputs='',seconds=0,**more):
    extra={}
    if yard:
        extra['requirements']=dict(block=yard,time=seconds*60,requirements=stacks(inputs))
        extra['research']=tech(yard,' '.join(f'{i}/{int(v)*4}' for i,v in (a.split('/') for a in inputs.split())),gate)
    else: extra['alwaysUnlocked']=True
    weap=dict(name=k+'-gun',x=round(sz*.26,2),y=0,shootY=sz*.42,mirror=True,alternate=True,rotate=True,
        rotateSpeed=6,reload=reload,recoil=1.4,shootSound=sound,bullet=bullet)
    put('units',k,name=title,description=desc,type='flying' if air else 'mech',flying=air,speed=speed,health=hp,armor=armor,
        hitSize=sz,rotateSpeed=5 if sz<20 else 2.6,engineSize=sz*.18 if air else 0,engineOffset=sz*.46,outlineRadius=2,
        shownPlanets=['meridian'],weapons=[weap],**extra,**more)
unit('pilot','Skiff',True,9,310,1,3.4,slug(7,4,23,buildingDamageMultiplier=.08),26,'shootDuo','Core drone. Mines starter ores and builds structures.',mineTier=2,mineSpeed=7,buildSpeed=1.6,itemCapacity=65,isEnemy=False,coreUnitDock=True)
unit('strider','Strider',False,11,670,4,.78,slug(24,5,30),27,'shootDuo','Affordable line walker. Screen the slower siege teams.','works',2,'plate/32 wafer/14',15)
unit('outrider','Outrider',False,15,1020,4,.56,shell(83,24,4,65),82,'shootArtillerySmall','Indirect fire outranges light base defenses. Vulnerable without an escort.','works',3,'plate/46 wafer/22 cermet/18',26,targetAir=False)
unit('kitewing','Kite',True,11,420,2,3.1,missile(25,13,5,37),34,'shootMissile','Fast interceptor for raiding exposed grid nodes.','hangar',3,'wafer/34 cermet/22',21)
unit('petrel','Petrel',True,16,1190,5,2.1,slug(25,5,35,healPercent=4,collidesTeam=True),29,'shootDuo','Escort aircraft. A repair field restores nearby units. Can also assist construction.','hangar',4,'laminate/35 wafer/35 cermet/24',36,
     buildSpeed=1.5,abilities=[dict(type='RepairFieldAbility',amount=95,reload=160,range=95)])
unit('breakfront','Breakfront',False,23,5200,13,.49,laser(215,216),94,'shootLancer','A shielded line breaker. Keep lighter units under its moving field.','heavy-yard',7,'laminate/110 coilpack/58 cermet/110',64,
     abilities=[dict(type='ForceFieldAbility',radius=62,regen=2.6,max=1350,cooldown=480)])
unit('albatross','Albatross',True,24,3200,8,1.72,missile(112,30,5,59),46,'shootMissile','Standoff attack aircraft for striking isolated heavy guns.','heavy-yard',8,'optic/55 coilpack/64 laminate/95',62)
unit('sidereal','Sidereal',True,38,9800,16,1.08,slug(620,12,33,pierce=True,pierceCap=3,pierceBuilding=True,trailLength=22,trailWidth=4,trailColor='6bdbef'),101,'shootForeshadow',
     'Orbital fire support. Long-range railguns and a repair field sustain a whole strike group.','slipway',10,'truss/72 optic/80 coilpack/95',105,
     abilities=[dict(type='RepairFieldAbility',amount=280,reload=155,range=130)])
put('units','tender',name='Tender',description='Automatically mines the least stocked launch metal. Switch to Assist or Rebuild when your perimeter needs attention.',
    type='flying',flying=True,health=360,speed=2.65,hitSize=10,engineOffset=5,engineSize=2,outlineRadius=2,
    shownPlanets=['meridian'],mineTier=2,mineSpeed=9,mineItems=['copper','lead'],mineWalls=False,mineFloor=True,
    defaultCommand='mine',range=60,buildSpeed=1.15,itemCapacity=52,
    requirements=dict(block='hangar',time=960,requirements=['plate/28','wafer/28']),
    research=tech('hangar','plate/95 wafer/115',3))

for k,title in [('verdigris','Verdigris flats'),('blue-slate','Blue slate'),('flight-deck','Landing apron')]:
    put('blocks',k,type='Floor',name=title,variants=5,shownPlanets=['meridian'])
# Completing the campaign opens one last construction program back in the old districts.
block('rectenna','Orbital rectenna','ConsumeGenerator','power',8,'truss/550 optic/360 coilpack/410',
    'Apogee has reopened the launch corridor. Deploy the collector swarm with research, then build receivers anywhere. Each converts an orbital microwave beam to 9,600 power per second, even on Far Side. Supply 54 water per second to cool the rectifier banks.',
    'aperture',12,'truss/1800 optic/1200 coilpack/950',hasLiquids=True,liquidCapacity=320,hasItems=False,
    powerProduction=160,consumes=dict(liquid=dict(liquid='water',amount=.9)),drawer=draw('DrawDefault',dict(type='DrawGlowRegion',color='8bf2e5')))
