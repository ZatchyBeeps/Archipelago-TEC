from __future__ import annotations

import math
from typing import TYPE_CHECKING

from rule_builder.field_resolvers import FromOption
from rule_builder.options import OptionFilter
from rule_builder.rules import AtLeast, CanReachRegion, False_, Has, HasFromListUnique, HasFromList, And, True_

from .locations import misc_locations, get_areas_ranksanities, offset
from .regions import zen_regions, get_effect_regions_filtered, get_effect_regions
from .items import zen_levels
from .options import StartWithZone, IncludeEffectMode, GoalLevelRequiremnt

if TYPE_CHECKING:
    from . import TECWorld

#Note to self: area ranks are whenever they please when an effect mode is around for some reason?

def create_zen_region_rules(world: TECWorld):
    if world.options.unlock_method == 0:
        for region_name, _ in zen_regions.items():
            if region_name == "Metamorphosis": continue
            entrance = world.get_entrance(f"{region_name} Stage Access")
            world.set_rule(entrance, Has(f"{region_name} Unlock"))
    else:
        for region_area in range(1,7):
            entrance = world.get_entrance(f"Area {region_area} Access")
            world.set_rule(entrance, Has(f"Area {region_area} Unlock"))
    world.set_rule(world.get_entrance("Metamorphosis Stage Access"),Has("Metamorphosis Unlock") & GetEndingAccessRuleGrouped(world))

def GetEndingAccessRuleGrouped(world: TECWorld):
    #if world.options.unlock_method.value == 0: return False_()
    return AtLeast(FromOption(GoalLevelRequiremnt),
            CanReachRegion('The Deep'),       
            CanReachRegion('Pharaoh\'s Code'),
            CanReachRegion('Karma Wheel'),
            CanReachRegion('Jellyfish Chorus'),
            CanReachRegion('Da Vinci'),
            CanReachRegion('Prayer Circles'),
            CanReachRegion('Ritual Passion'),
            CanReachRegion('Deserted'),
            CanReachRegion('Dolphin Surf'),
            CanReachRegion('Downtown Jazz'),
            CanReachRegion('Spirit Canyon'),
            CanReachRegion('Jewel Veil'),
            CanReachRegion('Forest Dawn'),
            CanReachRegion('Kaleidoscope'),
            CanReachRegion('Turtle Dreams'),
            CanReachRegion('Celebration'),
            CanReachRegion('Sunset Breeze'),
            CanReachRegion('Aurora Peak'),
            CanReachRegion('Zen Blossoms'),
            CanReachRegion('Ying & Yang'),
            CanReachRegion('Hula Soul'),
            CanReachRegion('Starfall'),
            CanReachRegion('Balloon High'),
            CanReachRegion('Mermaid Cove'),
            CanReachRegion('Orbit'),
            CanReachRegion('Stratosphere'),
            effect_mode_reachable_rule(world, 'Marathon Mode'),
            effect_mode_reachable_rule(world, 'Zone Marathon Mode'),
            effect_mode_reachable_rule(world, 'Ultra Mode'),
            effect_mode_reachable_rule(world, 'Sprint Mode'),
            effect_mode_reachable_rule(world, 'Master Mode'),
            effect_mode_reachable_rule(world, 'Classic Score Attack Mode'),
            effect_mode_reachable_rule(world, 'Chill Marathon Mode'),
            effect_mode_reachable_rule(world, 'Quick Play Mode'),
            effect_mode_reachable_rule(world, 'Playlist (Sea) Mode'),
            effect_mode_reachable_rule(world, 'Playlist (Wind) Mode'),
            effect_mode_reachable_rule(world, 'Playlist (World) Mode'),
            effect_mode_reachable_rule(world, 'All Clear Mode'),
            effect_mode_reachable_rule(world, 'Combo Mode'),
            effect_mode_reachable_rule(world, 'Target Mode'),
            effect_mode_reachable_rule(world, 'Countdown Mode'),
            effect_mode_reachable_rule(world, 'Purify Mode'),
            effect_mode_reachable_rule(world, 'Mystery Mode'),
            )


def effect_mode_reachable_rule(world: TECWorld, location: str):
    if location in get_effect_regions_filtered(world):
        return CanReachRegion(location, options=[OptionFilter(IncludeEffectMode, 1)])
    else: return False_()

