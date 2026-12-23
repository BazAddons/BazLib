-- Run from BazLib. Use the real BazLib window factory and a simulated client.
dofile("../BazBags/tests/stubs.lua")
local widget = getmetatable(UIParent)
function widget:SetFrameStrata(s) self.strata = s end
function widget:GetFrameStrata() return self.strata or "MEDIUM" end
function widget:SetToplevel(v) self.toplevel = v end
function widget:EnableMouse(v) self.mouse = v end
function widget:StartMoving() self.moving = true end
function widget:StopMovingOrSizing() self.moving = false end
function widget:Raise() self.raised = true end
local function panel(name, parent)
    return CreateFrame("Frame", name, parent or UIParent)
end
local menu = panel("GameMenuFrame")
menu.Header, menu.Border = panel(nil, menu), panel(nil, menu)
local button = CreateFrame("Button", nil, menu)
local char = panel("CharacterFrame")
local original = function() end
char:SetScript("OnMouseDown", original)
local map = panel("WorldMapFrame")
map.BorderFrame = panel(nil, map)
map.BorderFrame:SetFrameStrata("HIGH")
panel("QuestMapFrame", map):SetFrameStrata("HIGH")
function map:IsMaximized() return self.full end
panel("StoreFrame")
panel("CatalogShopFrame")
panel("InspectFrame").IsForbidden = function() return true end
local private = {}
assert(loadfile("BazSettings.lua"))("BazExample", private)
assert(loadfile("BazShared.lua"))("BazExample", private)
private.BazSettings:Install({title="Example", AddonMixin={}, QueueForLogin=function() end}, {addonName="BazExample"})
TestFire("PLAYER_LOGIN")
local state = BazLibShared.state.panels
local skin = assert(state.skin)
assert(skin.TitleText:GetText() == "Game Menu" and not skin.bazClose and not skin.bazIcon)
assert(skin.ignoreInLayout and skin.mouse == false and skin:IsShown())
assert(not menu.Header:IsShown() and not menu.Border:IsShown() and button:GetParent()==menu and button:IsShown())
assert(skin.NineSlice.layoutName == "ButtonFrameTemplateNoPortrait")
local h = assert(state.handles[char])
assert(char.toplevel and char.strata=="DIALOG" and char.scripts.OnMouseDown==original)
assert(not state.handles[StoreFrame] and not state.handles[CatalogShopFrame] and not state.handles[InspectFrame])
assert(map.BorderFrame.strata=="DIALOG" and QuestMapFrame.strata=="DIALOG")

-- The game may load Options after login. Its existing controls stay
-- untouched, and the shared drag handle remembers the position.
local options = panel("SettingsPanel")
function options:GetParent() return nil end
options:SetFrameStrata("HIGH")
local close = CreateFrame("Button", nil, options)
local closeAction = function() end
close:SetScript("OnClick", closeAction)
TestFire("ADDON_LOADED", "Blizzard_Settings")
local settingsHandle = assert(state.handles[options])
assert(options.toplevel and options.strata=="DIALOG")
assert(close.scripts.OnClick==closeAction)
settingsHandle.scripts.OnDragStart()
assert(options.raised and options.moving and options.clamped)
options:ClearAllPoints()
options:SetPoint("CENTER", UIParent, "CENTER", 62, -40)
settingsHandle.scripts.OnDragStop()
assert(not options.moving)
options:ClearAllPoints()
options.scripts.OnShow(options)
TestAdvance(.1)
assert(select(4,options:GetPoint())==62 and select(5,options:GetPoint())==-40)
TestFire("ADDON_LOADED", "Blizzard_Settings")
assert(state.handles[options]==settingsHandle)

local n = #TestFrames
assert(loadfile("BazShared.lua"))("BazOther", {})
TestFire("ADDON_LOADED","BazOther")
assert(#TestFrames==n and state.skin==skin)
map.full = true
state.handles[map].scripts.OnDragStart()
assert(not map.moving)
TestCombat=true
panel("PlayerSpellsFrame")
TestFire("ADDON_LOADED","Blizzard_PlayerSpells")
h.scripts.OnDragStart()
assert(not char.moving and not state.handles[PlayerSpellsFrame])
TestCombat=false
TestFire("PLAYER_REGEN_ENABLED")
assert(state.handles[PlayerSpellsFrame])
h.scripts.OnDragStart()
assert(char.raised and char.moving and char.clamped)
char:SetPoint("CENTER",UIParent,"CENTER",31,40)
h.scripts.OnDragStop()
assert(not char.moving)
char:ClearAllPoints()
assert(not char.scripts.OnShow and not char.scripts.OnHide)
h.scripts.OnShow(h)
TestAdvance(.1)
assert(select(4,char:GetPoint())==31)
h.scripts.OnDragStart()
h.scripts.OnHide()
assert(not char.moving)
print("Panel tests passed")
