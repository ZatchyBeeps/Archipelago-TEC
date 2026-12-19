from rule_builder.field_resolvers import FromOption
from worlds.AutoWorld import WebWorld, World
from Options import OptionError
from .options import TECGameOptions, tec_option_groups
from . import locations, regions, rules
from rule_builder.rules import Has

from .items import TECItem, item_table, itemlist, zen_levels, zen_areas, effect_adventure_levels, effect_classic_levels, effect_focus_levels, effect_relax_levels, effect_groups, traps, tetrimino_items, garbage

class TECWorldWeb(WebWorld):
    option_groups = tec_option_groups

class TECWorld(World):
    game = "Tetris Effect: Connected"
    options_dataclass = TECGameOptions
    options: TECGameOptions
    location_name_to_id = locations.get_location_table()
    item_name_to_id = item_table
    origin_region_name = "Menu"
    web = TECWorldWeb()

    def generate_early(self):
        if not self.options.include_effect.value and self.options.stage_clears_required_to_goal.value > 26:
            print("Player " + self.player_name + " has too many stage goals than there are available. Reducing to 26...") 
            self.options.stage_clears_required_to_goal.value = 26
        elif len(self.options.excluded_modes.value) + self.options.stage_clears_required_to_goal.value > 43:
            print("Player " + self.player_name + " has too many stage goals than there are available due to exlusions. Adjusting...") 
            self.options.stage_clears_required_to_goal.value -= len(self.options.excluded_modes.value)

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
            items_to_create = zen_areas
            self.push_precollected(self.create_item(items_to_create.pop(self.random.randint(0, 5))))
            if self.options.include_effect:
                effect_items = effect_groups
                for value in self.options.excluded_modes.value:
                    if value not in effect_groups: continue
                    effect_items.remove(value) # This will need some kind of validation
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
        locations.create_locations(self)

    def set_rules(self):
        #rules.create_rules(self)
        rules.create_zen_region_rules(self)

        if self.options.include_effect.value:
            rules.create_oasis_region_rules(self)

        if self.options.enable_ranksanity.value:
            rules.create_zen_area_ranksanity_rules(self)
        
        rules.apply_trick_location_rules(self)
        
        self.set_rule(self.get_entrance("Metamorphosis Stage Access"), Has("Metamorphosis Unlock") & Has("Stage Cleared", FromOption(options.GoalLevelRequiremnt)))
        #completion_rule = Has("Victory")# & Has("Metamorphosis Unlock")
        self.set_completion_rule(Has("Victory"))


    def fill_slot_data(self):
        datatable = self.options.as_dict("unlock_method", "include_effect", "excluded_modes", "death_link", "enable_ranksanity", "start_with_zone", "zone_locations_behaviour", "allow_tricks_on_effect")
        stages_to_clear = self.options.stage_clears_required_to_goal.value
        if not self.options.include_effect and stages_to_clear > 26: stages_to_clear = 26
        elif len(self.options.excluded_modes.value) + stages_to_clear > 43: stages_to_clear -= len(self.options.excluded_modes.value)
        datatable.update({"stages_required": stages_to_clear})
        datatable.update({"seed_name": self.multiworld.seed_name})
        return datatable
