#!/usr/bin/env python3
"""Copy BazLib into each Baz addon (Lua into Libs, art into Skin/Assets).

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

# Which BazLib Lua files each addon uses; they go in its Libs folder.
ADDONS = {
    "BazBags": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazBars": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua"],
    "BazDPS": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazDev": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazChat": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazGPS": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazLoot": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazMap": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazPlates": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazQuest": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua", "BazJournal.lua"],
    "BazTip": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua"],
    "BazUI": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua", "BazHost.lua", "BazJournal.lua"],
    "WoWFM": ["BazSettings.lua", "BazLauncher.lua", "BazShared.lua", "BazSkin.lua"],
}

# Art and fonts every addon gets, from BazLib's Assets folder to the path
# inside the addon that BazSettings and BazSkin read them from.
ASSETS = {
    "Assets/BazFill.tga": "Skin/Assets/BazFill.tga",
    "Assets/BazPolished.tga": "Skin/Assets/BazPolished.tga",
    "Assets/DORISBR.TTF": "Skin/Assets/DORISBR.TTF",
}


def copies(addon):
    """(source, target) pairs for one addon."""
    target_root = ROOT / addon
    if addon == "BazMap":
        target_root = target_root / "addon" / addon
    for name in ADDONS[addon]:
        yield HERE / name, target_root / "Libs" / name
    for source, target in ASSETS.items():
        yield HERE / source, target_root / target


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
        if not (ROOT / addon).is_dir():
            print(f"  {addon}: not found, skipped")
            continue
        for source, target in copies(addon):
            if target.exists() and filecmp.cmp(source, target, shallow=False):
                continue
            differs.append(str(target.relative_to(ROOT)).replace("\\", "/"))
            if not check:
                target.parent.mkdir(parents=True, exist_ok=True)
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