def create_zen_area_ranksanity_rules(world: TECWorld):
    if world.options.unlock_method.value == 1:
        for name, data in get_areas_ranksanities(world).items():
            world.set_rule(world.get_location(name), And(
                Has(f"{data.in_area} Unlock"),
                find_if_zone_require(data.identifier)) )
        return
            
    for name, data in get_areas_ranksanities(world).items():
        stages_req = 1
        if "C Rank" in name or "B Rank" in name: stages_req = 2
        elif "A Rank" in name or "S Rank" in name: stages_req = 3
        if "SS Rank" in name: stages_req = 4

        match data.in_area:
            case "Area 1":
                if stages_req != 1: stages_req-=1
                world.set_rule(world.get_location(name), And(
                    AtLeast(stages_req, CanReachRegion('The Deep'),CanReachRegion('Pharaoh\'s Code'),CanReachRegion('Karma Wheel')), 
                    find_if_zone_require(data.identifier)) )
            case "Area 2":
                world.set_rule(world.get_location(name), And(
                    AtLeast(stages_req, CanReachRegion('Jellyfish Chorus'),CanReachRegion('Da Vinci'),CanReachRegion('Prayer Circles'),CanReachRegion('Ritual Passion')), 
                    find_if_zone_require(data.identifier)) )
            case "Area 3":
                world.set_rule(world.get_location(name), And(
                    AtLeast(stages_req, CanReachRegion('Deserted'),CanReachRegion('Dolphin Surf'),CanReachRegion('Downtown Jazz'),CanReachRegion('Spirit Canyon')), 
                    find_if_zone_require(data.identifier)) )
            case "Area 4":
                world.set_rule(world.get_location(name), And(
                    AtLeast(stages_req, CanReachRegion('Jewel Veil'),CanReachRegion('Forest Dawn'),CanReachRegion('Kaleidoscope'),CanReachRegion('Turtle Dreams'),CanReachRegion('Celebration')), 
                    find_if_zone_require(data.identifier)) )
            case "Area 5":
                world.set_rule(world.get_location(name), And(
                    AtLeast(stages_req, CanReachRegion('Sunset Breeze'),CanReachRegion('Aurora Peak'),CanReachRegion('Zen Blossoms'),CanReachRegion('Ying & Yang'),CanReachRegion('Hula Soul')), 
                    find_if_zone_require(data.identifier)) )
            case "Area 6":
                if "S Rank" in name: stages_req = 4
                world.set_rule(world.get_location(name), And(
                    AtLeast(stages_req, CanReachRegion('Starfall'),CanReachRegion('Balloon High'),CanReachRegion('Mermaid Cove'),CanReachRegion('Orbit'),CanReachRegion('Stratosphere')), 
                    find_if_zone_require(data.identifier)) )

def find_if_zone_require(rank: set[str]):
    if "B Rank" in rank or "A Rank" in rank or "S Rank" in rank or "SS Rank" in rank: return Has("Zone Unlock", options=[OptionFilter(StartWithZone, 1)], filtered_resolution=True)
    return True_()


def create_oasis_region_rules(world: TECWorld):
    if world.options.unlock_method == 0:
        for region_name, _ in get_effect_regions(world).items():
            entrance = world.get_entrance(f"{region_name} Access")
            world.set_rule(entrance, Has(f"Effect: {region_name} Unlock"))
    else:
        for region_area in ["Classic", "Relax", "Focus", "Adventurous"]:
            if region_area in world.options.excluded_modes.value: continue
            entrance = world.get_entrance(f"{region_area} Mode Group Access")
            world.set_rule(entrance, Has(f"Effect: {region_area} Modes Unlock"))

def apply_trick_location_rules(world: TECWorld):
    iteration = 0
    for num in [world.options.tspin_locations_num, world.options.backtoback_locations_num, world.options.tetrisclear_locations_num, 
                world.options.combo_locations_num, world.options.all_clear_locations_num, world.options.tspin_triple_locations_num,
                world.options.octotris_locations_num, world.options.dodecatris_locations_num, world.options.decahexatris_locations_num,
                world.options.perfectris_locations_num, world.options.ultimatris_locations_num, world.options.kirbtris_locations_num]:
        if num.value != 0:
            ApplyTrickRule(world, (50 * iteration) + offset + 1000, num.value, iteration)
        iteration += 1


def ApplyTrickRule(world: TECWorld, location_id: int, option: int, option_num: int):
    # id 1250 is unused so I just skip forward (FOR NOW)
    if location_id >= 58250: location_id += 50

    # This only has effect if spread was set to fixed
    nat_add: float
    if option_num == 0 or option_num == 3 or option_num == 6: nat_add = 4
    elif option_num == 1 or option_num == 2 or option_num == 8: nat_add = 3
    elif option_num == 10: nat_add = 1
    elif option_num == 11: nat_add = 0.5
    else: nat_add = 2

    # Puts a zone requirement on zone locations
    if option_num >= 6: zone = Has("Zone Unlock")
    else: zone = True_()



    for n in range(1, option):
        location = world.get_location(world.location_id_to_name[location_id + n-1])
        if option == 1: option = 2 # Avoids placing single checks into the last stage unlock, instead placing it at the halfway point
        if world.options.trick_location_spread.value == 0: world.set_rule(location, GetStagesRule(math.floor(n / nat_add) + 1, world.options.include_effect.value==1, world.options.unlock_method.value == 0) & zone)
        else: world.set_rule(location, GetStagesRule(math.floor(world.options.stage_clears_required_to_goal.value / option) * n, world.options.include_effect.value==1, world.options.unlock_method.value == 0) & zone)


