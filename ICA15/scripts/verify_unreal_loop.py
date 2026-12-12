import unreal as ue,json
named={a.get_actor_label():a for a in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()}
nc=named['ICA15_Niagara'].get_component_by_class(ue.NiagaraComponent)
nc.set_force_solo(True);nc.reinitialize_system()
rows=[]
for i in range(244):
    nc.advance_simulation(1,1/24)
    cache=ue.NiagaraSimCacheFunctionLibrary.create_niagara_sim_cache(nc)
    cache=ue.NiagaraSimCacheFunctionLibrary.capture_niagara_sim_cache_immediate(cache,ue.NiagaraSimCacheCreateParameters(),nc)
    values=list(cache.read_float_attribute('SubImageIndex','NewEmitter')) if cache else []
    rows.append({'frame':i+1,'count':len(values),'subimages':values})
report={'asset':nc.get_asset().get_path_name(),'tested_frames':len(rows),'empty_frames':[r['frame'] for r in rows if r['count']==0],'overlap_frames':[r['frame'] for r in rows if r['count']>1],'samples':rows}
open(ROOT+'/unreal/loop_validation.json','w').write(json.dumps(report,indent=2))
ue.AutomationLibrary.take_high_res_screenshot(1600,900,ROOT+'/unreal/ICA15_Unreal_v5.png',camera=named['ICA15_Camera'])
