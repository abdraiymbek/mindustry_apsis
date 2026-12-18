# Apsis

A twelve-sector campaign for Mindustry 8.160.8. Restore an orbital launch corridor on a tidally locked world, starting with a pair of drills and an iron-fed gun.

**[Download Apsis.zip](dist/Apsis.zip)** · [Build and test](dev/README.md)

## Install on iPhone

1. Sign in to the private repository in Safari. Open the ZIP link above and tap **Download raw file**. Leave the ZIP compressed in Files.
2. Open Mindustry and choose **Mods → Import Mod → Import File**. Pick **Apsis.zip** and restart the game when prompted.
3. Open **Play → Campaign**. Select **Apsis** in the planet list, then **01 First Light**. A brand-new profile may ask you to pick either standard planet first. Confirm either choice to reach the planet list.

If you already have a campaign, export a backup before changing your mod list. Leave Apsis enabled when opening an Apsis save. The import ZIP contains JSON definitions, original PNG sprites and MSAV maps. No Java, JavaScript, additional mods or saved schematics are required.

## First Light

The red-orange seam west of the landing apron is iron sand. Put an Auger there and route its belt into the core. Use a separate feed for Rivets covering the northern pass. A second Auger on anthracite lets you power the reduction mill and roll your first steel.

Mine quartz north of the core to discover the wafer furnace. The small pond southeast of the apron is enough to start experimenting with water boosts. Every manufactured material has a single output and at most three solid inputs. Use the building info panel to check quantities.

**Before leaving**, put copper and lead into the core. Mindustry charges 1,000 copper and 800 lead for the standard launch core, plus the destination's supplies. Research the next sector in the Apsis tree after capture. Any eligible base with the full loadout can fund a launch. Later, build Tenders to replenish both launch metals automatically.

## Build a supply network

Captured sectors still contribute their stockpiles to research. Keep a manufacturing district running there and choose what to keep, ship or spend.

- **Sunward Shelf** gets 180% sunlight. A tracking array delivers 864 power per second there. Try covering the western terrace in solar and diverting the carbon to wafers and airframes.
- **Blue Cut** has the first rutile deposits. Water-cooled rotary drills and sinter kilns can turn it into a steady supply of cermet.
- **Crosswind** is the last defensive stop before the first assault. Stage a mix of Striders and Outriders, or build a flight line and hit the power arrays from above.

After Sunward Shelf, research the Spillway, Cargo sling and Recovery pad. Connect a single product to a powered, watered sling. Tap its arrow and choose a sector with your own base. All slings in one sector share a destination. Run for at least a minute at steady supply so the export average settles. A saturated sling launches 100 items every 20 seconds.

At the destination, select the product on a Recovery pad. Supply 120 water per landing and belt the cargo out. The pad can redirect exporters for its selected item. One base can receive different products from several sectors. If nothing lands, check the source's export rate, destination, pad water and output belt.

<details>
<summary>Later operations and the project after the finale</summary>

Take Salt Mirror and Far Side in either order. Salt Mirror can make fusion capsules. Far Side has iridium for field coils but only 38% sunlight. Research for Ignition Basin draws on both stockpiles. Bring the pulse ring online with 1,500 spare grid power, one capsule every six seconds and 30 water per second. At equilibrium the ring supplies 13,500 net power per second.

High Water and Long Baseline lead to the orbital assembly hall. The same orbital trusses feed the Sidereal strike ship, Zenith missile battery and orbital timing array. Pick a priority before the final assault on four enemy cores.

Capturing Apogee opens the orbital rectenna project behind the timing array. Research the collector swarm with trusses, photonic processors and field coils. Each receiver then supplies 9,600 power per second in any sector as long as it gets 54 water per second. Take one back to Far Side and see how much of the old turbine district you can retire.

</details>

## Test coverage

The packaged mod has been loaded in Mindustry v160.8 on desktop and its headless engine. Automated tests cover the sector routes, research dependencies, factory outputs, unit plans, reactor startup and cargo exchange. A physical iPhone and full-length human campaign playthrough remain untested. Difficulty can be adjusted from the planet screen.
