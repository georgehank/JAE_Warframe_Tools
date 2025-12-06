#!/usr/bin/env python3

import builtins
try:
    builtins.profile
except AttributeError:
    builtins.profile = lambda fn: fn

import os
import time

import operator
from pprint import pprint
from argparse import ArgumentParser
from itertools import zip_longest
from collections import defaultdict

from funcsignature import funcsignature

from warframe_items import Blueprints

from readprimes import read_records

output_separator = "  |  "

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
                if parts["TYPE"] in ["warframe", "sentinel", "archwing"]:
                    del parts["TYPE"]
                    if "MAIN" in parts:
                        output_record += ["    MAIN"]
                        del parts["MAIN"]
                    output_record += ["    "+part for part in sorted(parts)]
                elif parts["TYPE"] == "weapon":
                    del parts["TYPE"]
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
