-- Integration tests. Run from BazLib with the sibling source checkouts:
-- lua tests/upgrades.lua
local function Script(name, file, private)
    assert(loadfile("../" .. name .. "/" .. file))(name, private)
end

local function Reset(name)
    dofile("../" .. name .. "/tests/stubs.lua")
    BazLibShared = nil
    AddonCompartmentFrame = { registeredAddons = {}, UpdateDisplay = function() end,
        RegisterAddon = function(self, entry) table.insert(self.registeredAddons, entry) end }
end

-- A schema wipe must not lose the launcher's independent saved data.
for _, name in ipairs({ "BazBags", "BazChat" }) do
    for _, case in ipairs({
        { {cols=12, launcherMode="off", minimapAngle=0}, "off" },
        { {cols=12, minimap={hide=false}}, "minimap" },
        { {cols=12, minimap={hide=true}}, "off" },
        { {cols=12, minimapAngle=-41}, "minimap" },
        { {}, "compartment" },
    }) do
        Reset(name)
        local private = {}
        for line in io.lines("../" .. name .. "/" .. name .. ".toc") do
            if line:match("%.lua$") then Script(name, line, private) end
        end
        local db, mode = case[1], case[2]
        local angle = db.minimapAngle
        _G[name .. "DB"] = db
        local host = _G[name]
        host.AddToSettings = function() end
        TestFire("ADDON_LOADED", name)
        TestFire("PLAYER_LOGIN")
        assert(db.cols == nil and db.minimapAngle == angle)
        assert(host.launcher:GetMode() == mode)
        host:ResetSettings()
        assert(host.launcher:GetMode() == mode and db.minimapAngle == angle)
    end
end

-- Test the real Bootstrap -> profile resolution -> deferred login sequence.
function GetRealmName() return "Azeroth" end
function UnitClass() return "Druid", "DRUID" end
C_SpecializationInfo = {GetSpecialization = function() end}
local function Bars(standalone, legacy, mode, angle)
    Reset("BazBags")
    BazBars, BazBarsDB, BazBarsStandaloneDB = nil, nil, nil
    local private = {}
    for _, file in ipairs({"Bootstrap.lua", "Core/Core.lua", "Core/Profiles.lua",
        "Core/Format.lua", "Libs/BazLauncher.lua", "Launcher.lua"}) do
        Script("BazBars", file, private)
    end
    BazBars.RegisterDependency = function() end
    BazBarsStandaloneDB, BazBarsDB = standalone, legacy
    TestFire("ADDON_LOADED", "BazBars")
    TestFire("PLAYER_LOGIN")
    assert(not BazBars._loginErrors)
    assert(BazBars.launcher:GetMode() == mode and BazBars.launcher.angle == angle)
end
Bars(nil, nil, "compartment")
Bars({minimapAngle=0}, nil, "minimap", 0)
Bars({launcherMode="off"}, {profiles={Default={bars={}, minimap={hide=false}}}}, "off")
Bars(nil, {profiles={Default={bars={}, minimap={hide=true}}}}, "off")
Bars(nil, {profiles={Default={bars={}, minimap={hide=false, minimapPos=71}}}}, "minimap", 71)
Bars(nil, {profiles={Mine={bars={}, minimap={hide=true}}}, profileKeys={["Baz - Azeroth"]="Mine"}}, "off")
print("BazBags, BazChat and BazBars launcher migrations passed")
