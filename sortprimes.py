#!/usr/bin/env python3

import builtins
try:
    builtins.profile
except AttributeError:
    builtins.profile = lambda fn: fn

import sys
import os
import re
import time

import operator
from pprint import pprint
from argparse import ArgumentParser
from itertools import zip_longest
from collections import defaultdict

from funcsignature import funcsignature

from warframe_items import Blueprints

output_separator = "  |  "

@profile
def read_records(filename):
    print(funcsignature(), end="")
    blueprints = Blueprints()
    #print("DEBUG::read_records::[after Blueprints()]")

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
            for line in lines[updates_from:]:
                assert '|' not in line
                updates.append(line.rstrip())



        # print(f"DEBUG::read_records::[{updates=}]")

        # We read the file completely. FIXME: close the file right
        # after readlines()!

        # We now split the data into records, a dict indexed by the
        # prime.

        lines = sum(parts, []) + updates
        for line in lines:
            # print(f'DEBUG::read_records::[{line=}]')
            sys.stdout.flush()
            if not line:
                continue
            if line.startswith(" "):
                # line is a continuation, and it *must* contain a part
                parts.append(line.strip())
            else:
                # If line ends in "VAULTED", it's the main, there's no part affixed.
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
                        records[main] = ["DONE"]
                    else:
                        # Cannot have been seen yet
                        assert main not in records, (main, records[main])
                        records[main] = []
                else:


                    # Start line might contain a part, like "Baza Barrel".
                    # Create new record or add to existing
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

                        # print(f"DEBUG::read_records::[looping]::[{prefix=} {_parts=} {main=} {part=}]")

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
                    if part:
                        parts = [part]
                    else:
                        parts = []
                    if main in records:
                        records[main].extend(parts)
                    else:
                        records[main] = parts
                parts = records[main]


    # pprint(records)

    # Go through records
    for main, parts in records.items():
        blueprint = blueprints[main +  " Prime"]
        _parts = {}
        for part in parts:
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
            _parts[part] = count
        category = blueprint['category']
        if category == 'warframe':
            assert (value == 1 for value in blueprint['components'].values())
            need = set(blueprint['components'])
            if _parts != {"DONE":1}:
                have = set(part if part!= "MAIN" else "Blueprint" for part in _parts)
                if need == have:
                    parts.append("COMPLETE")
                    # print("%s HAS ALL PARTS OF %r" % (filename.split(".")[0], main))
        elif category == 'weapon':
            components = blueprint['components']
            have_all = True
            for part in components:
                if part == "Blueprint":
                    if "MAIN" not in _parts:
                        have_all = False
                else:
                    if part in _parts:
                        have = _parts[part]
                        need = components[part]
                        if have > need:
                            have = need
                        if have < need:
                            have_all = False
                        _parts[part] = (have, need)
                    else:
                        have_all = False
            if have_all:
                _parts["COMPLETE"] = 1
                # print("%s HAS ALL PARTS OF %r" % (filename.split(".")[0], main))
            records[main] = _parts
        elif category == 'sentinel':
            assert (value == 1 for value in blueprint['components'].values())
        elif category == 'archwing':
            assert (value == 1 for value in blueprint['components'].values())
        else:
            raise NotImplementedError("Blueprint category '%s' not handled" % category)


    # pprint(records)

    return records

"""
@profile
def split_ncolumns(output_records, ncolumns, max_height):
    #print("split_ncolumns(%d,%s,%r,%r)" % (len(output_records), repr(output_records)[:100], ncolumns, max_height))
    if ncolumns == 1:
        column = sum(output_records, [])
        #print("C", column)
        #print("MH", max_height)
        #print("len(C)", len(column))
        if len(column) <= max_height:
            yield [column], [len(column)]
    else:
        split = 1
        # snake # loop:
        while "looping":
            last_column = sum(output_records[-split:], [])
            first_columns = output_records[:-split]
            if not first_columns:
                # Nothing for the start:
                break
            for columns, column_heights in split_ncolumns(first_columns, ncolumns-1, max_height):
                #print(">", column_heights)
                #print("len(LC)", len(last_column))
                try:
                    if len(last_column) <= column_heights[-1]:
                        yield columns + [last_column], column_heights + [len(last_column)]
                except GeneratorExit:
                    raise
                except:
                    print(">>>>>>>>>>>>> ERROR 2")
                    import traceback
                    traceback.print_exc()
                    print(repr(last_column))
                    print(repr(column_heights))
                    raise
            split += 1

def split_columns(output_records, max_height):
    # Now split into N balanced columns, where the second and
    # following column cannot be taller than the first.  In fact, the
    # n-th column shall never be longer than the (n-1)-th column.  So,
    # each column is at most as tall as the preceding column.  FIXME:
    # this code is for only two columns, extend for N.

    # Since this is going into a file that is displayed in an Emacs
    # window, and this Emacs' windows are 132x59, I want to restrict
    # the height, and grow as many columns as needed/possible.
    for ncolumns in range(1, 11):
        splitter = split_ncolumns(output_records, ncolumns, max_height)
        try:
            columns, column_heights = next(splitter)
            break
        except StopIteration:
            pass

    return columns
"""

