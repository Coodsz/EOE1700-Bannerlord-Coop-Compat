#!/usr/bin/env python3
"""Applies the server-side changes to a COPY of Empires of Europe 1700 for the Co-op dedicated server.

Run it on the Europe1700 folder inside <Co-op>\\DedicatedServer\\engine\\Modules (never on your game's own copy).
Changes (verified against Europe1700 v1.4.7.1):
  SubModule.xml
    - BattleArtilleryReworked: tagged DedicatedServerType=none (it is a battle/mission mod; battles run on the clients)
    - ClansResourceAdder, Customizable Clan Tier: DedicatedServerType=none tag removed (campaign logic, must run on the server)
  ModuleData/project.mbproj
    - action_sets.xml and collision_infos.xml entries removed (the server has no animation/collision data for them)
  ModuleData/items/items_guns.xml
    - bs_throwing_bomb stack_amount 2 -> 8 (same as the client module's eoe_coop_items.xslt)
  bin/Win64_Shipping_Server/
    - 6 DLLs + conf_clans_resource_adder.xml copied unchanged from bin/Win64_Shipping_Client (see SERVER_FILES)
Also rename the Prefabs folder to _Prefabs_disabled_on_server (missing models crash the server).

usage: python patch_europe1700_server.py "<Co-op>\\DedicatedServer\\engine\\Modules\\Europe1700"
"""
import os, shutil, sys

# The tested server set (copied unchanged from bin/Win64_Shipping_Client)
SERVER_FILES = ["Bannerlord.EOEPatches.dll", "BattleArtilleryReworked.dll", "ClansResourceAdder.dll",
                "CustomizableClanTier.dll", "Europe1700.dll", "RF_BattleAI.dll", "conf_clans_resource_adder.xml"]

def edit(path, pairs):
    data = open(path, "rb").read()
    for old, new in pairs:
        if data.count(old) != 1:
            if data.count(old) == 0 and (not new or data.count(new) >= 1):
                continue  # already applied
            sys.exit("%s: expected text not found, file not changed:\n%r" % (path, old[:120]))
        data = data.replace(old, new)
    open(path, "wb").write(data)
    print("patched", path)

def main(d):
    edit(os.path.join(d, "SubModule.xml"), [
        (b'<SubModuleClassType value="BattleArtilleryReworked.SubModule" />\r\n      <Tags />',
         b'<SubModuleClassType value="BattleArtilleryReworked.SubModule" />\r\n      <Tags>\r\n        <Tag key="DedicatedServerType" value="none" />\r\n      </Tags>'),
        (b'<SubModuleClassType value="ClansResourceAdder.MySubModule"/>\r\n            <Tags>\r\n                <Tag key="DedicatedServerType" value="none" />',
         b'<SubModuleClassType value="ClansResourceAdder.MySubModule"/>\r\n            <Tags>\r\n                '),
        (b'<SubModuleClassType value="CustomizableClanTier.SubModule"/>\r\n\t\t<Tags>\r\n\t\t\t<Tag key="DedicatedServerType" value="none" />',
         b'<SubModuleClassType value="CustomizableClanTier.SubModule"/>\r\n\t\t<Tags>\r\n\t\t\t'),
    ])
    edit(os.path.join(d, "ModuleData", "project.mbproj"), [
        (b'  <file id="soln_action_sets" name="ModuleData/action_sets.xml" type="action_set" />\r\n', b''),
        (b'  <file id="soln_collision_infos" name="ModuleData/collision_infos.xml" type="collision_infos" />\r\n', b''),
    ])
    pm = os.path.join(d, "ModuleData", "project.mbproj")
    data = open(pm, "rb").read()
    if not data.endswith(b"\n"):
        open(pm, "wb").write(data + b"\n")
    edit(os.path.join(d, "ModuleData", "items", "items_guns.xml"), [
        (b'item_holsters="throwing_stone:throwing_stone_2" value="1500" is_merchandise="true">\r\n    <ItemComponent>\r\n      <Weapon weapon_class="Stone" ammo_class="Stone" position="0.02, -.04, 0.01" stack_amount="2"',
         b'item_holsters="throwing_stone:throwing_stone_2" value="1500" is_merchandise="true">\r\n    <ItemComponent>\r\n      <Weapon weapon_class="Stone" ammo_class="Stone" position="0.02, -.04, 0.01" stack_amount="8"'),
    ])
    src = os.path.join(d, "bin", "Win64_Shipping_Client"); dst = os.path.join(d, "bin", "Win64_Shipping_Server")
    os.makedirs(dst, exist_ok=True)
    for f in SERVER_FILES:
        shutil.copy2(os.path.join(src, f), dst)
    print("DLLs copied to", dst)
    p = os.path.join(d, "Prefabs")
    if os.path.isdir(p):
        os.rename(p, os.path.join(d, "_Prefabs_disabled_on_server")); print("Prefabs renamed")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
