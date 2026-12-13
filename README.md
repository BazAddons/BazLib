# BazLib

The library inside every Baz addon: BazBars, BazGPS, BazLoot, BazQuest and WoWFM.

**Players never download BazLib.** Each addon carries its own copy in its `Libs` folder, so every addon works completely on its own.

## What's in it

| File | What it does | Shared? |
| --- | --- | --- |
| `BazSettings.lua` | Settings windows, the user guide and the look shared by the addons | No. Each addon keeps a private copy. |
| `BazLauncher.lua` | Minimap button and addon compartment entry | No. Each addon keeps a private copy. |
| `BazShared.lua` | Services more than one addon uses, such as marking the best quest reward | Yes. The newest copy loaded runs for all the addons. |

The private files are kept private on purpose: a change made for one addon can't break another. The shared file lets two addons that want the same thing, like a mark on a quest reward, get it once instead of drawn twice.

## Working on it

1. Edit the files here. Never edit an addon's copy.
2. For `BazShared.lua`, raise `VERSION` whenever behaviour changes, and follow the rules at the top of the file.
3. Run `python sync.py` to copy BazLib into each addon next to this folder.
4. Test each addon, then commit its updated `Libs` folder in that addon's repository.

`python sync.py --check` reports which addons have an out-of-date copy without changing anything.

## License

GPL-2.0-or-later. See `LICENSE`.
