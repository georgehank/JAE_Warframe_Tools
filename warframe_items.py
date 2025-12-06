#!/usr/bin/env python3

# Read warframe-items/data/json/All.json, extracting the data I need.

import builtins
try:
    builtins.profile
except AttributeError:
    builtins.profile = lambda fn: fn

import re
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
                      'Pets': 'pet',
                      'Arch-Gun': 'weapon',
                      'Arch-Melee': 'weapon',
                      'Archwing': 'archwing',
                      'Warframes': 'warframe'}

MOBS = [
    'Corrupted Crewman',
    'Demolisher Boiler',
    'Demolisher Charger',
    'Demolisher Juggernaut',
    'Demolisher Thrasher',
    'Aurax Atloc Raknoid',
    'Narmer Raknoid',
    'Drekar Trooper',
    "Shik Tal",  # One of the Grustrag Three
    "Vem Tabook",  # One of the Grustrag Three
    "Leekter",  # One of the Grustrag Three
    "Shadow Stalker",
    "Protector Stalker",
    'Captain Vor',
    'Janus Captain Vor',
    "Hunhow",
    "Stalker",
    "Zanuka Hunter",
    "Arid Heavy Gunner",
    'Corrupted Warden',
    'Frontier Heavy Gunner',
    'Garv',
    'Grineer Warden',
    'Heavy Gunner',
    'Narmer Gunner Warden',
    'Narmer Heavy Gunner',
    'Void Fissure Corrupted Enemy',
    'Exploiter Orb',
    'Razorback',
    'Kela De Thaym',
    'Tusk Thumper Doma',
    'Narmer Thumper Doma',
    'Tusk Thumper Bull',
    'Narmer Thumper Bull',
    'Kuva Guardian',
    'Kuva Jester',
    'Zealoid Prelate',
    "Kuva Lich Agor Rok",
    "Blite Captain",
    'Glacik Commander',
    'Lektro Commander',
    'Pyr Captain',
    'Ghoul Auger Alpha',
    'Symbilyst',
    'Jackal',
    'Ghoul Rictus Alpha',
    'Ghoul Auger',
    'Ghoul Devourer',
    'Ghoul Auger Alpha',
    'Ghoul Expired',
    'Ghoul Rictus',
    'Ghoul Rictus Alpha',
    'Wolf Of Saturn Six',
    'Deimos/Cambion Drift (Level 15 - 25 Cambion Drift Bounty), Rotation A',
    'Deimos/Cambion Drift (Level 15 - 25 Cambion Drift Bounty), Rotation B',
    'Deimos/Cambion Drift (Level 15 - 25 Cambion Drift Bounty), Rotation C',
    'Deimos/Cambion Drift (Level 30 - 40 Cambion Drift Bounty), Rotation A',
    'Deimos/Cambion Drift (Level 30 - 40 Cambion Drift Bounty), Rotation B',
]