@profile
def split_columns(output_records, max_height, height_last_column=None):
    # Fill each column with as much stuff as fits until output_records
    # is exhausted.
    if output_records:
        num_records = max_height
        #loop:
        while "loop":
            column = sum(output_records[:num_records], [])
            if len(column) <= max_height and (len(column) <= height_last_column if height_last_column is not None else True):
                break
            num_records -= 1
        return [column] + split_columns(output_records[num_records:], max_height, height_last_column=len(column))
    return []

@profile
def sort(filename, width=None, height=None):
    print(funcsignature(), end="")
    # Format, while splitting in two columns.

    # Read data
    records = read_records(filename)

    # print("DEBUG::sort::[after read_records()]")

    # Access blueprints, for the "vaulted" flag
    blueprints = Blueprints()

    #print("DEBUG::sort::[after Blueprints()]")

    # First, we make blocks of lines, one block for each record
    output_records = []
    for name, parts in sorted(records.items()):
        markers = []
        if "DONE" in parts:
            markers.append("D")
        elif "COMPLETE" in parts:
            markers.append("COMPLETE")
            del parts["COMPLETE"]
        if blueprints[name + " Prime"]['vaulted']:
            markers.append("V")

        if markers:
            output_record = [name + " [" + " ".join(markers) + "]"]
        else:
            output_record = [name]
        if "DONE" not in parts:
            if parts:
                if isinstance(parts, list):
                    if "MAIN" in parts:
                        output_record += ["    MAIN"]
                        parts.remove("MAIN")
                    output_record += ["    "+part for part in sorted(parts)]
                elif isinstance(parts, dict):
                    if "MAIN" in parts:
                        output_record += ["    MAIN"]
                        del parts["MAIN"]
                    try:
                        output_record += ["    %s %s/%s" % ((part,) + parts[part]) for part in sorted(parts)]
                    except:
                        print("PARTS 2", parts)
                        raise
        output_records.append(output_record)

    #print("DEBUG::sort::[blocks done]")

    columns = split_columns(output_records, height)

    # Make all columns as wide as needed.
    column_widths = [max(len(x) for x in column) for column in columns]

    # Now produce new output:
    output = []
    for _columns in zip_longest(*columns, fillvalue=""):
        output_columns = []
        for i, column in enumerate(_columns):
            if column:
                output_columns.append("%*s" % (-column_widths[i], column))
        output.append(output_separator.join(output_columns).rstrip() + '\n')

    with open(filename+".new", "w") as stream:
        stream.writelines(output)

    try:
        os.remove(filename+".bak")
    except FileNotFoundError:
        pass
    os.rename(filename, filename+".bak")
    os.rename(filename+".new", filename)

@profile
def main():
    parser = ArgumentParser()
    parser.add_argument("--height", type=int, default=0)
    parser.add_argument("--width", type=int, default=0)
    parser.add_argument("accounts", nargs="*")
    args = parser.parse_args()
    # print(args)

    if not args.accounts:
        # No arguments: work on all Primes.Owned.* files.
        args.accounts = [x for x in os.listdir(".") if (x.endswith("Primes")
                                                    and x.count(".") == 1
                                                    and not x.startswith("TEST")
                                                    and not x.endswith("~")
                                                    and not x.endswith(".new")
                                                    and not x.endswith(".bak"))]
    # print(args)

    #print("DEBUG::main")
    for file in args.accounts:
        sort(file, width=args.width or None, height=args.height or None)

if __name__ == "__main__":
    main()
