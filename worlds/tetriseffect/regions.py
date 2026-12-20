from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from BaseClasses import Entrance, Region

if TYPE_CHECKING:
    from . import TECWorld

zen_regions = {
    'The Deep':             1,
    'Pharaoh\'s Code':      1,
    'Karma Wheel':          1,
    'Jellyfish Chorus':     2,
    'Da Vinci':             2,
    'Prayer Circles':       2,
    'Ritual Passion':       2,
    'Deserted':             3,
    'Dolphin Surf':         3,
    'Downtown Jazz':        3,
    'Spirit Canyon':        3,
    'Jewel Veil':           4,
    'Forest Dawn':          4,
    'Kaleidoscope':         4,
    'Turtle Dreams':        4,
    'Celebration':          4,
    'Sunset Breeze':        5,
    'Aurora Peak':          5,
    'Zen Blossoms':         5,
    'Ying & Yang':          5,
    'Hula Soul':            5,
    'Starfall':             6,
    'Balloon High':         6,
    'Mermaid Cove':         6,
    'Orbit':                6,
    'Stratosphere':         6,
    'Metamorphosis':        7
}

effect_regions = {
    'Marathon':             1, 
    'Zone Marathon':        1,
    'Ultra':                1,
    'Sprint':               1,
    'Master':               1,
    'Classic Score Attack': 1,
    'Chill Marathon':       2,
    'Quick Play':           2,
    'Playlist (Sea)':         2,
    'Playlist (Wind)':        2,
    'Playlist (World)':       2,
    'All Clear':            3,
    'Combo':                3,
    'Target':               3,
    'Countdown':            4,
    'Purify':               4,
    'Mystery':              4,
}

def obtain_effect_region(name: str):
    for region, group in effect_regions.items():
        if region in name: 
            return group
    return 0

def obtain_effect_region_name(name: str):
    for region, _ in effect_regions.items():
        if region in name: 
            return region
    return name

def is_effect_mode_exluded(name: str, group_id: int, exclude_list: set[str]):
    # if name not in excluded list AND group not in excluded list
    return name in exclude_list or (
        (group_id == 1 and "Classic" in exclude_list) or
        (group_id == 2 and "Relax" in exclude_list) or
        (group_id == 3 and "Focus" in exclude_list) or
        (group_id == 4 and "Adventorous" in exclude_list)
    )


def better_make_regions(world: TECWorld):
    root = Region("Menu", world.player, world.multiworld)
    world.multiworld.regions += [root]
    story_areas = [Region(f"Area {num}", world.player, world.multiworld) for num in range(1,7)]
    for region in story_areas:
        #print(region.name)
        root.connect(region, f"{region.name} Access")
        world.multiworld.regions += [region]
    for stage_region, area in {Region(name, world.player, world.multiworld): reg for name, reg in zen_regions.items()}.items():
        world.multiworld.regions += [stage_region]
        #print(stage_region.name)
        if stage_region.name == "Metamorphosis":
            root.connect(stage_region, f"{stage_region.name} Stage Access")
            continue
        story_areas[area-1].connect(stage_region, f"{stage_region.name} Stage Access")

def make_effect_regions(world: TECWorld):
    region_groups = [Region(group_name, world.player, world.multiworld) for group_name in ["Classic", "Relax", "Focus", "Adventurous"]]
    root = world.get_region("Menu")
    for region in region_groups:
        root.connect(region, f"{region.name} Mode Group Access")
        world.multiworld.regions += [region]
    mode_regions = {Region(name, world.player, world.multiworld): area for name, area in get_effect_regions(world).items()}
    #print(len(mode_regions))
    for mode, group in mode_regions.items():
        region_groups[group-1].connect(mode, f"{mode.name} Access")
        #print(mode.name)
        world.multiworld.regions += [mode]

def get_effect_regions(world: TECWorld) -> dict[str, int]:
    return {f"{name} Mode": area for name, area in effect_regions.items()}

def get_effect_regions_filtered(world: TECWorld):
    return {f"{name} Mode": area for name, area in effect_regions.items() if not is_effect_mode_exluded(name, area, world.options.excluded_modes.value)}


# From here to below is deprecated. I just left this here to laugh at myself



