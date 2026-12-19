-- Run from BazLib with Lua 5.1: lua tests/launcher.lua
-- To mix in an older embedded copy, pass its path as the first argument.
local old = ...
local function noop() end
local frame = {}
frame.__index = function(_, key) return frame[key] or noop end
function CreateFrame()
    return setmetatable({ scripts = {}, events = {}, shown = true, placements = 0 }, frame)
end
function frame:CreateTexture() return CreateFrame() end
function frame:SetScript(k, f) self.scripts[k] = f end
function frame:RegisterEvent(e) self.events[e] = true end
function frame:IsShown() return self.shown end
function frame:Show() self.shown = true end
function frame:Hide()
    self.shown = false
    if self.scripts.OnHide then self.scripts.OnHide(self) end
end
function frame:SetPoint(_, _, _, x, y)
    self.x, self.y, self.placements = x, y, self.placements + 1
end
function frame:GetCenter() return 0, 0 end
function frame:GetWidth() return self.width end
function frame:GetEffectiveScale() return 1 end
Minimap = CreateFrame()
Minimap.width = 140
GameTooltip = { IsOwned = function() return false end }
function GetCursorPosition() return 0, 80 end

-- Forever's menu appends entries on registration and sorts on opening.
local function Menu()
    local menu = { registeredAddons = {}, calls = 0 }
    function menu:UpdateDisplay() self.count = #self.registeredAddons end
    function menu:RegisterAddon(entry)
        self.calls = self.calls + 1
        table.insert(self.registeredAddons, entry)
        self:UpdateDisplay()
    end
    function menu:GenerateMenu()
        table.sort(self.registeredAddons, function(a, b) return a.text < b.text end)
    end
    AddonCompartmentFrame = menu
    return menu
end

local names = { "BazBags", "BazBars", "BazChat", "BazDev", "BazGPS", "BazLoot",
    "BazPlates", "BazQuest", "BazTip", "WoW FM" }
local angles = { BazBars = 225, ["WoW FM"] = 225, BazGPS = 200 }
local function Load(name, db, source)
    local private, clicks = {}, {}
    local code = source or assert(loadfile("BazLauncher.lua"))
    code(name, private)
    local l = private.BazLauncher:Create({
        name = name, icon = 123, defaultAngle = angles[name],
        store = function() return db end,
        settings = function() clicks.left = true end,
        rightClick = { "act", function() clicks.right = true end },
        middleClick = { "act", function() clicks.middle = true end },
    })
    local spec = { sections = {}, entries = {} }
    l:AddToSettings(spec)
    l.choice = spec.entries[1]
    l.clicks = clicks
    if name == "WoW FM" then l:GetButton() end -- radio binds events before login
    l:Initialize()
    assert(l.events.events.ADDON_LOADED and l.events.events.PLAYER_ENTERING_WORLD)
    return l
end
local function Event(l)
    l.events.scripts.OnEvent(l.events, "ADDON_LOADED", "OptionalDependency")
    l.events.scripts.OnEvent(l.events, "PLAYER_ENTERING_WORLD")
end
local function Visible(l) return l.button and l.button:IsShown() end
local function Near(n, expected) assert(math.abs(n - expected) < .001) end

