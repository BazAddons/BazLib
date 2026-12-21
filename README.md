# BazLib

Shared Lua components for Baz addons and WoWFM.

**Players never download BazLib.** Each addon carries its own copy in its `Libs` folder, so every addon works completely on its own.

## What's in it

| File | What it does | Shared? |
| --- | --- | --- |
| `BazSettings.lua` | Settings windows, the user guide and the look shared by the addons | No. Each addon keeps a private copy. |
| `BazSkin.lua` | Thin borders, clipped backgrounds, rounded boxes and colors | Each addon keeps a private copy. |
| `BazLauncher.lua` | Minimap button and addon compartment entry | No. Each addon keeps a private copy. |
| `BazShared.lua` | Services more than one addon uses, such as marking the best quest reward | Yes. The newest copy loaded runs for all the addons. |

The private files are kept private on purpose: a change made for one addon can't break another. The shared file lets two addons that want the same thing, like a mark on a quest reward, get it once instead of drawn twice.

## Standard windows

Use the installed settings host to create a window once. Put addon widgets in `window.content`. The default is a hidden, movable 420 by 300 window with the Forever Options border, a centered title and a close button. Named windows close on Escape unless `escape=false`.

```lua
local window = host:CreateWindow({
    name = "ExampleBackpack", title = "Backpack", width = 510, height = 540,
    icon = "Interface\\Icons\\INV_Misc_Bag_08", opacity = .92,
    help = {rows = {{"Search", "Filter items by name"}}},
})
window:Show()
window:SetTitle("Backpack - 5 Free")
window:SetWindowIcon(nil) -- remove the portrait and its click target
window:SetCloseShown(false) -- leave help available
local plain = host:CreateWindow({titleBar = false})
plain:SetCloseShown(true)
plain:SetWindowIcon(137083)
```

Standalone windows share the DIALOG layer. Clicking a window or one of its controls brings that window forward. Child panels inherit their parent's layer and move with it. Reserve an explicit higher layer such as FULLSCREEN_DIALOG for modal prompts.

Standard titled windows with an icon use the original small bronze ring and edge from Forever's `HeldBagLayout`. Omit `icon` for the Options style. Set `close=false` to hide the X. With `titleBar=false` the simple metal frame defaults to no X. Icon and X changes leave all content anchors alone. Keep interactive content clear of the corners when using overlays on a plain frame. Use `portraitActions` for the shortcuts below. Optional `onMove(window)` runs when dragging ends and `onClose(window)` replaces the X action. Pass `movable=false` to disable dragging. Existing custom frames can opt in with `host:AttachWindowIcon(frame, asset, actions)` and `host:AttachWindowClose(frame, callback)`.

Call `window:SetResizable(true)` and set resize bounds before attaching `local grip = host:CreateWindowResizeGrip(window, { onFinish = savePosition })`. Reserve 36 units at the bottom right. The grip finishes on left-button release or hide. Use `grip:FinishSizing()` for an interrupted drag. Optional `parent` and `above` frames control visibility and stacking. The `canStart`, `onStart`, `onFinish` and `tooltip` callbacks receive the window. A plain tooltip string also works.


### Thin windows

Use `style = "thin"` for the same chamfered border as BazTip and BazLoot. It uses the default BazBars colors with a dark outer edge, a gold line and a dark inner edge. The fill follows the clipped corners. At the default scale the edge occupies four UI units. Opacity changes only the fill.

```lua
local panel = host:CreateWindow({style = "thin", width = 320, height = 120, opacity = .9})
panel:Show()
local dialog = host:CreateWindow({style = "thin", title = "Status", borderScale = .75})
dialog:SetCloseShown(false)
dialog:Show()
```

The thin frame starts bare. A title adds centered text and an X by default. The same `titleBar`, `close`, `icon` and `help` options work on both styles. Use `panel.bazBorder:SetLook(scale, opacity)` to redraw a thin border in place. The renderer handles resizing. BazChat uses it for Copper whispers and BazMap for its compact readouts. The chat copy dialog uses the standard Options frame.

Run `python tests/windows.py` to check all 16 combinations of style, title, portrait and X.