MISSIONS = [
    'Jupiter/Themisto (Assassination)',
    'Pluto/Hades (Assassination)',
    'Lua/Yuvarium (Survival), Rotation B',
    'Lua/Circulus (Survival), Rotation B',
    'Lua/Yuvarium (Survival), Rotation A',
    'Lua/Circulus (Survival), Rotation A',
    'Mars/Syrtis (Exterminate)',
    'Mercury/Caduceus (Exterminate)',
    'Venus/Montes (Exterminate)',
    'Kuva Fortress/Dakata (Caches), Rotation A',
    'Kuva Fortress/Dakata (Caches), Rotation B',
    'Kuva Fortress/Dakata (Caches), Rotation C',
    'Sanctuary Onslaught, Rotation A',
    'Sanctuary Onslaught, Rotation B',
    'Sanctuary Onslaught, Rotation C',
    'Ceres/Hapke (Spy), Rotation A',
    'Ceres/Hapke (Spy), Rotation B',
    'Ceres/Hapke (Spy), Rotation C',
    'Earth/Cambria (Spy), Rotation A',
    'Earth/Cambria (Spy), Rotation B',
    'Earth/Cambria (Spy), Rotation C',
    'Mars/Arval (Spy), Rotation A',
    'Mars/Arval (Spy), Rotation B',
    'Mars/Arval (Spy), Rotation C',
    'Mercury/Suisei (Spy), Rotation A',
    'Mercury/Suisei (Spy), Rotation B',
    'Mercury/Suisei (Spy), Rotation C',
    'Phobos/Grildrig (Spy), Rotation A',
    'Phobos/Grildrig (Spy), Rotation B',
    'Phobos/Grildrig (Spy), Rotation C',
    'Phobos/Shklovsky (Spy), Rotation A',
    'Phobos/Shklovsky (Spy), Rotation B',
    'Phobos/Shklovsky (Spy), Rotation C',
    'Venus/Unda (Spy), Rotation A',
    'Venus/Unda (Spy), Rotation B',
    'Venus/Unda (Spy), Rotation C',
    'Venus/Vesper (Spy), Rotation A',
    'Venus/Vesper (Spy), Rotation B',
    'Venus/Vesper (Spy), Rotation C',
    'Venus/Orvin-Haarc (Skirmish), Rotation A',
    'Venus/Orvin-Haarc (Skirmish), Rotation B',
    'Venus/Orvin-Haarc (Skirmish), Rotation C',
    'Pluto/Peregrine Axis (Skirmish), Rotation A',
    'Pluto/Peregrine Axis (Skirmish), Rotation B',
    'Pluto/Peregrine Axis (Skirmish), Rotation C',
    'Saturn/Dione (Spy), Rotation A',
    'Saturn/Dione (Spy), Rotation B',
    'Saturn/Dione (Spy), Rotation C',
    'Saturn/Aegaeon (Spy), Rotation A',
    'Saturn/Aegaeon (Spy), Rotation B',
    'Saturn/Aegaeon (Spy), Rotation C',
    'Jupiter/Amalthea (Spy), Rotation A',
    'Jupiter/Amalthea (Spy), Rotation B',
    'Jupiter/Amalthea (Spy), Rotation C',
    'Europa/Valac (Spy), Rotation A',
    'Europa/Valac (Spy), Rotation B',
    'Europa/Valac (Spy), Rotation C',
    'Ceres/Bode (Spy), Rotation A',
    'Ceres/Bode (Spy), Rotation B',
    'Ceres/Bode (Spy), Rotation C',
    'Neptune/Brom Cluster (Skirmish), Rotation A',
    'Neptune/Brom Cluster (Skirmish), Rotation B',
    'Neptune/Brom Cluster (Skirmish), Rotation C',
    'Lua/Pavlov (Spy), Rotation A',
    'Lua/Pavlov (Spy), Rotation B',
    'Lua/Pavlov (Spy), Rotation C',
    'Pluto/Oceanum (Spy), Rotation A',
    'Pluto/Oceanum (Spy), Rotation B',
    'Pluto/Oceanum (Spy), Rotation C',
    'Neptune/Nereid (Spy), Rotation A',
    'Neptune/Nereid (Spy), Rotation B',
    'Neptune/Nereid (Spy), Rotation C',
    'Eris/Cyath (Spy), Rotation A',
    'Eris/Cyath (Spy), Rotation B',
    'Eris/Cyath (Spy), Rotation C',
    'Eris/Gnathos (Spy), Rotation A',
    'Eris/Gnathos (Spy), Rotation B',
    'Eris/Gnathos (Spy), Rotation C',
    'Uranus/Rosalind (Spy), Rotation A',
    'Uranus/Rosalind (Spy), Rotation B',
    'Uranus/Rosalind (Spy), Rotation C',
    'Veil/Sabmir Cloud (Skirmish), Rotation A',
    'Veil/Sabmir Cloud (Skirmish), Rotation B',
    'Veil/Sabmir Cloud (Skirmish), Rotation C',
    'Sedna/Kelpie (Spy), Rotation A',
    'Sedna/Kelpie (Spy), Rotation B',
    'Sedna/Kelpie (Spy), Rotation C',
    'Sedna/Tikoloshe (Spy), Rotation A',
    'Sedna/Tikoloshe (Spy), Rotation B',
    'Sedna/Tikoloshe (Spy), Rotation C',
    'Fomorian Sabotage',
    'Veil/Flexa (Caches), Rotation B',
    'Veil/Nsu Grid (Caches), Rotation B',
    'Veil/R-9 Cloud (Caches), Rotation B',
    'Veil/H-2 Cloud (Caches), Rotation B',
    'Lua/Pavlov (Spy), Rotation C',
    "Earth/Saya's Visions (Shrine Defense)",
    "Pluto/Fenton's Field (Caches), Rotation B",
    "Pluto/Fenton's Field (Skirmish), Rotation A",
    "Pluto/Fenton's Field (Skirmish), Rotation C",
    "Void Storm (Earth)",
    "Void Storm (Saturn)",
    "Void Storm (Venus)",
    'Ceres/Exta (Assassination)',
    'Deimos/Armatus (Disruption), Rotation C',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation A',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation A',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation A',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation B',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation B',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation B',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation C',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation C',
    'Deimos/Cambion Drift (Level 40 - 50 Arcana Isolation Vault), Rotation C',
    'Deimos/Cambion Drift (Level 40 - 50 Isolation Vault), Rotation A',
    'Deimos/Cambion Drift (Level 40 - 50 Isolation Vault), Rotation B',
    'Deimos/Cambion Drift (Level 40 - 50 Isolation Vault), Rotation C',
    'Duviri Static Undercroft Portal (Steel Path)',
    'Duviri/Endless: Repeated Rewards (Hard)',
    'Duviri/Endless: Tier 1 (Hard)',
    'Duviri/Endless: Tier 3 (Hard)',
    'Duviri/Endless: Tier 4 (Hard)',
    'Duviri/Endless: Tier 6 (Hard)',
    'Duviri/Endless: Tier 6 (Normal)',
    'Duviri/Endless: Tier 6 (Normal)',
    'Duviri/Endless: Tier 7 (Hard)',
    'Earth/Cetus (Level 10 - 30 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 10 - 30 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 10 - 30 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 100 - 100 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 100 - 100 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 100 - 100 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 100 - 100 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 100 - 100 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 100 - 100 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 20 - 40 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 20 - 40 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 20 - 40 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 40 - 60 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 40 - 60 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 40 - 60 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 40 - 60 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 40 - 60 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 40 - 60 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 5 - 15 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 5 - 15 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 5 - 15 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 50 - 70 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 50 - 70 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 50 - 70 Cetus Bounty), Rotation C',
    'Elite Sanctuary Onslaught, Rotation A',
    'Elite Sanctuary Onslaught, Rotation B',
    'Elite Sanctuary Onslaught, Rotation C',
    'Höllvania (Level  55 - 60 WF1999 Bounty), Rotation C',
    'Höllvania (Level  65 - 70 WF1999 Bounty), Rotation C',
    'Höllvania (Level  75 - 80 WF1999 Bounty), Rotation C',
    'Jordas Golem Assassinate, Rotation C',
    'Kuva Fortress/Pago (Spy), Rotation A',
    'Kuva Fortress/Taveuni (Survival), Rotation C',
    'Mars/Tyana Pass (Defense), Rotation A',
    'Mars/Tyana Pass (Defense), Rotation B',
    'Mars/Tyana Pass (Defense), Rotation C',
    'Mars/War (Assassination)',
    'Neptune/Arva Vector (Skirmish), Rotation A',
    'Neptune/Enkidu Ice Drifts (Skirmish), Rotation A',
    'Neptune/Enkidu Ice Drifts (Skirmish), Rotation C',
    'Neptune/Nu-Gua Mines (Skirmish)',
    'Neptune/Sovereign Grasp (Skirmish)',
    'Neptune/Yursa (Defection), Rotation B',
    'Neptune/Yursa (Defection), Rotation C',
    'Nokko: Corporate Restructuring (Steel Path), Rotation B',
    'Nokko: Corporate Restructuring (Steel Path), Rotation C',
    'Nokko: Corporate Restructuring Rewards, Rotation B',
    'Nokko: Corporate Restructuring Rewards, Rotation C',
    'Nokko: Critter Liberation Rewards (Steel Path), Rotation B',
    'Nokko: Critter Liberation Rewards (Steel Path), Rotation C',
    'Nokko: Critter Liberation Rewards, Rotation B',
    'Nokko: Critter Liberation Rewards, Rotation C',
    'Nokko: Weed The Gardens Rewards (Steel Path), Rotation B',
    'Nokko: Weed The Gardens Rewards (Steel Path), Rotation C',
    'Nokko: Weed The Gardens Rewards, Rotation B',
    'Nokko: Weed The Gardens Rewards, Rotation C',
    'Operation: Orphix Venom, Rotation A', # NOT IN GAME ANYMORE
    'Operation: Orphix Venom, Rotation B', # NOT IN GAME ANYMORE
    'Operation: Orphix Venom, Rotation C', # NOT IN GAME ANYMORE
    'Phobos/Memphis (Defection), Rotation B',
    'Phobos/Memphis (Defection), Rotation C',
    'Pluto/Khufu Envoy (Caches), Rotation B',
    'Pluto/Obol Crossing (Caches), Rotation B',
    'Pluto/Obol Crossing (Skirmish), Rotation A',
    'Pluto/Peregrine Axis (Caches), Rotation B',
    'Pluto/Profit Margin (Caches), Rotation B',
    'Pluto/Profit Margin (Skirmish)',
    'Pluto/Seven Sirens (Caches), Rotation B',
    'Pluto/Seven Sirens (Skirmish)',
    'Saturn/Caracol (Defection), Rotation B',
    'Saturn/Caracol (Defection), Rotation C',
    'Saturn/Tethys (Assassination)',
    'Saturn/Variant Team Annihilation (Conclave), Rotation C',
    'Sedna/Kappa (Disruption), Rotation C',
    'Uranus/Brutus (Ascension)',
    'Uranus/Titania (Assassination)',
    'Veil/Arc Silver (Caches), Rotation B',
    'Veil/Calabash (Caches), Rotation B',
    'Veil/Erato (Caches), Rotation B',
    'Veil/Lu-Yan (Caches), Rotation B',
    'Veil/Lu-Yan (Skirmish), Rotation C',
    'Veil/Numina (Caches), Rotation B',
    'Veil/Sabmir Cloud (Caches), Rotation B',
    'Venus/Beacon Shield Ring (Caches), Rotation B',
    'Venus/Beacon Shield Ring (Skirmish)',
    'Venus/Bifrost Echo (Caches), Rotation B',
    'Venus/Bifrost Echo (Skirmish)',
    'Venus/Falling Glory (Caches), Rotation B',
    'Venus/Falling Glory (Skirmish), Rotation A',
    'Venus/Luckless Expanse (Caches), Rotation B',
    'Venus/Luckless Expanse (Skirmish), Rotation A',
    'Venus/Luckless Expanse (Skirmish), Rotation C',
    'Venus/Orb Vallis (Level 10 - 30 Orb Vallis Bounty), Rotation A',
    'Venus/Orb Vallis (Level 10 - 30 Orb Vallis Bounty), Rotation A',
    'Venus/Orb Vallis (Level 10 - 30 Orb Vallis Bounty), Rotation B',
    'Venus/Orb Vallis (Level 10 - 30 Orb Vallis Bounty), Rotation B',
    'Venus/Orb Vallis (Level 10 - 30 Orb Vallis Bounty), Rotation C',
    'Venus/Orb Vallis (Level 10 - 30 Orb Vallis Bounty), Rotation C',
    'Venus/Orb Vallis (Level 20 - 40 Orb Vallis Bounty), Rotation A',
    'Venus/Orb Vallis (Level 20 - 40 Orb Vallis Bounty), Rotation A',
    'Venus/Orb Vallis (Level 20 - 40 Orb Vallis Bounty), Rotation B',
    'Venus/Orb Vallis (Level 20 - 40 Orb Vallis Bounty), Rotation B',
    'Venus/Orb Vallis (Level 20 - 40 Orb Vallis Bounty), Rotation C',
    'Venus/Orb Vallis (Level 20 - 40 Orb Vallis Bounty), Rotation C',
    'Venus/Orb Vallis (Level 5 - 15 Orb Vallis Bounty), Rotation A',
    'Venus/Orb Vallis (Level 5 - 15 Orb Vallis Bounty), Rotation B',
    'Venus/Orb Vallis (Level 5 - 15 Orb Vallis Bounty), Rotation C',
    'Venus/Orb Vallis (Level 50 - 70 Orb Vallis Bounty), Rotation A',
    'Venus/Orb Vallis (Level 50 - 70 Orb Vallis Bounty), Rotation B',
    'Venus/Orb Vallis (Level 50 - 70 Orb Vallis Bounty), Rotation C',
    'Venus/Orvin-Haarc (Caches), Rotation B',
    'Venus/Vesper Strait (Caches), Rotation B',
    'Zariman Ten Zero (Level  110 - 115 Zariman Bounty), Rotation C',
    'Zariman Ten Zero (Level  50 - 55 Zariman Bounty), Rotation C',
    'Zariman Ten Zero (Level  60 - 65 Zariman Bounty), Rotation C',
    'Zariman Ten Zero (Level  70 - 75 Zariman Bounty), Rotation C',
    'Zariman Ten Zero (Level  90 - 95 Zariman Bounty), Rotation C',
    'Zariman/Everview Arc (Void Flood), Rotation C',
    'Zariman/Tuvul Commons (Void Cascade), Rotation C',
    'Zariman/Oro Works (Void Armageddon), Rotation C',
    'Vay Hek Frequency Triangulator, Rotation C', # NOT IN GAME ANYMORE
    'Earth/Oro (Assassination)',
    'Neptune/Psamathe (Assassination)',
    'Phobos/Iliad (Assassination)',
    'Deimos/Munio (Defense), Rotation A',
    'Deimos/Munio (Defense), Rotation B',
    'Deimos/Munio (Defense), Rotation C',
    'Deimos/Cambire (Alchemy), Rotation B',
    'Deimos/Persto (Survival), Rotation C',
    "Deimos/Albrecht's Laboratories (Level  65 - 70 Entrati Lab Bounty), Rotation C",
    "Deimos/Albrecht's Laboratories (Level  75 - 80 Entrati Lab Bounty), Rotation C",
    "Deimos/Albrecht's Laboratories (Level  115 - 120 Entrati Lab Bounty), Rotation C",
    "Deimos/Albrecht's Laboratories (Level  55 - 60 Entrati Lab Bounty), Rotation C",
    "Deimos/Albrecht's Laboratories (Level  95 - 100 Entrati Lab Bounty), Rotation C",
    'Deimos/Cambire (Alchemy), Rotation C',
    'Deimos/Persto (Survival), Rotation B',
    'Mutalist Alad V Assassinate, Rotation C',
    'Neptune/Arva Vector (Skirmish), Rotation C',
    'Neptune/Arva Vector (Skirmish), Rotation B',
    'Neptune/Arva Vector (Caches), Rotation B',
    'Neptune/Brom Cluster (Caches), Rotation B',
    'Neptune/Enkidu Ice Drifts (Caches), Rotation B',
    "Neptune/Mammon's Prospect (Caches), Rotation B",
    'Neptune/Nu-Gua Mines (Caches), Rotation B',
    'Neptune/Sovereign Grasp (Caches), Rotation B',
    'Deimos/Magnacidium (Assassination)',
    'Orokin Derelict Assassinate, Rotation C',
    'Eris/Oestrus (Infested Salvage), Rotation C',
    'Europa/Naamah (Assassination)',
    'Phorid Assassination',
    "Saturn/Kasio's Rest (Caches)",
    'Saturn/Lupal Pass (Caches)',
    'Saturn/Mordo Cluster (Caches)',
    'Saturn/Nodo Gap (Caches)',
    'Saturn/Vand Cluster (Caches)',
    'Earth/Bendar Cluster (Caches)',
    'Earth/Iota Temple (Caches)',
    "Earth/Korm's Belt (Caches)",
    'Earth/Ogal Cluster (Caches)',
    'Earth/Sover Strait (Caches)',
    'Orokin Storage Container',
    'Deimos/Terrorem (Survival), Rotation C',
    'Lua/Plato (Caches), Rotation A',
    'Deimos/Armatus (Disruption), Rotation B',
    'Duviri Murmur Invasion Rewards (Steel Path), Rotation A',
    'Duviri Murmur Invasion Rewards, Rotation A',
    'Extended Granum Void, Rotation C',
    'Granum Void, Rotation C',
    'Nightmare Granum Void, Rotation C',
    'Earth/Cetus (Level 40 - 50 Ghoul Bounty), Rotation A',
    'Deimos/Cambion Drift (Level 100 - 100 Cambion Drift Bounty), Rotation A',
    'Deimos/Cambion Drift (Level 40 - 60 Cambion Drift Bounty), Rotation A',
    'Höllvania/Legacyte Harvest (Legacyte Harvest), Rotation A',
    'Höllvania/Legacyte Harvest (Legacyte Harvest), Rotation B',
    'Höllvania/Hell-Scrub: Scaldra (Survival), Rotation A',
    'Höllvania/Legacyte Harvest (Legacyte Harvest), Rotation C',
    'Höllvania/Hell-Scrub: Techrot (Survival), Rotation B',
    'Höllvania/Hell-Scrub: Scaldra (Survival), Rotation C',
    'Höllvania/Hell-Scrub: Techrot (Survival), Rotation C',
    'Höllvania (Level  95 - 100 WF1999 Bounty), Rotation C',
    'Höllvania/Legacyte Harvest (Legacyte Harvest), Rotation A',
    'Höllvania/Legacyte Harvest (Legacyte Harvest), Rotation B',
    'Höllvania/Hell-Scrub: Techrot (Survival), Rotation A',
    'Höllvania/Legacyte Harvest (Legacyte Harvest), Rotation C',
    'Höllvania/Hell-Scrub: Scaldra (Survival), Rotation B',
    'Höllvania/Hell-Scrub: Scaldra (Survival), Rotation C',
    'Höllvania/Hell-Scrub: Techrot (Survival), Rotation C',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation C',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 15 - 25 Plague Star), Rotation A',
    'Earth/Cetus (Level 15 - 25 Plague Star), Rotation A',
    'Earth/Cetus (Level 15 - 25 Plague Star), Rotation A',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation A',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation B',
    'Earth/Cetus (Level 30 - 50 Cetus Bounty), Rotation C',
    'Venus/Fossa (Assassination)',
    'Höllvania/Solstice Square (Defense), Rotation A',
    'Höllvania/Solstice Square (Defense), Rotation B',
    'Höllvania/Solstice Square (Defense), Rotation C',
    'Sedna/Merrow (Assassination)',
    'Mercury/Tolstoj (Assassination)',
    'Void Storm (Neptune)',
    'Void Storm (Pluto)',
    'Void Storm (Veil Proxima)',
    'Deimos/Cambion Drift (Level 50 - 60 Arcana Isolation Vault), Rotation A',
    'Deimos/Cambion Drift (Level 50 - 60 Isolation Vault), Rotation A',
    'Deimos/Cambion Drift (Level 50 - 60 Arcana Isolation Vault), Rotation B',
    'Deimos/Cambion Drift (Level 50 - 60 Isolation Vault), Rotation B',
    'Deimos/Cambion Drift (Level 50 - 60 Arcana Isolation Vault), Rotation C',
    'Deimos/Cambion Drift (Level 50 - 60 Isolation Vault), Rotation C',
    'Earth/Cetus (Level 15 - 25 Ghoul Bounty), Rotation A',
    'Galleon Of Ghouls, Rotation C',
    'Galleon Of Ghouls, Rotation C',
    'Höllvania (Level  85 - 90 WF1999 Bounty), Rotation C',
    'Lua/Yuvarium (Survival), Rotation C',
    'Lua/Circulus (Survival), Rotation C',
    'Jupiter/The Ropalolyst (Assassination)',
    "The Deadlock Protocol",
]

