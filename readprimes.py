import sys
import re

from pprint import pprint

from funcsignature import funcsignature

from warframe_items import Blueprints

def split_main_part(line):
    print(funcsignature(), end="")
    blueprints = Blueprints()
    # print("DEBUG::split_main_part::[after Blueprints()]")
    prefix = 1
    main = None
    part = None
    _parts = None
    while "looping":
        try:
            _parts = line.split(None, prefix)
        except:
            raise
        main = " ".join(_parts[:prefix])
        part = " ".join(_parts[prefix:])

        # print(f"DEBUG::read_records::split_main_part::[{prefix=} {_parts=} {main=} {part=}]")

        # Test for the proper Prime version
        if (main + " Prime") in blueprints:
            break
        """
        else:
            pprint(blueprints.keys())
            print(main, part, _parts, prefix)
            raise HELL
        """
        prefix += 1


    # print(f"DEBUG::  {funcsignature()}=({main=},{part=})")
    return main, part

@profile
def read_records(filename):
    print(funcsignature(), end="")
    blueprints = Blueprints()
    # print("DEBUG::read_records::[after Blueprints()]")

    with open(filename) as stream:
        records = {}
        lines = stream.readlines()
        #print("DEBUG::read_records::[after stream.readlines()]")
        parts = []
        match = re.search(r"(?P<space> +)\|(?P=space)", lines[0])
        input_separator = match.group(0) if match else None
        updates_from = None
        for i, line in enumerate(lines):
            # print(f'DEBUG::read_records::[{i=} {line=}]')
            if not line.strip():
                # Empty line: we're done, what follows is updates…
                # except if there are |'s in the following lines, then
                # we fucked up the file :D
                updates_from = i
                break
            line = line.rstrip(" |\n")
            if '|' in line:
                try:
                    columns = line.split(input_separator)
                except:
                    print("F", filename)
                    print("L", repr(line))
                    print("LS", line.split(input_separator))
                    raise
                if not parts:
                    parts = [[column.rstrip()] for column in columns]
                else:
                    for i, column in enumerate(columns):
                        if column.strip():
                            parts[i].append(column.rstrip())
            else:
                if not parts:
                    parts = [[line.rstrip()]]
                else:
                    parts[0].append(line.rstrip())

        #print("DEBUG::read_records::[after reading main block]")


        # UPDATES (NEW ITEMS) GO AT THE END *****SEPARATED BY ONE BLANK LINE*****
        updates = []
        if updates_from:
            assert not lines[updates_from].strip(), lines[updates_from:]
            for line in lines[updates_from+1:]:
                assert '|' not in line
                updates.append(line.strip())



        # print(f"DEBUG::read_records::[{updates=}]")

    # We read the file completely. FIXME: close the file right
    # after readlines()!

    # We now split the data into records, a dict indexed by the
    # prime.

    lines = sum(parts, [])
    for line in lines:
        # print(f'DEBUG::read_records::[{line=}]')
        sys.stdout.flush()
        if not line:
            continue
        if line.startswith(" "):
            # line is a continuation, and it *must* contain a part
            part = line.strip()
            try:
                part, count = part.rsplit(None, 1)
            except ValueError:
                count = "1"
            if "/" in count:
                count = int(count.split("/")[0])
            else:
                try:
                    count = int(count)
                except ValueError:
                    part = part + ' ' + count
                    count = 1
            parts[part] = count
        else:
            # If line ends in a square bracketed part, it's the
            # main, there's no part affixed, and the bracketed
            # part are DONE/VAULTED markers.
            match = re.match(r"(?P<main>.*) \[(?P<done_tag>.*)\]", line)
            if match:
                #  There's a [] DONE/VAULTED marker, read it.
                main = match.group("main")
                # done_tag because we're not interested in it
                # being marked VAULTED, that one comes on output
                # from warframe-items.
                done_tag = "D" in match.group("done_tag")
                if done_tag:
                    # Cannot have been seen yet
                    assert main not in records
                    records[main] = {"DONE": True}
                else:
                    # Cannot have been seen yet
                    assert main not in records, (main, records[main])
                    records[main] = {}
            else:
                # This is the lead line of a prime item.  Add it
                # to records but with an empty parts list,
                # obviously.
                main = line
                records[main] = {}

            parts = records[main]


    for line in updates:
        main, part = split_main_part(line)

        if not part:
            raise Exception(f"No part for update for {main}")
        if main in records:
            # print(f"DEBUG::read_records::[updates]::[main-in-records]::[{main=} {records[main]=} {part=}]")
            if part in records[main]:
                records[main][part] += 1
            else:
                if part == "DONE":
                    records[main]["DONE"] = True
                else:
                    records[main][part] = 1
            # print(f"DEBUG::read_records::[updates]::[main-in-records]::[{main=} {records[main]=} {part=}]")
        else:
            # print(f"DEBUG::read_records::[updates]::[main-not-in-records]::[{main=} {part=}]")
            records[main] = {part: 1}
            # print(f"DEBUG::read_records::[updates]::[main-not-in-records]::[{main=} {records[main]=} {part=}]")

    # pprint(records)
    # raise HELL

    # Go through records
    for main, parts in records.items():
        blueprint = blueprints[main +  " Prime"]
        category = blueprint['category']
        if category == 'warframe':
            assert (value == 1 for value in blueprint['components'].values())
            need = set(blueprint['components'])
            if parts != {"DONE": True}:
                have = set(part if part!= "MAIN" else "Blueprint" for part in parts)
                if need == have:
                    parts["COMPLETE"] = True
                    # print("%s HAS ALL PARTS OF %r" % (filename.split(".")[0], main))
        elif category == 'weapon':
            if parts != {"DONE": True}:
                components = blueprint['components']
                have_all = True
                for part in components:
                    if part == "Blueprint":
                        if "MAIN" not in parts:
                            have_all = False
                    else:
                        if part in parts:
                            have = parts[part]
                            need = components[part]
                            if have > need:
                                have = need
                            if have < need:
                                have_all = False
                            parts[part] = (have, need)
                        else:
                            have_all = False
                if have_all:
                    parts["COMPLETE"] = 1
                    # print("%s HAS ALL PARTS OF %r" % (filename.split(".")[0], main))
        elif category == 'sentinel':
            assert (value == 1 for value in blueprint['components'].values())
        elif category == 'archwing':
            assert (value == 1 for value in blueprint['components'].values())
        else:
            raise NotImplementedError("Blueprint category '%s' not handled" % category)


    # pprint(records)

    return records