def GetStagesRule(required: int, effect: bool, is_individual: bool):
    if is_individual:
    #    if effect:
        return HasFromListUnique('The Deep Unlock','Pharaoh\'s Code Unlock','Karma Wheel Unlock', 'Jellyfish Chorus Unlock','Da Vinci Unlock','Prayer Circles Unlock','Ritual Passion Unlock', 'Deserted Unlock','Dolphin Surf Unlock','Downtown Jazz Unlock','Spirit Canyon Unlock', 'Jewel Veil Unlock','Forest Dawn Unlock','Kaleidoscope Unlock','Turtle Dreams Unlock','Celebration Unlock', 'Sunset Breeze Unlock','Aurora Peak Unlock','Zen Blossoms Unlock','Ying & Yang Unlock','Hula Soul Unlock', 'Starfall Unlock','Balloon High Unlock','Mermaid Cove Unlock','Orbit Unlock','Stratosphere Unlock','Effect: Marathon Mode Unlock', 'Effect: Zone Marathon Mode Unlock', 'Effect: Ultra Mode Unlock', 'Effect: Sprint Mode Unlock', 'Effect: Master Mode Unlock', 'Effect: Classic Score Attack Mode Unlock', 'Effect: Chill Marathon Mode Unlock', 'Effect: Quick Play Mode Unlock', 
                'Effect: Playlist (Sea) Mode Unlock', 'Effect: Playlist (Wind) Mode Unlock', 'Effect: Playlist (World) Mode Unlock', 'Effect: All Clear Mode Unlock', 'Effect: Combo Mode Unlock', 'Effect: Target Mode Unlock', 'Effect: Countdown Mode Unlock', 'Effect: Purify Mode Unlock', 'Effect: Mystery Mode Unlock', count=required)
    #    else:
    #        return HasFromListUnique('The Deep Unlock','Pharaoh\'s Code Unlock','Karma Wheel Unlock', 'Jellyfish Chorus Unlock','Da Vinci Unlock','Prayer Circles Unlock','Ritual Passion Unlock', 'Deserted Unlock','Dolphin Surf Unlock','Downtown Jazz Unlock','Spirit Canyon Unlock', 'Jewel Veil Unlock','Forest Dawn Unlock','Kaleidoscope Unlock','Turtle Dreams Unlock','Celebration Unlock', 'Sunset Breeze Unlock','Aurora Peak Unlock','Zen Blossoms Unlock','Ying & Yang Unlock','Hula Soul Unlock', 'Starfall Unlock','Balloon High Unlock','Mermaid Cove Unlock','Orbit Unlock','Stratosphere Unlock', count=required)
    else:
        return HasFromListUnique('Area 1 Unlock', 'Area 2 Unlock', 'Area 3 Unlock', 'Area 4 Unlock', 'Area 5 Unlock', 'Area 6 Unlock', 'Effect: Classic Modes Unlock', 'Effect: Relax Modes Unlock', 'Effect: Focus Modes Unlock', 'Effect: Adventurous Modes Unlock', count=round(required/4.3))

