#!/usr/bin/env python3

import sys
import os
from sys import stdout

import operator
from pprint import pprint
from argparse import ArgumentParser
from itertools import zip_longest

separator = "   |   "

def read_records(filename):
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
                # line is a continuation
                parts.append(line.strip())
            else:
                # Start line might contain a part, like "Baza Barrel".  Split and put "Barrel" in next line
                try:
                    _parts = line.rsplit(None, 1)
                except:
                    raise
                if len(_parts) > 1:
                    main, part = _parts
                    if part == "DONE":
                        # We have this whole piece, warframe or weapon
                        # or whatever, so don't split, it's just one
                        # line "Ivara DONE" for example.  Also then
                        # don't add parts.  We do create a key in the
                        # dict with the frame/weapons.  For
                        # saferelics.py (and we write one line in
                        # output for this record)
                        pass
                    else:
                        # Now make sure the second part isn't a number
                        try:
                            int(part)
                        except ValueError:
                            # Just ignore it, main and part are proper splits
                            pass
                        else:
                            main = line
                            part = None

                else:
                    main = _parts[0]
                    part = None
                if part:
                    parts = [part]
                else:
                    parts = []
                if main in records:
                    records[main] += parts
                else:
                    records[main] = parts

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
                output_record += ["    "+part for part in sorted(parts)]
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
