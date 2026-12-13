#!/usr/bin/env python3
"""Copy BazLib into each Baz addon's Libs folder.

BazLib is edited only here. Run this after a change, then test and commit
each addon: every addon carries its own copy, so players never download
BazLib separately.

    python sync.py            copy into every addon below
    python sync.py --check    only report which copies differ (exit 1 if any)
    python sync.py BazQuest   only the addons named

Addons are found next to this folder (../BazQuest and so on).
"""
import filecmp
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# Which BazLib files each addon uses, and where its Libs folder is.
ADDONS = {
    "BazBars": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua"],
    "BazGPS": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua"],
    "BazLoot": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua"],
    "BazQuest": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua"],
    "WoWFM": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua"],
}


def main():
    args = sys.argv[1:]
    check = "--check" in args
    only = [a for a in args if not a.startswith("--")]
    unknown = [a for a in only if a not in ADDONS]
    if unknown:
        print("unknown addon(s): " + ", ".join(unknown))
        return 2
    differs = []
    for addon, files in ADDONS.items():
        if only and addon not in only:
            continue
        libs = ROOT / addon / "Libs"
        if not (ROOT / addon).is_dir():
            print(f"  {addon}: not found, skipped")
            continue
        for name in files:
            source, target = HERE / name, libs / name
            same = target.exists() and filecmp.cmp(source, target, shallow=False)
            if same:
                continue
            differs.append(f"{addon}/Libs/{name}")
            if not check:
                libs.mkdir(exist_ok=True)
                shutil.copyfile(source, target)
    verb = "differ" if check else "updated"
    if differs:
        print(f"{len(differs)} file(s) {verb}:")
        for path in differs:
            print("  " + path)
    else:
        print("every addon's copy matches BazLib")
    return 1 if (check and differs) else 0


if __name__ == "__main__":
    sys.exit(main())
