"""Exercise all window combinations with the same stubs used for the backpack."""
from pathlib import Path
from sys import argv
from lupa.lua51 import LuaRuntime

root = Path(__file__).resolve().parents[1]
sources = [Path(p) for p in argv[1:]] or [root]
for folder in sources:
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute((root.parent/'BazBags/tests/stubs.lua').read_text(encoding='utf8'))
    private = lua.table()
    lua.globals().private = private
    def load(name):
        lua.compile((folder/name).read_text(encoding='utf8'),name=name)('BazExample',private)
    load('BazSettings.lua')
    lua.execute("""
    host={title="Example", AddonMixin={}, QueueForLogin=function() end}
    private.BazSettings:Install(host,{addonName="BazExample"})
    local title = {GetTop=function() return 100 end, GetEffectiveScale=function() return 2 end}
    local cursor = GetCursorPosition
    assert(host.CanMoveWindow(false) and not host.CanMoveWindow(true))
    TestShift=true
    assert(host.CanMoveWindow(true))
    GetCursorPosition=function() return 0, 160 end
    assert(host.CanMoveWindow(true, title))
    GetCursorPosition=function() return 0, 140 end
    assert(not host.CanMoveWindow(true, title))
    GetCursorPosition, TestShift=cursor, false
    local widget=getmetatable(UIParent)
    function widget:SetFrameStrata(s) self.strata=s end
    function widget:GetFrameStrata() return self.strata end
    function widget:SetToplevel(v) self.toplevel=v end
    local early=host:CreateWindow({icon=123})
    local whisper=host:CreateWindow({title="Whisper"})
    local modal=host:CreateWindow({strata="FULLSCREEN_DIALOG"})
    local panel=host:CreateWindow({parent=modal, movable=false})
    local divider=host:CreateVerticalDivider(modal,panel,"RIGHT")
    assert(divider.art.atlas=="common-framedivider" and divider:GetWidth()==11)
    assert(select(3,divider:GetPoint(1))=="TOPRIGHT" and select(3,divider:GetPoint(2))=="BOTTOMRIGHT")
    assert(early.toplevel and whisper.toplevel and early.strata=="DIALOG" and whisper.strata==early.strata)
    assert(modal.toplevel and modal.strata=="FULLSCREEN_DIALOG")
    assert(panel.toplevel==false and panel.strata==modal.strata)
    assert(early.bazIcon.portrait.texture==123 and early.NineSlice.layoutName=="HeldBagLayout")
    assert(early.bazIcon:GetFrameLevel()<early.NineSlice:GetFrameLevel() and not early.bazIcon.rim)
    local _,parent,point,x,y=early.bazIcon:GetPoint()
    assert(parent==early and point=="TOPLEFT" and x==14 and y==-17 and early.bazIcon.portrait:GetWidth()==36)
    local single=host:CreateWindowPortrait(UIParent, 456, 30)
    assert(single:GetScale()==.75 and single.portrait.texture==456 and single.rim.mask)
    assert(single.rim.atlas=="ui-frame-portraitmetal-cornertopleftsmall")
    assert(select(4,single.rim:GetPoint())==-27 and select(5,single.rim:GetPoint())==33)
    """)
    load('BazLauncher.lua')
    load('BazSkin.lua')
    lua.execute("""
    local settings=0
    function host:OpenOptionsPanel(key) assert(key=="BazExample");settings=settings+1 end
    for _,style in ipairs({"standard","thin"}) do
        for _,title in ipairs({true,false}) do
            for _,icon in ipairs({false,137083}) do
                for _,close in ipairs({false,true}) do
                    local f=host:CreateWindow({style=style,titleBar=title, icon=icon, close=close, title="Backpack",opacity=.67})
                    assert(not f:IsShown())
                    if style=="thin" then
                        assert(not rawget(f,"NineSlice") and not f.bg)
                        local b=f.bazBorder
                        assert(b.bands==private.BazSkin.BORDER and b.fill==private.BazSkin.FILL)
                        assert(b.chamfer==6 and #b.rings==24 and #b.fillParts==3)
                        assert(b.fillParts[2].rgba[4]==.67 and b:GetFrameLevel()==f:GetFrameLevel())
                        b:SetSize(132,70)
                        assert(b.fillParts[2]:GetWidth()==124 and b.fillParts[2]:GetHeight()>0)
                        assert(b:SetLook(.75,0)==3 and not b.fillParts[2]:IsShown())
                        assert(b:SetLook(1,.67)==4 and b.fillParts[2]:IsShown())
                    else
                        assert(f.bg.alpha==.67 and not f.bazBorder)
                        assert(f.NineSlice.layoutName==(title and icon and "HeldBagLayout" or "ButtonFrameTemplateNoPortrait"))
                        if not title then
                            assert(f.bazGame==f.NineSlice and not f.bazGame.bazTitleBar)
                            assert(f.bazGame.TopEdge:GetAtlas()==f.bazGame.BottomEdge:GetAtlas())
                        end
                    end
                    assert((rawget(f,"TitleText")~=nil)==title)
                    assert((f.bazClose~=nil)==close)
                    if title then
                        assert(f.TitleText:GetText()=="Backpack")
                        f:SetTitle("Updated")
                        assert(f.TitleText:GetText()=="Updated")
                    end
                    local locked, finishes = true, 0
                    local grip = host:CreateWindowResizeGrip(f, {
                        canStart=function() return not locked end,
                        onFinish=function(target) assert(target==f); finishes=finishes+1 end,
                    })
                    local cursorX,cursorY = 600,300
                    function GetCursorPosition() return cursorX,cursorY end
                    function IsMouseButtonDown() return true end
                    function f:GetResizeBounds() return 300,200,450,350 end
                    function f:GetEffectiveScale() return 2 end
                    local w,h = f:GetWidth(),f:GetHeight()
                    local cx,cy = f:GetCenter()
                    local original = f.points
                    grip.scripts.OnMouseDown(grip,"LeftButton")
                    locked=false
                    grip.scripts.OnMouseDown(grip,"RightButton")
                    assert(not grip.scripts.OnUpdate and finishes==0)
                    grip.scripts.OnMouseDown(grip,"LeftButton")
                    grip.scripts.OnUpdate(grip,.1)
                    assert(f:GetWidth()==w and f:GetHeight()==h and f.points==original, "resize jumped on a stationary press")
                    cursorX,cursorY = 620,280
                    grip.scripts.OnUpdate(grip,.1)
                    assert(f:GetWidth()==w+10 and f:GetHeight()==h+10, "wrong cursor delta")
                    local point,parent,relative,x,y=f:GetPoint()
                    assert(point=="TOPLEFT" and parent==UIParent and relative=="BOTTOMLEFT"
                        and x==cx-w/2 and y==cy+h/2, "opposite corner moved")
                    cursorX,cursorY = 1000,-1000
                    grip.scripts.OnUpdate(grip,.1)
                    assert(f:GetWidth()==450 and f:GetHeight()==350, "maximum bounds ignored")
                    cursorX,cursorY = -1000,1000
                    grip.scripts.OnUpdate(grip,.1)
                    assert(f:GetWidth()==300 and f:GetHeight()==200, "minimum bounds ignored")
                    grip.scripts.OnMouseUp(grip,"LeftButton")
                    grip:FinishSizing()
                    assert(finishes==1 and not grip.scripts.OnUpdate)
                    grip.scripts.OnMouseDown(grip,"LeftButton")
                    grip.scripts.OnHide(grip)
                    assert(finishes==2 and not grip.scripts.OnUpdate)
                    f:Show()
                    local anchor=f.content.points[1]
                    assert((not not f.bazIcon)==(not not icon))
                    local hit=f:SetWindowIcon(123)
                    assert(f.bazIcon.portrait.texture==123 and hit==f:SetWindowIcon(124))
                    if title and style=="standard" then assert(f.NineSlice.layoutName=="HeldBagLayout") end
                    hit.scripts.OnClick(hit,"RightButton")
                    f:SetWindowIcon(nil)
                    if title and style=="standard" then assert(f.NineSlice.layoutName=="ButtonFrameTemplateNoPortrait") end
                    assert(not f.bazIcon:IsShown() and not hit:IsVisible())
                    assert(f.content.points[1]==anchor and f:SetWindowIcon(125)==hit)
                    f:SetCloseShown(true)
                    local x=f.bazClose
                    f:SetCloseShown(false)
                    assert(not x:IsShown())
                    f:SetCloseShown(true)
                    assert(f.bazClose==x and x:IsShown())
                    x.scripts.OnClick(x)
                    assert(not f:IsShown())
                end
            end
        end
    end
    assert(settings==16)
    local clicked
    local bag=host:CreateWindow({icon=123, sideTabs={{id="bank",icon=123,title="Bank"},{id="alt",icon=234,title="Alt",chamfer=true}},
        onSideTabChanged=function(window,id) clicked=id end})
    local sides=bag.bazSideTabs
    local bank,alt=sides.buttons.bank,sides.buttons.alt
    assert(bank.pullArt.texture==123 and #alt.face==10 and bank.restY==47)
    assert(select(4,bank:GetPoint())==0 and alt.restY==47+bank:GetHeight()+2)
    alt.scripts.OnMouseUp(alt,"RightButton",true)
    alt.scripts.OnMouseUp(alt,"LeftButton",false)
    assert(not clicked)
    alt.scripts.OnMouseUp(alt,"LeftButton",true)
    assert(clicked=="alt" and sides.selected=="alt" and alt.SelectedTexture:IsShown() and not bank.SelectedTexture:IsShown())
    bag:SetWindowIcon(nil)
    assert(select(4,bank:GetPoint())==5)
    bank:Hide()
    sides:Layout()
    assert(alt.restY==47)
    bag:SetWindowIcon(123)
    assert(select(4,alt:GetPoint())==0)
    local rightWindow=host:CreateWindow({icon=123})
    local right=host:AttachWindowSideTabs(rightWindow,{},function(_,id) clicked=id end,{side="right"})
    local first=right:AddTab({id="primary",icon=123,title="Primary"})
    local second=right:AddTab({id="secondary",icon=234,title="Secondary"})
    right:SetVisible({"primary","secondary"})
    assert(first:GetPoint()=="TOPLEFT" and select(3,first:GetPoint())=="TOPRIGHT")
    assert(first.pullArt==first.Icon and rightWindow.clamp[2]>0)
    right:SetEnabled("secondary",false,"Locked")
    assert(second.tooltipText=="Locked" and second.pullArt.desaturated)
    clicked=nil
    second.scripts.OnMouseUp(second,"LeftButton",true)
    assert(not clicked)
    right:SetVisible({"primary"})
    assert(first:IsShown() and not second:IsShown())
    right:SetVisible({})
    assert(not first:IsShown() and rightWindow.clamp[2]==0)
    local changes=0
    local f=host:CreateWindow({width=300,tabs={{id="one",name="General"},{id="two",name="Trainers"}},
        footerHeight=30, onTabChanged=function(w,key,page)
            assert(page==w.tabPages[key] and page:IsShown())
            changes=changes+1
        end})
    assert(f.bazGame==f.NineSlice and f.bazClose and f.footer and f.divider)
    assert(f.selectedTab=="one" and f.tabButtons.one.line:IsShown() and not f.tabPages.two:IsShown())
    f.tabButtons.two.scripts.OnClick()
    assert(changes==1 and f.selectedTab=="two" and not f.tabPages.one:IsShown())
    assert(not f:SelectTab("missing") and f:SelectTab("two") and changes==1)
    f:SetSize(160,160)
    local last=f.tabButtons.two
    assert(last.points[1][4]+last:GetWidth()<=160-28)
    f:SetCloseShown(false)
    f:SetWindowIcon(123)
    assert(f.tabButtons.one.points[1][4]>=40)
    assert(host:AttachGameFrame(f,.61)==f.bazGame and f.bg:GetAlpha()==.61)
    local edge=f:CreateTexture()
    edge.GetTextureFileID=function() return 8069118 end
    local d=host:CreateWindowDivider(f,edge)
    assert(d:GetHeight()==8 and d.coords[3]==71/190)
    edge.GetTexCoord=function() return 0,1/256,0,151/256,1,1/256,1,151/256 end
    edge.GetTextureFileID=function() return 2406987 end
    local grey=host:CreateWindowDivider(f,edge)
    assert(grey:GetHeight()==10 and math.abs(grey.coords[3]-66/256)<.001)
    assert(host:CreateWindowDivider(f,f:CreateTexture()):GetHeight()==2)
    local thin=host:CreateWindow({style="thin",borderScale=.75})
    assert(thin.bazBorder:Draw()==3 and thin.bazBorder.fillAlpha==.97)
    assert(not thin.bazClose and not thin.bazIcon and not rawget(thin,"TitleText"))
    local captioned=host:CreateWindow({style="thin", title="Copy chat",close=false})
    assert(captioned.TitleText:GetText()=="Copy chat" and not captioned.bazClose)
    local panel=host:CreateWindow({titleBar=false})
    assert(not panel.bazClose and not panel.bazIcon and not rawget(panel,"TitleText"))
    assert(panel.bazGame==panel.NineSlice and panel.bazGame.bazTitleBar==false)
    local widget=getmetatable(UIParent)
    function widget:SetVertexOffset(index,x,y)
        self.offsets=self.offsets or {}
        self.offsets[index]={x,y}
    end
    local gold=host:CreateWindow({titleBar=false,width=250,height=150})
    local legacy=host:CreateWindow({style="game",titleBar=false,width=250,height=150})
    assert(legacy.bazGame.TopEdge:GetAtlas()==gold.bazGame.TopEdge:GetAtlas())
    local game=gold.bazGame
    assert(game==gold.NineSlice and game.layoutName=="ButtonFrameTemplateNoPortrait")
    assert(not gold.bazClose and not rawget(gold,"TitleText") and game.bazTitleBar==false)
    assert(game.TopLeftCorner:GetAtlas()==game.BottomLeftCorner:GetAtlas())
    assert(game.TopRightCorner:GetAtlas()==game.BottomRightCorner:GetAtlas())
    assert(game.TopEdge:GetAtlas()==game.BottomEdge:GetAtlas())
    assert(game.TopEdge.coords[2]==1-3/game.BottomEdge:GetHeight() and game.TopEdge.coords[4]==0)
    assert(game.TopEdge:GetHeight()==game.BottomEdge:GetHeight()-3)
    assert(select(4,game.TopLeftCorner:GetPoint())==-8 and select(5,game.TopLeftCorner:GetPoint())==0)
    assert(select(4,game.TopRightCorner:GetPoint())==4 and select(5,game.TopRightCorner:GetPoint())==0)
    local left,right=game.TopLeftCorner,game.TopRightCorner
    local function checkCap(top,vertex,offset)
        local cap=top.bazBevel
        assert(cap:IsShown() and cap.offsets[vertex][1]==offset)
        assert(cap:GetHeight()==math.abs(offset))
        assert(top.offsets[1][2]==-cap:GetHeight() and top.offsets[3][2]==-cap:GetHeight())
        assert(cap.coords[4]==top.coords[2] and cap.coords[8]==top.coords[6])
        local original=vertex==1 and 0 or 1
        assert(math.abs(cap.coords[vertex*2-1]-original-offset/top:GetWidth())<.00001)
    end
    checkCap(left,1,11)
    checkCap(right,3,-7)
    local cap=left.bazBevel
    assert(host:AttachGameFrame(gold,.5,true)==game and game.bazTitleBar)
    assert(not cap:IsShown() and not right.bazBevel:IsShown())
    assert(left.offsets[1][2]==0 and right.offsets[3][2]==0)
    assert(game.TopEdge:GetAtlas()=="_UI-Frame-Metal-EdgeTop" and game.TopEdge.coords[2]==0)
    assert(select(5,game.TopLeftCorner:GetPoint())==16)
    assert(host:AttachGameFrame(gold,.5,false)==game and game.bazTitleBar==false)
    assert(left.bazBevel==cap)
    checkCap(left,1,11)
    checkCap(right,3,-7)
    local moved,closed=0,0
    local f=host:CreateWindow({name="ExampleWindow",help={rows={{"Key","Action"}}},
        onMove=function() moved=moved+1 end,onClose=function(w) closed=closed+1;w:Hide() end})
    assert(f.bazClose and f.bazHelp and UISpecialFrames[#UISpecialFrames]=="ExampleWindow")
    f:Show()
    f.bazHelp.scripts.OnClick()
    assert(f.bazHelp.panel:IsShown())
    f.scripts.OnDragStart()
    f.bazClose.scripts.OnClick(f.bazClose)
    f.scripts.OnHide(f) -- Stub Hide only flips the visibility flag.
    assert(moved==1 and closed==1 and not f:IsShown())
    """)
    print(folder,'standard, thin and tabbed windows, dividers, portrait actions, optional close and help passed')