SYNDICATES = ["Kahl's Garrison",
              "Cephalon Suda",
              "NecraLoid",
              "Ostron",
              "Solaris United",
              "Vox Solaris",
              "Arbiters of Hexis",
              "The Perrin Sequence",
              "New Loka",
              "Entrati",
              "Steel Meridian",
              "Red Veil",
              'The Holdfasts',
              "Conclave",  # Only kinda a syndicate, and not
                           # interested anyway :D
              "Cephalon Simaris", # Not at all a syndicate, since you
                                  # can't really get standing
              "Operational Supply", # Also not a syndicate, just the
                                    # name of Nakak in Cetus during
                                    # Operation: Plague Star
]

VENDORS = ["Cephalon Simaris"]

SYNDICATE_STANDINGS = {
    "New Loka": ["Benevolent",],
    "Steel Meridian": ["Defender",],
    "Entrati": ["Stranger",],
}
SYNDICATE_VENDORS = {
    "Kahl's Garrison": ["Chipper",],
    "Entrati": ["Daughter"],
}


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
    for index, item in enumerate(all_json):
        category = item['category']
        productCategory = item.get("productCategory", None)
        categories.add(category)
        #sliced_item = dict(zip(all_keys, getter(item)))
        name = item['name']


        if name in [
                'Artemis Bow Prime', # Ivara Prime's exalted weapon
                'Deth Machine Rifle Prime', # Auto via Dethcube Prime
                'Dex Pixia Prime', # Titania Prime's exalted
                'Diwata Prime', # Titania Prime again
                'Exalted Prime Blade', #Excalibur Prime's Exalted Blade
                'Excalibur Prime', # "Founders" exclusive
                'Garuda Prime Talons', # Garuda Prime's exalted weapon
                'Iron Staff Prime', # Wukong Prime's exalted
                'Lato Prime', # "Founders" exclusive
                'Landslide Fists Prime', # Atlas Prime's exalted weapon, added March 2025
                'Regulators Prime', # Mesa Prime's exalted
                'Skana Prime', # Third "Founders" exclusive item
                'Valkyr Prime Talons', # Valkyr Prime's exalted
                'Distilling Extractor Prime', # Only from some Prime Packs
                'Titan Extractor Prime', # Only from some Prime Packs
                'Venari Prime', # Khora's familiar, Venari
                'Desert Wind Prime', # Baruuk's exalted
                'Balefire Charger Prime', # Hildryn's exalted
                'Shadow Claws Prime', # Sevagoth Prime's exalted
                'Shadow Clones Prime', # Ash's exalted weapon
                'Shattered Lash Prime', # Gara's exalted
                'Whipclaw Prime', # Kohra's exalted

                "Venari", # Khora's familiar, Venari

                # These are all from Baro Ki'Teer. No blueprints, all
                # come fully built.  Sadly, no hint about that source
                # in the JSON data

                'Gotva Prime',
                "Glaxion Vandal",
                "Halikar Wraith",
                "Machete Wraith",
                "Mara Detron",
                "Opticor Vandal", # Baro OR Thermia Fractures
                "Prova Vandal",
                "Quanta Vandal",
                "Supra Vandal",
                "Vastilok",
                "Vericres",
                "Viper Wraith",
                "Vulkar Wraith",
                "Zylok",

                "Grimoire", # Whispers In The Walls reward, fully built

                "Mausolon", # Automatically with first Necramech, cannot be bought

                "Helminth", # Not sure what to do with it

                "Nataruk", # You get that through The New War
                "Rumblejack", # ditto
                "Sirocco", # ditto, or through Duviri Paradox

                # Items bought from Market fully built
                "Aklato",
                "Lex",
                "Mk1-Bo",
                "Mk1-Braton",
                "Mk1-Furax",
                "Mk1-Furis",
                "Mk1-Kunai",
                "Mk1-Paris",
                "Mk1-Strun",
                "Sicarus",
                "Strun",


        ]:
            continue


        if name.startswith("Prisma "):
            # All weapons and the Prisma Shade are sold by Baro.  The rest is cosmetic.
            continue


        if name.split()[0] in ["Rakta", "Vaykor", "Telos", "Synoid", "Secura", "Sancti"]:
            # Syndicate-exclusive weapon variants, they come fully built
            continue


        if category == "Warframes":
            if productCategory not in  ["Suits", "MechSuits"]:
                print(f"{name}:{category}/{item['productCategory']}")
                raise HELL

        if category in ['Glyphs', 'Sigils', 'Skins', 'Node', 'Mods', 'Resources', 'Misc', 'Gear', 'Quests']:
            #if category not in ['Glyphs', 'Sigils', 'Skins', 'Misc']:
            #    if productCategory:
            #        print(f"SKIP {name} FROM {category}/{productCategory}")
            #    else:
            #        print(f"SKIP {name} FROM {category}")
            continue

        if name in ["Dex Dakra", "Dex Furis", "Dex Nikana", "Dex Sybaris"]:
            # Special mission rewards that never are constructed or even dropped anywhere else
            continue

        if name.startswith("Dex "):
            print(f"SKIP {name}")
            continue

        if category == "Fish":
            continue

        if category == "Pets" and productCategory == "KubrowPets":
            # print(f"SKIP {name} FROM {category}/{productCategory}")
            continue

        if category == "Primary" and productCategory == 'SentinelWeapons':
            # print(f"SKIP {name} BECAUSE SentinelWeapons/Primary")
            continue

        if category == "Railjack" and productCategory == 'CrewShipWeapons':
            continue

        if "type" in item and item["type"] == "Zaw Component":
            continue

        if name.endswith(" Prime"):
            assert item["isPrime"]


        if category == "Arcanes":
            # FIXME: Ignore arcanes for now
            continue

        if category == "Relics":
            continue

        if name.startswith("Coda ") or " Coda " in name:
            # Coda weapons are from Technocyte Coda, something like
            # Kuva Liches and Sisters of Parvos.  So, source is those
            # shitheads, and you get the fully constructed weapons, no
            # blueprints and no components.
            assert category in ["Primary", "Secondary", "Melee"]
            continue

        if name == "Aklato":
            # Sold from Market, so nothing to do here
            continue

        if 'components' not in item:
            pprint(item)
            raise Exception(f"MISSING COMPONENTS FOR {name}")

        components = {}
        for component in item['components']:
            component_name, component_count = component['name'], component['itemCount']
            if component_name in components:
                assert component_count == 1
                components[component_name] += 1
            else:
                components[component_name] = component_count

            # FIXME: needs to work for non-Primes.  Simple: add a fork for relic source and non-relic source
            for drop in component['drops']:
                location = drop['location']
                if ' Relic (' in location or location.endswith(' Relic'):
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
                else:
                    if location.startswith("The Xoris"):
                        assert location[-10:-2] == "Rotation", location
                        location = "The Deadlock Protocol"
                    if location in MOBS:
                        # These are drops from mobs with a drop chance
                        # These are drops with a drop chance
                        continue
                    if location in MISSIONS:
                        # These are drops from missions with a drop chance
                        continue

                    if location in VENDORS:
                        continue



                    match = re.match(r"(?P<syndicate>[a-zA-Z' ]+)( \((?P<vendor>[a-zA-Z ]+)\))?, (?P<standing>[a-zA-Z ]+)", location)


                    if match:
                        syndicate, vendor, standing = match.group("syndicate", "vendor", "standing")

                        # print(f"{syndicate=} {vendor=} {standing=}")

                        if syndicate in SYNDICATES:

                            continue
                    pprint(component)
                    raise Exception(f"DROP LOCATION {location!r} NOT HANDLED")
        if category == "Warframes" and productCategory == "Suits":
            if item["isPrime"]:
                #if components != dict(Blueprint=1, Chassis=1, Systems=1, Neuroptics=1):
                if not(set(components.keys()) >= {"Blueprint", "Chassis", "Systems", "Neuroptics"}):
                    print(f"{name=}")
                    pprint(f"{components=}")
                    pprint(f"{set(components.keys())=}")
                    pprint(item)
                    raise Exception("COMPONENTS ARENT'T MAIN/CHASSIS/SYSTEMS/NEUROPTICS")

        if "tags" in item:
            tags = set(x.lower() for x in item["tags"])
            all_tags |= tags
        else:
            tags = set()
        _blueprints[name] = _blueprints.get(name, {})
        _blueprints[name]['components'] = components
        _blueprints[name]['vaulted'] = False  if "never vaulted" in tags else item.get('vaulted', False)
        _blueprints[name]["tags"] = tags
        try:
            _blueprints[name]['category'] = BLUEPRINT_CATEGORY[category]
        except:
            print(name)
            pprint(item)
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
