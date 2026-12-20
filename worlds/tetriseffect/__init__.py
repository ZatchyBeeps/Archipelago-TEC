from worlds.AutoWorld import WebWorld, World
from Options import OptionError
from .options import TECGameOptions, tec_option_groups
from . import locations, regions, rules
from rule_builder.rules import Has
import settings

from .items import TECItem, item_table, itemlist, zen_levels, zen_areas, effect_adventure_levels, effect_classic_levels, effect_focus_levels, effect_relax_levels, effect_groups, traps, tetrimino_items, garbage

class TECWorldWeb(WebWorld):
    option_groups = tec_option_groups

class TECSettings(settings.Group):
    class AllowKirbtrisLocations(settings.Bool):
        """Set this to true if you would like to allow players to have kirbtris zone locations, which require a lot of skill and practice to do."""

    class AllowMasterModeInclusion(settings.Bool):
        """Set this to true if you would like to allow players to include the Master Effect mode and it's locations onto their options.
        Fortunately *clearing* an Effect mode in this implementation takes as much as obtaining a C rank but to even reach that or get the rest of it's checks the player has to be able to whitstand the insane speeds.

        Fun fact: the amount of actual, vanilla clears of this mode remains below 20 worldwide.
        **Only** allow this if you trust the player's skills."""

    allow_kirbtris_locations: AllowKirbtrisLocations | bool = False
    allow_including_master_mode: AllowMasterModeInclusion | bool = False

class TECWorld(World):
    game = "Tetris Effect: Connected"
    options_dataclass = TECGameOptions
    options: TECGameOptions # type: ignore
    location_name_to_id = locations.get_location_table()
    item_name_to_id = item_table
    origin_region_name = "Menu"
    web = TECWorldWeb()
    settings: TECSettings # type: ignore

    def generate_early(self):
        if self.options.include_effect.value and (not self.settings.allow_including_master_mode and not "Master" in self.options.excluded_modes.value):
            raise OptionError("Player " + self.player_name + " has included the Master Effect mode which is blocked by the host. You can change this in your host.yaml file, otherwise ensure 'Master' is in the excluded_modes list option")
        
        if not self.options.include_effect.value and self.options.stage_clears_required_to_goal.value > 26:
            print("Player " + self.player_name + " has too many stage goals than there are available. Reducing to 26...") 
            self.options.stage_clears_required_to_goal.value = 26
        elif 17 - len(regions.get_effect_regions_filtered(self)) + self.options.stage_clears_required_to_goal.value > 43:
            print("Player " + self.player_name + " has too many stage goals than there are available due to exlusions. Adjusting...") 
            self.options.stage_clears_required_to_goal.value -= len(self.options.excluded_modes.value)

        if not self.settings.allow_kirbtris_locations and self.options.kirbtris_locations_num.value != 0:
            print("Player " + self.player_name + " has kirbtris locations enabled, but they are not allowed by the host. Change this in your host.yaml file if you would like to allow them. Changing to 0...")
            self.options.kirbtris_locations_num.value = 0




    def create_item(self, name):
        item = TECItem(name, itemlist[name].priority, itemlist[name].item_id, self.player)
        for exclusion in self.options.excluded_modes.value:
            snippet = "Effect: " + exclusion + " Mode Unlock"
            if name == snippet:
                item = TECItem(name, items.ItemClassification.filler, itemlist[name].item_id, self.player)
                print("[TE:C] Reduced item priority: " + name)
        return item


    def get_filler_item_name(self):
        if self.random.randint(0, 99) >= self.options.trap_fill_percentage.value:
            return self.random.choice(garbage)
        else:
            return self.random.choice(traps)

    def create_items(self):
        items_to_create = []
        if self.options.unlock_method.value == 0:
            items_to_create: list[str] = list.copy(zen_levels)
            thing = items_to_create.pop(self.random.randint(0, 25))
            print("Starting with " + thing + " for player " + self.player_name)
            self.push_precollected(self.create_item(thing))
            if self.options.include_effect:
                if not "Classic" in self.options.excluded_modes.value:
                    items_to_create += effect_classic_levels
                if not "Relax" in self.options.excluded_modes.value:
                    items_to_create += effect_relax_levels
                if not "Focus" in self.options.excluded_modes.value:
                    items_to_create += effect_focus_levels
                if not "Adventurous" in self.options.excluded_modes.value:
                    items_to_create += effect_adventure_levels
        else:
            items_to_create = zen_areas.copy()
            items_to_create += ['Metamorphosis Unlock']
            self.push_precollected(self.create_item(items_to_create.pop(self.random.randint(0, 5))))
            if self.options.include_effect:
                effect_items = effect_groups
                for value in self.options.excluded_modes.value:
                    if value not in effect_groups: continue
                    effect_items.remove(value) # Hi if you're seeing this through an error that means I failed and that I would like to explode as soon as I hear about it
                items_to_create += effect_items

        if not self.options.start_with_zone:
            items_to_create += ["Zone Unlock"]
        else:
            self.push_precollected(self.create_item("Zone Unlock"))

        #if self.options.is_minosanity.value:
        #    items_to_create += tetrimino_items

        pre_filled_items = len(items_to_create)
        empty_spaces = len(self.multiworld.get_unfilled_locations(self.player))
        if pre_filled_items > empty_spaces:
            raise OptionError(f"{self.player}, your Tetris Effect world contains too little locations for the items required. Consider enabling ranksanity or increasing the number of trick locations")



        self.multiworld.itempool += [self.create_item(item) for item in items_to_create]

        self.multiworld.itempool += [self.create_filler() for _ in range(empty_spaces - pre_filled_items)]

    def create_regions(self):
        regions.make_regions(self)
        regions.make_effect_regions(self)
        locations.create_locations(self)

    def set_rules(self):
        rules.create_zen_region_rules(self)

        if self.options.include_effect.value:
            rules.create_oasis_region_rules(self)

        if self.options.enable_ranksanity.value:
            rules.create_zen_area_ranksanity_rules(self)
        
        rules.apply_trick_location_rules(self)
        
        self.set_completion_rule(Has("Victory"))


    def fill_slot_data(self):
        datatable = self.options.as_dict("unlock_method", "include_effect", "excluded_modes", "death_link", "enable_ranksanity", "start_with_zone", "zone_locations_behaviour", "allow_tricks_on_effect")
        stages_to_clear = self.options.stage_clears_required_to_goal.value
        if not self.options.include_effect and stages_to_clear > 26: stages_to_clear = 26
        elif len(self.options.excluded_modes.value) + stages_to_clear > 43: stages_to_clear -= len(self.options.excluded_modes.value)
        datatable.update({"stages_required": stages_to_clear})
        datatable.update({"seed_name": self.multiworld.seed_name})
        return datatable
    