def make_regions(world: TECWorld):
    better_make_regions(world)
    make_effect_regions(world)
    return
    root = Region("Menu", world.player, world.multiworld)
    world.multiworld.regions += [root]

    zen_area_one = Region("Area 1", world.player, world.multiworld)
    zen_area_two = Region("Area 2", world.player, world.multiworld)
    zen_area_three = Region("Area 3", world.player, world.multiworld)
    zen_area_four = Region("Area 4", world.player, world.multiworld)
    zen_area_five = Region("Area 5", world.player, world.multiworld)
    zen_area_six = Region("Area 6", world.player, world.multiworld)

    zen_created_regions = {Region(name, world.player, world.multiworld): reg for name, reg in zen_regions.items()}
    zen_areas = [zen_area_one, zen_area_two, zen_area_three, zen_area_four, zen_area_five, zen_area_six]
    zen_total_regions = zen_areas
    zen_total_regions += [region for region, _ in zen_created_regions.items()]
    world.multiworld.regions += zen_total_regions

    # Set up areas first
    if world.options.unlock_method.value == 1:
        for region_area in zen_areas:
            root.connect(region_area, f"{region_area.name} Area Access", lambda state: state.has(f"{region_area.name} Unlock", world.player))
    else:
        for region_area in [zen_area_one, zen_area_two, zen_area_three, zen_area_four, zen_area_five, zen_area_six]: # For some reason, if changed to zen_areas it will make the logic explode, even tho it's the same damn thing
            root.connect(region_area, f"{region_area.name} Area Access")


    # Then stages
    for region, area in zen_created_regions.items():
        match area:
            case 1:
                if world.options.unlock_method.value == 0: zen_area_one.connect(region, f"{region.name} Stage Access", lambda state: state.has(f"{region.name} Unlock", world.player))
                else: zen_area_one.connect(region, f"{region.name} Stage Access")
            case 2:
                if world.options.unlock_method.value == 0: zen_area_two.connect(region, f"{region.name} Stage Access", lambda state: state.has(f"{region.name} Unlock", world.player))
                else: zen_area_two.connect(region, f"{region.name} Stage Access")
            case 3:
                if world.options.unlock_method.value == 0: zen_area_three.connect(region, f"{region.name} Stage Access", lambda state: state.has(f"{region.name} Unlock", world.player))
                else: zen_area_three.connect(region, f"{region.name} Stage Access")
            case 4:
                if world.options.unlock_method.value == 0: zen_area_four.connect(region, f"{region.name} Stage Access", lambda state: state.has(f"{region.name} Unlock", world.player))
                else: zen_area_four.connect(region, f"{region.name} Stage Access")
            case 5:
                if world.options.unlock_method.value == 0: zen_area_five.connect(region, f"{region.name} Stage Access", lambda state: state.has(f"{region.name} Unlock", world.player))
                else: zen_area_five.connect(region, f"{region.name} Stage Access")
            case 6:
                if world.options.unlock_method.value == 0: zen_area_six.connect(region, f"{region.name} Stage Access", lambda state: state.has(f"{region.name} Unlock", world.player))
                else: zen_area_six.connect(region, f"{region.name} Stage Access")
            case 7:
                root.connect(region, f"{region.name} Stage Access", lambda state: state.has(f"{region.name} Unlock", world.player))

    # Repeat for effect mode (if enabled)
    if world.options.include_effect:
        classic_region: Region = None
        relax_region: Region = None
        focus_region: Region = None
        adventure_region: Region = None
        if not "Classic" in world.options.excluded_modes.value:
            classic_region = Region("Classic Modes", world.player, world.multiworld, "Classic Effects")
        if not "Relax" in world.options.excluded_modes.value:
            relax_region = Region("Relax Modes", world.player, world.multiworld, "Relax Effects")
        if not "Focus" in world.options.excluded_modes.value:
            focus_region = Region("Focus Modes", world.player, world.multiworld, "Focus Effects")
        if not "Adventurous" in world.options.excluded_modes.value:
            adventure_region = Region("Adventurous Modes", world.player, world.multiworld, "Adventurous Effects")
        group_regions = [classic_region, relax_region, focus_region, adventure_region]

        for region in group_regions:
            if region is None: continue
            world.multiworld.regions += [region]
            if world.options.unlock_method.value == 0:
                root.connect(region, f"{region.name} Access")
            else:
                root.connect(region, f"{region.name} Access", lambda state: state.has(f"Effect: {region.name} Unlock", world.player))
            


        created_effec_regions = {Region(name, world.player, world.multiworld): area for name, area in get_effect_regions(world).items() if group_regions[area-1] is not None}
        world.multiworld.regions += [region for region, _ in created_effec_regions.items()]

        for region, area in created_effec_regions.items():
            if world.options.unlock_method.value == 0:
                group_regions[area-1].connect(region, f"{region.name} Access")
            else:
                group_regions[area-1].connect(region, f"{region.name} Access")



