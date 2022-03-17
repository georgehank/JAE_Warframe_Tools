#!/usr/bin/env python3

import sys
import os
from sys import stdout

import operator
from pprint import pprint
from argparse import ArgumentParser

def sort(filename):
    with open(filename) as stream:
        records = {}
        lines = stream.readlines()
        for line in lines:
            line = line.rstrip()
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
                        # don't add parts.
                        main = line
                        part = None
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

    pprint(records)
    with open(filename+".new", "w") as stream:
        for name, parts in sorted(records.items()):
            stream.write(name + "\n")
            if parts:
                stream.write("    " + "\n    ".join(sorted(parts)) + "\n")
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
        args.args = [x for x in os.listdir(".") if x.startswith("Primes.Owned") and not x.endswith("~") and not x.endswith(".new") and not x.endswith(".bak")]
    print(args)

    for file in args.args:
        sort(file)

if __name__ == "__main__":
    main()