The shared error reports and standalone settings fallback use this factory. The first addon windows using it are BazBags’ backpack, BazDev’s main and copy windows, BazChat’s copy dialog, the BazQuest journal and BazGPS’s waypoint, pin and route dialogs. Use `window.content` only for the content frame. Store text separately. Use `HookScript` for additional hide handlers so dragging can finish when a window closes.

### Tabbed windows

Use the Game frame with BazChat's header tabs and a divided footer.

```lua
local window = host:CreateWindow({
    width = 382, height = 182, footerHeight = 31,
    tabs = {{id = "all", name = "All Pins"}, {id = "stars", name = "Favorites"}},
})
local list = window.tabPages.all
local favorites = window.tabPages.stars
window:SelectTab("stars")
```

Anchor shared actions in `window.footer`. Set `tabInset` to reserve extra header space on the right. `onTabChanged(window, id, page)` runs on a change after initial selection. For custom tab behavior, use `host:CreateWindowTabBar(parent)`, `host:CreateWindowTab(bar, id)` and `button:SetTabState(name, selected, unread)`. To keep an existing frame's sizing and scripts, use `host:AttachGameFrame(parent, opacity)` and anchor a `host:CreateWindowDivider(parent, border.TopEdge)` where needed.

## Side tabs

Supply artwork and a selection handler. BazLib handles the native hover, press, selected state, alignment and spacing. Use `name` for a global frame name, `fallback` for an alternate texture and `chamfer=true` to trim opaque outer corners.

```lua
local window = host:CreateWindow({
    title = "Storage",
    sideTabs = {
        { id = "bank", title = "Bank", icon = 133784 },
        { id = "bags", title = "Bags", icon = 133622 },
    },
    onSideTabChanged = function(frame, id, previous)
        ShowStoragePage(id)
    end,
})
window.bazSideTabs:SetSelected("bags")
```

For an existing frame call `host:AttachWindowSideTabs(frame, specs, onSelect)`. It returns the strip. Use `strip.buttons[id]` to access a tab and `strip:Layout()` after changing visibility. Resizing the window updates the layout automatically.

## Window portraits

To use the bronze circle alone, call `local portrait = host:CreateWindowPortrait(parent, asset, 40)` and anchor the returned frame. Its size defaults to 40. The circle is passive. Use `host:AttachWindowIcon(frame, asset, actions)` for a clickable top-left icon with settings and optional actions.


Call `host:AttachSettingsPortrait(frame)` on an addon window with a top-left portrait. Hover shows the addon name and the settings shortcut. Right-click opens that addon's settings. The optional second argument accepts `tooltip(tip)` and `click(mouse)` callbacks for left and middle clicks, plus `drag` and `stopDrag` for movable windows. The returned button belongs to the window and hides with it.

## Quick help

`host:CreateQuickHelp(parent, {rows={{"Shift-click", "Drop a pin"}}})` returns a tutorial bubble. Anchor it with `SetPoint`. The optional fields `title`, `width`, `column` and `beforeShow` set the heading, panel width, second column start and callback to dismiss competing popups. The panel defaults to the lower right of the button. Reanchor `button.panel` for compact toolbars. For several topics, pass `tabs` with an id, name and rows per tab. See BazMap for an example.

## Built-in windows

BazShared adds left-button title dragging and click-to-front to supported WoW panels. Dragged positions are remembered for the current UI session. Combat lockdown prevents new drags, and the maximized world map and Shop are excluded from dragging. No separate mover addon is required.

The Escape menu uses a plain BazLib title bar with the original game buttons. Run `lua tests/panels.lua` from this folder to exercise these behaviors with the BazBags test client.

## Working on it

1. Edit the files here. Never edit an addon's copy.
2. For `BazShared.lua`, raise `VERSION` whenever behavior changes, and follow the rules at the top of the file.
3. Run `python sync.py` to copy BazLib into each addon next to this folder.
4. Test each addon, then commit its updated `Libs` folder in that addon's repository.

`python sync.py --check` reports which addons have an out-of-date copy without changing anything.

## License

MIT License. See `LICENSE`.