# Deprecated
#def create_rules(world: TECWorld):
#    if world.options.unlock_method.value == 0:
#        for region_name, _ in zen_regions.items():
#            entrance = world.get_entrance(f"{region_name} Stage Access")
#            requirement_rule = Has(f"{region_name} Unlock")
#            world.set_rule(entrance, requirement_rule)
#
#        if world.options.include_effect:
#            for region_name, _ in get_effect_regions(world).items():
#                # Had to do this instead of doing a big set of changes if I changed the names
#                if "Sea" in region_name:
#                    region = world.get_entrance(f"{region_name} Access")
#                    requirement_rule = Has(f"Effect: Playlist (Sea) Mode Unlock")
#                    world.set_rule(region, requirement_rule)
#                    continue
#                elif "Wind" in region_name:
#                    region = world.get_entrance(f"{region_name} Access")
#                    requirement_rule = Has(f"Effect: Playlist (Wind) Mode Unlock")
#                    world.set_rule(region, requirement_rule)
#                    continue
#                elif "World" in region_name:
#                    region = world.get_entrance(f"{region_name} Access")
#                    requirement_rule = Has(f"Effect: Playlist (World) Mode Unlock")
#                    world.set_rule(region, requirement_rule)
#                    continue
#                region = world.get_entrance(f"{region_name} Access")
#                requirement_rule = Has(f"Effect: {region_name} Unlock")
#                world.set_rule(region, requirement_rule)
#
#    else:
#        for area_num in range(1, 6):
#            entrance = world.get_entrance(f"Area {area_num} Area Access")
#            rule = Has(f"Area {area_num} Unlock")
#
#        if world.options.include_effect:
#            group_list = [name for name in ["Classic", "Relax", "Focus", "Adventurous"] if not name in world.options.excluded_modes.value]
#            for group in group_list:
#                requirement_rule = Has(f"Effect: {group} Modes Unlock")
#                region = world.get_entrance(f"{group} Modes Access")
#
#
#    # Locations
#    if world.options.enable_ranksanity.value:
#        for name, data in get_areas_ranksanities(world).items():
#            location = world.get_location(name)
#            difficulty_increase = 1
#            if "C Rank" in name or "B Rank" in name:
#                difficulty_increase = 2
#            elif "A Rank" in name or "S Rank" in name:
#                difficulty_increase = 3
#            elif "SS Rank" in name:
#                difficulty_increase = 4
#
#            if data.in_area == "Area 1":
#                if difficulty_increase == 4: 
#                    difficulty_increase = 3
#                elif difficulty_increase == 1: 
#                    difficulty_increase = 2 # Prevent it from being 0
#                rule = HasFromList('The Deep Unlock','Pharaoh\'s Code Unlock','Karma Wheel Unlock', count=difficulty_increase-1)
#            elif data.in_area == "Area 2":
#                rule = HasFromList('Jellyfish Chorus Unlock','Da Vinci Unlock','Prayer Circles Unlock','Ritual Passion Unlock', count=difficulty_increase)
#            elif data.in_area == "Area 3":
#                rule = HasFromList('Deserted Unlock','Dolphin Surf Unlock','Downtown Jazz Unlock','Spirit Canyon Unlock', count=difficulty_increase)
#            elif data.in_area == "Area 4":
#                rule = HasFromList('Jewel Veil Unlock','Forest Dawn Unlock','Kaleidoscope Unlock','Turtle Dreams Unlock','Celebration Unlock', count=difficulty_increase)
#            elif data.in_area == "Area 5":
#                rule = HasFromList('Sunset Breeze Unlock','Aurora Peak Unlock','Zen Blossoms Unlock','Ying & Yang Unlock','Hula Soul Unlock', count=difficulty_increase)
#            elif data.in_area == "Area 6":
#                rule = HasFromList('Starfall Unlock','Balloon High Unlock','Mermaid Cove Unlock','Orbit Unlock','Stratosphere Unlock', count=difficulty_increase)
#
#            if "B Rank" in name or "A Rank" in name or "S Rank" in name or "SS Rank" in name:
#                requirement = rule & Has("Zone Unlock")
#            else:
#                requirement = rule
#
#            world.set_rule(location, requirement)
#
#    # Prevents a gigantic sphere 1 from just trick locations by evenly requiring one more stage for every 10 of these location
#    for n in range(1, 50):
#        for name, data in misc_locations.items():
#            try:
#                amount_needed = math.floor(n/4)+1
#                t_location = world.get_location(world.location_id_to_name[data.location_id + n-1+offset])
#                base_rule = HasFromListUnique('The Deep Unlock','Pharaoh\'s Code Unlock','Karma Wheel Unlock', 'Jellyfish Chorus Unlock','Da Vinci Unlock','Prayer Circles Unlock','Ritual Passion Unlock', 'Deserted Unlock','Dolphin Surf Unlock','Downtown Jazz Unlock','Spirit Canyon Unlock', 'Jewel Veil Unlock','Forest Dawn Unlock','Kaleidoscope Unlock','Turtle Dreams Unlock','Celebration Unlock', 'Sunset Breeze Unlock','Aurora Peak Unlock','Zen Blossoms Unlock','Ying & Yang Unlock','Hula Soul Unlock', 'Starfall Unlock','Balloon High Unlock','Mermaid Cove Unlock','Orbit Unlock','Stratosphere Unlock', count=amount_needed)
#                location_r = None
#                if "Zone" in data.identifier:
#                    location_r = Has("Zone Unlock") & base_rule
#                else:
#                    location_r = base_rule
#                world.set_rule(t_location, location_r)
#            except KeyError:
#                continue
#
#
#    ending_region = world.get_entrance("Metamorphosis Stage Access")
#    stages_req = world.options.stage_clears_required_to_goal.value
#    if not world.options.include_effect.value and stages_req > 26: stages_req = 26
#    elif len(world.options.excluded_modes.value) + stages_req > 43: stages_req -= len(world.options.excluded_modes.value)
#    ending_stage = Has("Metamorphosis Unlock") & Has("Stage Cleared", stages_req)
#    world.set_rule(ending_region, ending_stage)
        

