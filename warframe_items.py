#!/usr/bin/env python3

# Read warframe-items/data/json/All.json, extracting the data I need.

import builtins
try:
    builtins.profile
except AttributeError:
    builtins.profile = lambda fn: fn

from pprint import pprint
import json
import operator
from collections import defaultdict

import sys
from pprint import PrettyPrinter

from singleton import singleton

class NoStringWrappingPrettyPrinter(PrettyPrinter):
    def _format(self, object, *args):
        if isinstance(object, str):
            width = self._width
            self._width = sys.maxsize
            try:
                super()._format(object, *args)
            finally:
                self._width = width
        else:
            super()._format(object, *args)

pprint = NoStringWrappingPrettyPrinter(width=10).pprint

DROP_CLASSES = {200: "Rare",
                1100: "Uncommon",
                2533: "Common"}

BLUEPRINT_CATEGORY = {'Secondary': 'weapon',
                      'Melee': 'weapon',
                      'Primary': 'weapon',
                      'Sentinels': 'sentinel',
                      'Arch-Gun': 'weapon',
                      'Archwing': 'archwing',
                      'Warframes': 'warframe'}

_relics = None
@singleton
class Relics:
    def __getitem__(self, key):
        # print("Relics.__getitem__(%r)" % key)
        if key not in _relics:
            print(">>>><<<<>>>><<<<>>>><<<<>>>><<<<>>>><<<<")
            pprint(_relics)
        return _relics[key]

    def __contains__(self, key):
        # print("Relics.__contains__(%r)" % key)
        return key in _relics


    def find_drops(self, item, with_rarity=False):
        # Find all relics that can drop this
        for relic_name, drops in _relics.items():
            for drop_rarity, dropped_items in drops.items():
                if item in dropped_items:
                    if with_rarity:
                        yield relic_name, drop_rarity
                    else:
                        yield relic_name

_blueprints = None
@singleton
class Blueprints:
    def __getitem__(self, key):
        # print("Blueprints.__getitem__(%r)" % key)
        if key not in _blueprints:
            print(">>>><<<<>>>><<<<>>>><<<<>>>><<<<>>>><<<<")
            pprint(_blueprints)
        return _blueprints[key]

    def __contains__(self, key):
        # print("Blueprints.__contains__(%r)" % key)
        return key in _blueprints

    def keys(self):
        return _blueprints.keys()

