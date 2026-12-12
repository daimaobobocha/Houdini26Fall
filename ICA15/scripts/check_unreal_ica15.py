import unreal as ue,os,json,time
ROOT=os.path.abspath(os.path.join(ue.Paths.project_dir(),'..','ICA15')).replace('\\','/')
level=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
assert level.load_level('/Game/ICA15/ICA15_Demo')
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
named={a.get_actor_label():a for a in actors.get_all_level_actors()}
cam=named['ICA15_Camera']
nc=named['ICA15_Niagara'].get_component_by_class(ue.NiagaraComponent)
nc.set_force_solo(True)
nc.reinitialize_system()
nc.advance_simulation(45,1/24)
ue.EditorLevelLibrary.set_level_viewport_camera_info(cam.get_actor_location(),cam.get_actor_rotation())
report={'map_reopened':True,'actor_count':len(named),'niagara_asset':nc.get_asset().get_path_name(),'plane_material':named['ICA15_Flipbook_Plane'].static_mesh_component.get_material(0).get_path_name()}
for name in ['NiagaraSimCache','NiagaraSimCacheFunctionLibrary']:
    cls=getattr(ue,name,None)
    report[name+'_methods']=[x for x in dir(cls) if not x.startswith('_')] if cls else []
report['niagara_methods']=[x for x in dir(nc) if any(k in x for k in ['tick','age','active','compile','render','cache'])]
with open(ROOT+'/unreal/validation.json','w') as f:json.dump(report,f,indent=2)
ue.AutomationLibrary.take_high_res_screenshot(1600,1100,ROOT+'/unreal/ICA15_Unreal.png',camera=cam)
