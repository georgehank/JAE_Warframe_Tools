#!/usr/bin/env python3

# Read $ACCOUNT.Primes, check all the relics agains the stuff the
# account had (prime warframes /parts, prime weapons /part) and create
# $ACCOUNT.$ERA.OK with all the relics where the account has all the
# Uncommon and Rare parts of already (so it's "safe" to run those
# relics without refining)

import builtins
try:
    builtins.profile
except AttributeError:
    builtins.profile = lambda fn: fn

import os

from copy import deepcopy
from pprint import pprint

from argparse import ArgumentParser

from collections import defaultdict
from itertools import zip_longest

from warframe_items import Relics, Blueprints
from readprimes import read_records

@profile
def determine_safe(filename):
    records = read_records(filename)
    relics = Relics()
    blueprints = Blueprints()
    cand_relics = dict()

    account = filename.split(".")[0]

    for key, parts in records.items():
        blueprint = blueprints[key + " Prime"]
        if blueprint['category'] == 'weapon':
            for part, have in parts.items():
                if part == "DONE":
                    for part in blueprint['components']:
                        # Grab the relics that can drop these.
                        for relic, rarity in list(relics.find_drops(key+' '+part, with_rarity=True)):
                            if relic not in cand_relics:
                                cand_relics[relic] = deepcopy(relics[relic])
                            cand_relics[relic][rarity].remove(key+' '+part)

                else:
                    if part == "MAIN":
                        part = "Blueprint"
                    try:
                        have, need = have
                    except TypeError:
                        need = blueprint['components'][part]
                    remove = have >= need
                    # Grab the relics that can drop these.
                    for relic, rarity in list(relics.find_drops(key+' '+part, with_rarity=True)):
                        if remove:
                            if relic not in cand_relics:
                                cand_relics[relic] = deepcopy(relics[relic])
                            cand_relics[relic][rarity].remove(key+' '+part)
        else:
            for part in parts:
                if part == "DONE":
                    for part in blueprint['components']:
                        if part != 'Blueprint':
                            part = part + " Blueprint"
                        # Grab the relics that can drop these.
                        for relic, rarity in list(relics.find_drops(key+' '+part, with_rarity=True)):
                            if relic not in cand_relics:
                                cand_relics[relic] = deepcopy(relics[relic])
                            cand_relics[relic][rarity].remove(key+' '+part)
                else:
                    if part == "MAIN":
                        part = "Blueprint"
                    else:
                        if blueprint['category'] == "warframe":
                            part = part + " Blueprint"
                    # Grab the relics that can drop these.
                    for relic, rarity in list(relics.find_drops(key+' '+part, with_rarity=True)):
                        if relic not in cand_relics:
                            cand_relics[relic] = deepcopy(relics[relic])
                        cand_relics[relic][rarity].remove(key+' '+part)

    for relic_name, relic in cand_relics.items():
        try:
            if 'Rare' in relic and not relic['Rare']:
                del relic['Rare']
            if 'Uncommon' in relic and not relic['Uncommon']:
                del relic['Uncommon']
        except:
            print(relic_name)
            raise

    safe_relics = {}
    fully_mined_relics = {}
    for relic_name, relic in cand_relics.items():
        relic_era, relic_id = relic_name.split()
        relic_id_letter = relic_id[0]
        relic_id_number = int(relic_id[1:])
        if list(relic.keys()) == ['Common']:
            safe_relics[relic_era] = safe_relics.get(relic_era, {})
            safe_relics[relic_era][relic_id_letter] = safe_relics[relic_era].get(relic_id_letter, [])
            safe_relics[relic_era][relic_id_letter].append(relic_id_number)

            # Make list of supersafe relics, where I have *every* item.
            if not relic["Common"] and "Rare" not in relic and "Uncommon" not in relic:
                # All items removed, we have everything the relic can contain, so
                fully_mined_relics[relic_era] = fully_mined_relics.get(relic_era, [])
                fully_mined_relics[relic_era].append((relic_id_letter, relic_id_number))


    for relic_era in safe_relics:
        base_name = "%s.%s.OK" % (account, relic_era.upper())
        with open(base_name+".new", "w") as stream:

            # Write out the safe relics in a nice column format, one
            # column per letter.  I'm not *entirely* sure the below is
            # really better than the one in the multi-line string
            # under it, which was my first implementation.
            # zip_longest is nice, but… dense
            relic_id_letters = sorted(safe_relics[relic_era])
            for numbers in zip_longest(*(sorted(safe_relics[relic_era][letter]) for letter in relic_id_letters), fillvalue=None):
                stream.write(" ".join("%-3s" % (("%s%d" % (letter, number)) if number else "") for (letter, number) in zip(relic_id_letters, numbers)))
                stream.write("\n")

            """
            index = 0
            while "looping":
                start_of_line = True
                exhausted = True
                output_line = []
                # Write a line, going through all letters
                for relic_id_letter in sorted(safe_relics[relic_era]):
                    if index < len(safe_relics[relic_era][relic_id_letter]):
                        relic_id_number = sorted(safe_relics[relic_era][relic_id_letter])[index]
                        exhausted = False
                        output_item = "%s%d" % (relic_id_letter, relic_id_number)
                    else:
                        output_item = ""
                    output_line.append("%-3s" % output_item)
                stream.write(" ".join(output_line) + "\n")
                if exhausted:
                    break
                index += 1
            """

        try:
            os.remove(base_name+".bak")
        except FileNotFoundError:
            pass
        try:
            os.rename(base_name, base_name+'.bak')
        except FileNotFoundError:
            pass
        os.rename(base_name+'.new', base_name)

    """
    # FIXME: format this somewhat nicer
    for relic_era in ["Lith", "Meso", "Neo", "Axi"]:
        for id_letter, id_number in sorted(fully_mined_relics[relic_era]):
            print(f"{relic_era} {id_letter}{id_number}")
    """

@profile
def main():
    parser = ArgumentParser()
    parser.add_argument("args", nargs="*")
    args = parser.parse_args()
    # print(args)

    if not args.args:
        # No arguments: work on all *.Primes files.
        args.args = [x for x in os.listdir(".") if (x.endswith("Primes")
                                                    and x.count(".") == 1
                                                    and not x.startswith("TEST")
                                                    and not x.endswith("~")
                                                    and not x.endswith(".new")
                                                    and not x.endswith(".bak"))]
    # print(args)

    for file in args.args:
        determine_safe(file)

if __name__ == "__main__":
    main()