def _analyze():
    global _relics
    global _blueprints
    with open("warframe-items/data/json/All.json") as stream:
        all_json = json.load(stream)
    # Compare all the items' keys, maybe some keys are shared by all
    # items?
    all_keys = None
    for item in all_json:
        keys = set(item.keys())
        if all_keys is None:
            all_keys = keys
        else:
            all_keys = all_keys & keys
        #print(all_keys)
    all_keys = sorted(all_keys)
    getter = operator.itemgetter(*all_keys)

    _relics = dict()
    _blueprints = dict()

    # We read only Primes.

    # omegaAttenuation is the numeric value of the Riven "Disposition".
    categories = set()
    all_tags = set()
    for item in all_json:
        category = item['category']
        categories.add(category)
        #sliced_item = dict(zip(all_keys, getter(item)))
        name = item['name']

        if 'Prime' in name:

            if category in ('Glyphs', 'Sigils', 'Skins', 'Node', 'Mods'):
                continue

            if category == "Misc" and " Theme" in name:
                # print("SKIP", name)
                continue

            if category == "Misc" and " Scene" in name:
                print("SKIP", name)
                continue

            if name in [
                    'Artemis Bow Prime', # Ivara Prime's exalted weapon
                    'Deconstructor Prime', # Automatically acquired by getting Helios Prime
                    'Deth Machine Rifle Prime', # Auto via Dethcube Prime
                    'Dex Pixia Prime', # Titania Prime's exalted
                    'Diwata Prime', # Titania Prime again
                    'Exalted Prime Blade', #Excalibur Prime's Exalted Blade
                    'Excalibur Prime', # "Founders" exclusive
                    'Garuda Prime Talons', # Garuda Prime's exalted weapon
                    'Iron Staff Prime', # Wukong Prime's exalted
                    'Lato Prime', # "Founders" exclusive
                    'Landslide Fists Prime', # Atlas Prime's exalted weapon, added March 2025
                    'Prime Laser Rifle', # Auto via Wyrm Prime
                    'Regulators Prime', # Mesa Prime's exalted
                    'Skana Prime', # Third "Founders" exclusive item
                    'Sweeper Prime', # Auto via Carrier Prime
                    'Valkyr Prime Talons', # Valkyr Prime's exalted
                    'Distilling Extractor Prime', # Only from some Prime Packs
                    'Titan Extractor Prime', # Only from some Prime Packs
                    'Venari Prime', # Khora's familiar, Venari
                    'Desert Wind Prime', # Baruuk's exalted
                    'Balefire Charger Prime', # Hildryn's exalted
                    'Burst Laser Prime', # Auto via Shade Prime
                    'Shadow Claws Prime', # Sevagoth's Prime
                    'Verglas Prime', # Auto via Nautilus Prime
                    'Shadow Clones Prime', # Ash's exalted weapon
                    'Shattered Lash Prime', # Gara's exalted
                    'Whipclaw Prime', # Kohra's exalted

                    'Gotva Prime', # From Baro Ki'Teer

            ]:
                continue


            if 'components' not in item:
                print("MISSING COMPONENTS FOR", name)
                pprint(item)
                raise FUCKINGHELL
                break
            if item["category"] == "Misc":
                raise Exception(f"HELL: {item['name']}")
            components = {}
            for component in item['components']:
                component_name, component_count = component['name'], component['itemCount']
                # Skip these, because they don't have blueprints and
                # thus don't drop from relics.  But I want to handle
                # those too now!
                if component_name in ['Orokin Cell', 'Nitain Extract']:
                    continue
                if component_name in components:
                    assert component_count == 1
                    components[component_name] += 1
                else:
                    components[component_name] = component_count

                # FIXME: needs to work for non-Primes.  Simple: add a fork for relic source and non-relic source
                for drop in component['drops']:
                    location = drop['location']
                    assert ' Relic (' in location or location.endswith(' Relic'), drop
                    #pprint(drop)
                    if not location.endswith(' Relic'):
                        continue
                    # Base unrefined relic is the drop
                    relic_name = location[:-6]
                    _relics[relic_name] = _relics.get(relic_name, {})
                    assert ' Prime ' in drop['type'], drop
                    drop_class = DROP_CLASSES[int(drop['chance']*10000)]
                    _relics[relic_name][drop_class] = _relics[relic_name].get(drop_class, set())
                    _relics[relic_name][drop_class].add(drop['type'].replace(' Prime ', ' '))
            if category == "Warframes":
                assert components == dict(Blueprint=1, Chassis=1, Systems=1, Neuroptics=1), (components, name, item)
            if "tags" in item:
                tags = set(x.lower() for x in item["tags"])
                all_tags |= tags
            else:
                tags = set()
            assert name.endswith( ' Prime'), name
            name = name[:-6]
            _blueprints[name] = _blueprints.get(name, {})
            _blueprints[name]['components'] = components
            _blueprints[name]['vaulted'] = False  if "never vaulted" in tags else item.get('vaulted', False)
            _blueprints[name]["tags"] = tags
            try:
                _blueprints[name]['category'] = BLUEPRINT_CATEGORY[category]
            except:
                print(name)
                raise
    # pprint(_blueprints)
    # print(categories)

    for relic_name, drops in _relics.items():
        for drop_class, drop_set in drops.items():
            drops[drop_class] = sorted(drop_set)

    # category=='Relics' are top-level items that have a list 'drops'
    # of drop locations/enemies.  They don't give possible contents.
    # Those are collated from the items dropped by relics.

_analyze()

def main():
    relics = Relics()
    blueprints = Blueprints()

if __name__ == "__main__":
    main()
