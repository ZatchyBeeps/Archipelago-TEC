from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Region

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


def make_regions(world: TECWorld):
    root = Region("Menu", world.player, world.multiworld)
    world.multiworld.regions += [root]
    story_areas = [Region(f"Area {num}", world.player, world.multiworld) for num in range(1,7)]
    for region in story_areas:
        root.connect(region, f"{region.name} Access")
        world.multiworld.regions += [region]
    for stage_region, area in {Region(name, world.player, world.multiworld): reg for name, reg in zen_regions.items()}.items():
        world.multiworld.regions += [stage_region]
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
    for mode, group in mode_regions.items():
        region_groups[group-1].connect(mode, f"{mode.name} Access")
        world.multiworld.regions += [mode]

def get_effect_regions(world: TECWorld) -> dict[str, int]:
    return {f"{name} Mode": area for name, area in effect_regions.items()}

def get_effect_regions_filtered(world: TECWorld):
    return {f"{name} Mode": area for name, area in effect_regions.items() if not is_effect_mode_exluded(name, area, world.options.excluded_modes.value)}
