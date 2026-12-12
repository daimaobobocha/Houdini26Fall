import unreal as ue,json
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
named={a.get_actor_label():a for a in actors.get_all_level_actors()}
nc=named['ICA15_Niagara'].get_component_by_class(ue.NiagaraComponent)
# Remove the superseded system created during the initial build.
assert ue.EditorAssetLibrary.delete_asset('/Game/ICA15/Niagara/NS_ICA15_Fire')
system=nc.get_asset()
assert ue.AssetToolsHelpers.get_asset_tools().rename_assets([ue.AssetRenameData(system,'/Game/ICA15/Niagara','NS_ICA15_Fire')])
for key in ['ICA15_Niagara','ICA15_Flipbook_Plane']:
    a=named[key];p=a.get_actor_location();p.z=260;a.set_actor_location(p,False,False)
cam=named['ICA15_Camera']
cam.set_editor_property('auto_activate_for_player',ue.AutoReceiveInput.PLAYER0)
player=named['ICA15_PlayerStart']
player.set_actor_location(cam.get_actor_location(),False,False)
player.set_actor_rotation(cam.get_actor_rotation(),False)
ue.EditorLevelLibrary.set_level_viewport_camera_info(cam.get_actor_location(),cam.get_actor_rotation())
ue.EditorAssetLibrary.save_directory('/Game/ICA15',only_if_is_dirty=False,recursive=True)
level=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
assert level.save_current_level()
assert level.load_level('/Game/ICA15/ICA15_Demo')
named={a.get_actor_label():a for a in actors.get_all_level_actors()}
nc=named['ICA15_Niagara'].get_component_by_class(ue.NiagaraComponent)
nc.set_force_solo(True);nc.reinitialize_system();nc.advance_simulation(36,1/24)
report={'map':'/Game/ICA15/ICA15_Demo','reopened':True,'actors':len(named),'niagara':nc.get_asset().get_path_name(),'plane':named['ICA15_Flipbook_Plane'].static_mesh_component.get_material(0).get_path_name(),'texture':ue.load_asset('/Game/ICA15/Textures/T_ICA15_FC').get_path_name(),'frames':81,'fps':24,'period_seconds':81/24,'camera_auto_player0':str(named['ICA15_Camera'].get_editor_property('auto_activate_for_player'))}
open(ROOT+'/unreal/validation.json','w').write(json.dumps(report,indent=2))
ue.EditorLevelLibrary.set_level_viewport_camera_info(named['ICA15_Camera'].get_actor_location(),named['ICA15_Camera'].get_actor_rotation())
ue.AutomationLibrary.take_high_res_screenshot(1600,900,ROOT+'/unreal/ICA15_Unreal.png',camera=named['ICA15_Camera'])
