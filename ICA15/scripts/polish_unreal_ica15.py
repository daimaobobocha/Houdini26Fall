import unreal as ue,json
M=ue.MaterialEditingLibrary
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
named={a.get_actor_label():a for a in actors.get_all_level_actors()}
named['ICA15_Flipbook_Plane'].set_actor_rotation(ue.Rotator(roll=90,pitch=0,yaw=-90),False)
named['ICA15_KeyLight'].set_actor_rotation(ue.Rotator(pitch=-50,yaw=-30,roll=0),False)
text_path='/Game/ICA15/Materials/M_ICA15_Text'
textmat=ue.load_asset(text_path)
if not textmat:textmat=ue.EditorAssetLibrary.duplicate_asset('/Engine/EngineMaterials/DefaultTextMaterialOpaque',text_path)
textmat.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_UNLIT)
node=M.get_material_property_input_node(textmat,ue.MaterialProperty.MP_BASE_COLOR)
M.connect_material_property(node,'RGB',ue.MaterialProperty.MP_EMISSIVE_COLOR)
M.recompile_material(textmat)
for a in named.values():
    if isinstance(a,ue.TextRenderActor):
        c=a.get_component_by_class(ue.TextRenderComponent)
        c.set_text_material(textmat)
        c.set_text_render_color(ue.Color(140,180,200,255))
nc=named['ICA15_Niagara'].get_component_by_class(ue.NiagaraComponent)
nc.reinitialize_system()
samples=[]
for steps in [1,24,55,1,1,1,24]:
    nc.advance_simulation(steps,1/24)
    cache=ue.NiagaraSimCacheFunctionLibrary.create_niagara_sim_cache(nc)
    cache=ue.NiagaraSimCacheFunctionLibrary.capture_niagara_sim_cache_immediate(cache,ue.NiagaraSimCacheCreateParameters(),nc)
    sample={'steps':steps}
    if cache:
        sample['subimages']=list(cache.read_float_attribute('SubImageIndex','NewEmitter'))
        sample['ages']=list(cache.read_float_attribute('Age','NewEmitter'))
    samples.append(sample)
open(ROOT+'/unreal/simulation.json','w').write(json.dumps(samples,indent=2))
ue.EditorAssetLibrary.save_directory('/Game/ICA15',only_if_is_dirty=False,recursive=True)
ue.get_editor_subsystem(ue.LevelEditorSubsystem).save_current_level()
ue.AutomationLibrary.take_high_res_screenshot(1600,900,ROOT+'/unreal/ICA15_Unreal_v3.png',camera=named['ICA15_Camera'])
