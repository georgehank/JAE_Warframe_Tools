#!/usr/bin/env python3

import sys
import os
from sys import stdout

import operator
from pprint import pprint
from argparse import ArgumentParser
from itertools import zip_longest

from warframe_items import Blueprints

separator = "   |   "

def read_records(filename):
    blueprints = Blueprints()

    with open(filename) as stream:
        records = {}
        lines = stream.readlines()
        first_part = []
        second_part = []
        for line in lines:
            if separator in line:
                try:
                    line, additional_line = line.split(separator)
                except:
                    print("F", filename)
                    print("L", repr(line))
                    print("LS", line.split(separator))
                    raise
                additional_line = additional_line.rstrip()
                second_part.append(additional_line)
            line = line.rstrip()
            first_part.append(line)
        lines = first_part + second_part
        for line in lines:
            if not line:
                continue
            if line.startswith(" "):
                # line is a continuation, and it *must* contain a part
                parts.append(line.strip())
            else:
                # Start line might contain a part, like "Baza Barrel".  Split and put "Barrel" in next line
                try:
                    _parts = line.split(None, 1)
                except:
                    raise
                blueprint = blueprints[_parts[0]]
                main = _parts[0]
                if len(_parts) > 1:
                    part = _parts[1]
                else:
                    part = None
                if part:
                    parts = [part]
                else:
                    parts = []
                if main in records:
                    records[main].extend(parts)
                else:
                    records[main] = parts
                parts = records[main]

    pprint(records)

    # Go through records
    for main, parts in records.items():
        blueprint = blueprints[main]
        _parts = {}
        for part in parts:
            try:
                part, count = part.rsplit(None, 1)
            except ValueError:
                count = "1"
            if "/" in count:
                count = int(count.split("/")[0])
            else:
                count = int(count)
            _parts[part] = count
        category = blueprint['category']
        if category == 'warframe':
            assert (value == 1 for value in blueprint['components'].values())
        elif category == 'weapon':
            components = blueprint['components']
            for part in components:
                if part in _parts:
                    have = _parts[part]
                    need = components[part]
                    if have > need:
                        have = need
                    _parts[part] = (have, need)
            records[main] = _parts
        elif category == 'sentinel':
            assert (value == 1 for value in blueprint['components'].values())
        else:
            raise NotImplementedError("Blueprint category '%s' not handled" % category)


    pprint(records)

    return records

def sort(filename):
    # Format, while splitting in two columns.

    # Read data
    records = read_records(filename)

    # First, we make blocks of lines, one block for each record
    output_records = []
    for name, parts in sorted(records.items()):
        if "DONE" in parts:
            output_record = [name + " DONE"]
        else:
            output_record = [name]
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
                    output_record += ["    %s %s/%s" % ((part,) + parts[part]) for part in sorted(parts)]
        output_records.append(output_record)

    # FIXME: Now split into two balanced columns, where the second
    # column cannot be taller than the first.
    split = len(output_records)
    while "looping":
        first_column = sum(output_records[:-split], [])
        second_column = sum(output_records[-split:], [])
        if len(second_column) < len(first_column):
            break

        split -= 1

    # Make first column as wide as needed.
    width_first = max(len(x) for x in first_column)

    # Now produce new output:
    output = []
    for first, second in zip_longest(first_column, second_column, fillvalue=""):
        output.append("%*s%s%s\n" % (-width_first, first, separator, second))


    with open(filename+".new", "w") as stream:
        stream.writelines(output)

    try:
        os.remove(filename+".bak")
    except FileNotFoundError:
        pass
    os.rename(filename, filename+".bak")
    os.rename(filename+".new", filename)

def main():
    parser = ArgumentParser()
    parser.add_argument("args", nargs="*")
    args = parser.parse_args()
    print(args)

    if not args.args:
        # No arguments: work on all Primes.Owned.* files.
        args.args = [x for x in os.listdir(".") if (x.endswith("Primes")
                                                    and x.count(".") == 1
                                                    and not x.endswith("~")
                                                    and not x.endswith(".new")
                                                    and not x.endswith(".bak"))]
    print(args)

    for file in args.args:
        sort(file)

if __name__ == "__main__":
    main()
