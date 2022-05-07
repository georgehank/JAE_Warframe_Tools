#!/usr/bin/env python3

# Make relics and rewards easily pythonically accessible.

# For now, we read the dump directly here, we might refactor it into a
# separate module if we start to use more of the data than the relicRewards
# table later on (which might or might not happen)

from bs4 import BeautifulSoup as bs
from collections import defaultdict
import re
from pprint import pprint

from singleton import singleton

raise HELL
# This isn't used anymore, I'm using the warframe-items repo on
# github.  Which has blueprints, and a "vaulted" flag.

DROP_CLASSES = {200: "Rare",
                1100: "Uncommon",
                2533: "Common"}

@singleton
class Relics:
    def __init__(self):
        with open("warframe.droptables.html") as dropfile:
            soup = bs(dropfile, "lxml")
        # Potentially, we should stay inside the "with"?  It does close the dropfile, right, not just deletes the reference?

        # Find the relicRewards
        relics = soup.find(id="relicRewards")
        assert relics
        # Grab the table
        table = relics.find_next_sibling()
        assert table.name == "table"

        self._relics = defaultdict(list)

        end_of_list = False
        for row in table.find_all("tr", recursive=False):
            if "blank-row" in row.get('class', []):
                continue
            header = row.find("th")
            if header:
                if end_of_list:
                    print("FUCK, another relic entry after the buggy 'Requiem Relic'")
                    raise HELL
                # Header, this contains the relic (and the refinement
                # in parentheses, but that's irrelevant for now, we
                # just look for "Intact"
                if header.string == "Requiem Relic (Intact)":
                    # This is an error, it's basically Requiem I just
                    # doubled… there are also no other refinements for
                    # this other than "Intact". *And* it's the last
                    # relic in the list.
                    end_of_list = True
                else:

                    header_fields = header.string.split()
                    assert len(header_fields) == 4, header
                    relic_name = " ".join(header_fields[:-2])
                    assert header_fields[2] == "Relic"
                    refinement = header_fields[3]
                    assert (refinement[0], refinement[-1]) == ("(", ")"), header
                    refinement = refinement[1:-1]
                    assert refinement in ["Intact", "Exceptional", "Flawless", "Radiant"], header

                    if relic_name.startswith("Requiem"):
                        skip_items = True
                        continue

                    if refinement == "Intact":
                        #print("DO", row)
                        assert relic_name not in self._relics
                        skip_items = False
                    else:
                        #print("SKIP", row)
                        skip_items = True
            else:
                if skip_items:
                    #print("SKIP", row)
                    continue
                #print("DO", row)
                # Not a header, so a drop for this relic. Must have two <td> children
                item, chance = list(row.children)
                item = item.string
                assert "Prime" not in item.replace(" Prime ", " "), item
                item = item.replace(" Prime ", " ")
                chance = chance.string
                m = re.match(r".* \((.*)%\)", chance)
                chance = m.group(1)
                assert chance in ("2.00", "11.00", "25.33"), (chance, row, relic_name)
                chance = int(chance.replace(".", ""))
                self._relics[relic_name].append((chance, item))
        self._relics = dict(self._relics)
        # Now go through and replace all drop chances with classes, and properly structure it
        for relic_name, relic_drops in self._relics.items():
            # Sort the drops
            relic_drops.sort()
            # New dict as replacement
            d = defaultdict(list)
            for chance, item in relic_drops:
                # Make sure the drop chances match expectations
                chance = DROP_CLASSES[chance]
                d[chance].append(item)
            self._relics[relic_name] = dict(d)

def main():
    import sys
    from pprint import PrettyPrinter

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
    relics = Relics()._relics
    for relic_name, relic_contents in relics.items():
        for drop_class, drops in relic_contents.items():
            for removal in ["Forma Blueprint",
                            "Kavasa Buckle",
                            "Kavasa Band",
                            "Kavasa Kubrow Collar Blueprint"]:
                try:
                    drops.remove(removal)
                except ValueError:
                    pass
    pprint(relics)

if __name__ == "__main__":
    main()