local expected = {}
for _, reverse in ipairs({false, true}) do
    AddonCompartmentFrame = nil
    local all = {}
    for i = 1, #names do
        local name = names[reverse and #names + 1 - i or i]
        local db = name == "BazBars" and { launcherMode = "compartment" } or {}
        local l = Load(name, db)
        assert(Visible(l) and l.choice.get() == "compartment", name)
        assert(db.minimap.hide == false and db.minimapAngle == nil)
        local b = l.button
        for _, other in ipairs(all) do
            assert(math.max(math.abs(b.x - other.button.x), math.abs(b.y - other.button.y)) >= 31, name)
        end
        if reverse then Near(b.x, expected[name][1]); Near(b.y, expected[name][2]) end
        expected[name] = { b.x, b.y }
        local placements = b.placements
        for n = 1, 20 do Event(l) end
        assert(b.placements == placements, "redundant placement")
        Minimap.width = 160
        Event(l)
        Near(b.x*b.x + b.y*b.y, 90*90)
        Minimap.width = 140
        Event(l)
        all[i] = l
    end
    -- Late API, repeated events, menu rebuild, replacement and disappearance.
    AddonCompartmentFrame = { RegisterAddon = noop }
    for _, l in ipairs(all) do Event(l); assert(Visible(l)) end
    local menu = Menu()
    local foreign = { text = "BazBags" }
    menu:RegisterAddon(foreign)
    for _, l in ipairs(all) do Event(l); l:Initialize(); assert(not Visible(l)) end
    for _, l in ipairs(all) do Event(l) end
    assert(menu.calls == #all + 1 and menu.count == #all + 1)
    menu.registeredAddons = { foreign }
    for _, l in ipairs(all) do Event(l) end
    assert(menu.count == #all + 1)
    local replacement = Menu()
    for _, l in ipairs(all) do Event(l) end
    assert(menu.count == 1 and menu.registeredAddons[1] == foreign)
    assert(replacement.count == #all)
    AddonCompartmentFrame = nil
    for _, l in ipairs(all) do Event(l); assert(Visible(l)) end
    assert(replacement.count == 0)
end

for _, name in ipairs(names) do
    local menu, db = Menu(), {}
    local l = Load(name, db)
    assert(db.launcherMode == "compartment" and db.minimap.hide and not Visible(l))
    assert(menu.count == 1 and menu.registeredAddons[1].text == name)
    local click = menu.registeredAddons[1].func
    click(nil, { buttonName = "LeftButton" })
    click(nil, { buttonName = "RightButton" })
    click(nil, { buttonName = "MiddleButton" })
    assert(l.clicks.left and l.clicks.right and l.clicks.middle)
    l.choice.set(nil, "off")
    l.clicks.left = false
    click(nil, { buttonName = "LeftButton" })
    assert(not l.clicks.left and menu.count == 0 and not Visible(l))
    l.choice.set(nil, "minimap")
    assert(Visible(l) and not db.minimap.hide)
    l.choice.set(nil, "compartment")
    assert(menu.count == 1 and not Visible(l))
end

local menu = Menu()
for _, db in ipairs({
    {launcherMode="off", minimap={hide=false}, minimapAngle=27},
    {minimap={hide=true}, minimapAngle=0},
}) do
    local l = Load("BazBags", db)
    assert(l:GetMode() == "off" and not Visible(l))
end
for _, db in ipairs({
    {launcherMode="minimap", minimap={hide=true}}, {minimap={hide=false}},
    {minimapAngle=0}, {minimapAngle=-82}, {minimap={minimapPos=167}},
}) do
    local angle = db.minimapAngle or (db.minimap and db.minimap.minimapPos) or 215
    local l = Load("BazChat", db)
    assert(l:GetMode() == "minimap" and Visible(l))
    Near(l.button.x, 80 * math.cos(math.rad(angle)))
    Near(l.button.y, 80 * math.sin(math.rad(angle)))
end
assert(menu.calls == 0)
AddonCompartmentFrame = nil
local db = {}
local l = Load("BazLoot", db)
local b = l.button
b.scripts.OnDragStart(b); b.scripts.OnUpdate(b); b.scripts.OnDragStop(b)
Near(db.minimapAngle, 90)
menu = Menu()
Event(l)
assert(Visible(l) and db.launcherMode == "minimap" and menu.calls == 0)
local reloaded = Load("BazLoot", db)
Near(reloaded.button.y, 80)
reloaded.choice.set(nil, "compartment")
assert(not Visible(reloaded) and menu.count == 1)
AddonCompartmentFrame = nil
Event(reloaded)
Near(reloaded.button.y, 80)

if old then
    for _, reverse in ipairs({false, true}) do
        menu = Menu()
        local a, b
        local function older() a = Load("BazChat", {}, assert(loadfile(old))) end
        local function newer() b = Load("BazBags", {}) end
        if reverse then older(); newer() else newer(); older() end
        Event(a); Event(b)
        assert(Visible(a) and not Visible(b) and menu.count == 1)
        a:SetMode("compartment")
        b:SetMode("off")
        assert(menu.count == 1 and menu.registeredAddons[1] == a.entry)
    end
end
print("launcher defaults, separate fallbacks, upgrades, settings, clicks and load orders passed")
