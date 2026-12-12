import unreal as ue,os,json,traceback,time
ROOT=os.path.abspath(os.path.join(ue.Paths.project_dir(),'..','ICA15')).replace('\\','/')
BASE='/Game/ICA15'
TOOLS=ue.AssetToolsHelpers.get_asset_tools()
M=ue.MaterialEditingLibrary
REPORT={'stage':'importing','created':[]}
def progress(stage,**kwargs):
    REPORT.update(stage=stage,**kwargs)
    with open(ROOT+'/unreal/build.json','w') as f:json.dump(REPORT,f,indent=2,default=str)
    ue.log('ICA15 '+stage)
def asset(name,folder,cls,factory):
    path=BASE+'/'+folder+'/'+name
    obj=ue.load_asset(path)
    if obj:return obj
    obj=TOOLS.create_asset(name,BASE+'/'+folder,cls,factory)
    if obj is None:raise RuntimeError('Cannot create '+path)
    REPORT['created'].append(path)
    return obj
def expr(mat,cls,x=0,y=0,**props):
    n=M.create_material_expression(mat,cls,x,y)
    for k,v in props.items():n.set_editor_property(k,v)
    return n
def link(a,out,b,slot):
    if not M.connect_material_expressions(a,out,b,slot):raise RuntimeError('Material connection '+slot)
def scalar(mat,name,value,x,y):
    return expr(mat,ue.MaterialExpressionScalarParameter,x,y,parameter_name=name,default_value=value)
def constant(mat,value,x=0,y=0):return expr(mat,ue.MaterialExpressionConstant,x,y,r=value)
def op(mat,cls,a,b=None,x=0,y=0):
    n=expr(mat,cls,x,y);link(a,'',n,'A' if b else '')
    if b:link(b,'',n,'B')
    return n

tasks=[]
for key in ['FC','EC','MDC1','MDC2','MVN']:
    t=ue.AssetImportTask()
    for k,v in {'filename':ROOT+'/textures/ICA15_'+key+'.exr','destination_path':BASE+'/Textures','destination_name':'T_ICA15_'+key,'automated':True,'replace_existing':False,'save':True}.items():t.set_editor_property(k,v)
    if not ue.EditorAssetLibrary.does_asset_exist(BASE+'/Textures/T_ICA15_'+key):tasks.append(t)
if tasks:TOOLS.import_asset_tasks(tasks)
for key in ['FC','EC','MDC1','MDC2','MVN']:
    tex=ue.load_asset(BASE+'/Textures/T_ICA15_'+key)
    if not tex:raise RuntimeError('Missing imported '+key)
    tex.set_editor_property('srgb',False)
    tex.set_editor_property('compression_settings',ue.TextureCompressionSettings.TC_HDR)
    tex.set_editor_property('mip_gen_settings',ue.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property('never_stream',True)
    tex.set_editor_property('address_x',ue.TextureAddress.TA_CLAMP)
    tex.set_editor_property('address_y',ue.TextureAddress.TA_CLAMP)
    ue.EditorAssetLibrary.save_loaded_asset(tex)
texture=ue.load_asset(BASE+'/Textures/T_ICA15_FC')
progress('materials')
materials={}
for kind in ['Plane','Niagara']:
    mat=asset('M_ICA15_'+kind,'Materials',ue.Material,ue.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    mat.set_editor_property('blend_mode',ue.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('two_sided',True)
    mat.set_editor_property('disable_depth_test',False)
    if kind=='Plane':
        tm=expr(mat,ue.MaterialExpressionTime,-1300,-200)
        fps=scalar(mat,'FramesPerSecond',24,-1300,-80)
        mul=op(mat,ue.MaterialExpressionMultiply,tm,fps,-1100,-200)
        floor=expr(mat,ue.MaterialExpressionFloor,-950,-200);link(mul,'',floor,'')
        total=constant(mat,81,-1100,100)
        frame=op(mat,ue.MaterialExpressionFmod,floor,total,-800,-200)
        nine=constant(mat,9,-800,150)
        column=op(mat,ue.MaterialExpressionFmod,frame,nine,-600,-240)
        rowdiv=op(mat,ue.MaterialExpressionDivide,frame,nine,-600,-80)
        row=expr(mat,ue.MaterialExpressionFloor,-450,-80);link(rowdiv,'',row,'')
        coord=op(mat,ue.MaterialExpressionAppendVector,column,row,-280,-200)
        uv=expr(mat,ue.MaterialExpressionTextureCoordinate,-400,180)
        combined=op(mat,ue.MaterialExpressionAdd,uv,coord,-100,-40)
        scaled=op(mat,ue.MaterialExpressionDivide,combined,nine,80,-40)
        sample=expr(mat,ue.MaterialExpressionTextureSampleParameter2D,250,-40,texture=texture,parameter_name='FlipbookTexture',sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        link(scaled,'',sample,'UVs')
    else:
        sample=expr(mat,ue.MaterialExpressionParticleSubUV,-450,-100,texture=texture,blend=True,sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        mat.set_editor_property('used_with_niagara_sprites',True)
    brightness=scalar(mat,'Brightness',1,250,250)
    color=expr(mat,ue.MaterialExpressionMultiply,560,-40)
    link(sample,'RGB',color,'A');link(brightness,'',color,'B')
    M.connect_material_property(color,'',ue.MaterialProperty.MP_EMISSIVE_COLOR)
    M.connect_material_property(sample,'A',ue.MaterialProperty.MP_OPACITY)
    M.layout_material_expressions(mat);M.recompile_material(mat)
    materials[kind]=mat
    inst=asset('MI_ICA15_'+kind,'Materials',ue.MaterialInstanceConstant,ue.MaterialInstanceConstantFactoryNew())
    M.set_material_instance_parent(inst,mat)
    M.set_material_instance_scalar_parameter_value(inst,'Brightness',1)
    materials[kind+'Instance']=inst
ue.EditorAssetLibrary.save_directory(BASE,only_if_is_dirty=False,recursive=True)
progress('niagara')
FX=ue.FXConverterUtilitiesLibrary
sys=asset('NS_ICA15_Fire','Niagara',ue.NiagaraSystem,ue.NiagaraSystemFactoryNew())
ctx=FX.create_system_conversion_context(sys)
em=ctx.add_empty_emitter('NewEmitter')
em.set_local_space(True)
E=ue.ScriptExecutionCategory
def module(name,path,stage,version=None):
    args=ue.CreateScriptContextArgs(FX.create_asset_data(path),version) if version else ue.CreateScriptContextArgs(FX.create_asset_data(path))
    return em.find_or_add_module_script(name,args,stage)
def param(mod,name,value):
    if not mod.set_parameter(name,value):raise RuntimeError('Niagara parameter not found: '+name)
state=module('EmitterState','/Niagara/Modules/Emitter/EmitterState.EmitterState',E.EMITTER_UPDATE,[1,0])
param(state,'Life Cycle Mode',FX.create_script_input_enum('/Niagara/Enums/ENiagaraEmitterLifeCycleMode.ENiagaraEmitterLifeCycleMode','Self'))
param(state,'Loop Behavior',FX.create_script_input_enum('/Niagara/Enums/ENiagara_EmitterStateOptions.ENiagara_EmitterStateOptions','Infinite'))
param(state,'Loop Duration',FX.create_script_input_float(81/24))
burst=module('SpawnBurst','/Niagara/Modules/Emitter/SpawnBurst_Instantaneous.SpawnBurst_Instantaneous',E.EMITTER_UPDATE)
param(burst,'Spawn Count',FX.create_script_input_int(1))
param(burst,'Spawn Time',FX.create_script_input_float(0))
init=module('InitializeParticle','/Niagara/Modules/Spawn/Initialization/V2/InitializeParticle.InitializeParticle',E.PARTICLE_SPAWN)
param(init,'Lifetime',FX.create_script_input_float(81/24+0.0001))
em.set_parameter_directly('Particles.SpriteSize',FX.create_script_input_vec2(ue.Vector2D(680,680)),E.PARTICLE_SPAWN)
module('ParticleState','/Niagara/Modules/Update/Lifetime/ParticleState.ParticleState',E.PARTICLE_UPDATE,[1,1])
# Sub-image selection follows particle lifetime; the renderer samples a true 9x9 atlas.
multargs=ue.CreateScriptContextArgs(FX.create_asset_data('/Niagara/DynamicInputs/Multiply/Multiply_Float.Multiply_Float'))
mult=FX.create_script_context(multargs)
param(mult,'A',FX.create_script_input_linked_parameter('Particles.NormalizedAge',ue.NiagaraScriptInputType.FLOAT))
param(mult,'B',FX.create_script_input_float(81))
em.set_parameter_directly('Particles.SubImageIndex',FX.create_script_input_dynamic(mult,ue.NiagaraScriptInputType.FLOAT),E.PARTICLE_UPDATE)
renderer=ue.NiagaraSpriteRendererProperties()
renderer.set_editor_property('material',materials['NiagaraInstance'])
renderer.set_editor_property('sub_image_size',ue.Vector2D(9,9))
renderer.set_editor_property('sub_image_blend',True)
renderer.set_editor_property('facing_mode',ue.NiagaraSpriteFacingMode.FACE_CAMERA)
em.add_renderer('SpriteRenderer',renderer)
ctx.finalize()
ue.EditorAssetLibrary.save_loaded_asset(sys)
progress('level')
level=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
map_path=BASE+'/ICA15_Demo'
assert level.new_level(map_path)
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
def spawn(cls,name,xyz,rot=(0,0,0)):
    a=actors.spawn_actor_from_class(cls,ue.Vector(*xyz),ue.Rotator(pitch=rot[0],yaw=rot[1],roll=rot[2]))
    a.set_actor_label(name);return a
def solid(name,color,metal=0,rough=.6):
    mat=asset(name,'Materials',ue.Material,ue.MaterialFactoryNew());M.delete_all_material_expressions(mat)
    n=expr(mat,ue.MaterialExpressionConstant3Vector,constant=ue.LinearColor(*color,1))
    M.connect_material_property(n,'',ue.MaterialProperty.MP_BASE_COLOR)
    n=constant(mat,rough);M.connect_material_property(n,'',ue.MaterialProperty.MP_ROUGHNESS)
    n=constant(mat,metal);M.connect_material_property(n,'',ue.MaterialProperty.MP_METALLIC)
    M.recompile_material(mat);return mat
floor_mat=solid('M_ICA15_Floor',(.025,.035,.05))
ped_mat=solid('M_ICA15_Platform',(.08,.12,.16),.25)
def mesh(name,path,xyz,scale,mat,rot=(0,0,0)):
    a=spawn(ue.StaticMeshActor,name,xyz,rot)
    a.static_mesh_component.set_static_mesh(ue.load_asset(path))
    a.static_mesh_component.set_material(0,mat)
    a.set_actor_scale3d(ue.Vector(*scale))
    return a
mesh('ICA15_Floor','/Engine/BasicShapes/Cube.Cube',(0,0,-35),(24,24,.5),floor_mat)
for y in [-300,300]:mesh('ICA15_Platform','/Engine/BasicShapes/Cylinder.Cylinder',(0,y,0),(1.6,1.6,.3),ped_mat)
na=spawn(ue.NiagaraActor,'ICA15_Niagara',(0,-300,310))
nc=na.get_component_by_class(ue.NiagaraComponent);nc.set_asset(sys);nc.activate(True)
plane=mesh('ICA15_Flipbook_Plane','/Engine/BasicShapes/Plane.Plane',(0,300,310),(6.8,6.8,6.8),materials['PlaneInstance'],(0,-90,90))
plane.static_mesh_component.set_cast_shadow(False)
def label(name,text,xyz,size=30):
    a=spawn(ue.TextRenderActor,name,xyz,(0,0,0));c=a.get_component_by_class(ue.TextRenderComponent)
    c.set_text(text);c.set_world_size(size)
    c.set_horizontal_alignment(ue.HorizTextAligment.EHTA_CENTER)
    c.set_text_render_color(ue.Color(200,220,235,255));return a
label('ICA15_Title','ICA15  |  FIRE FLIPBOOK',(0,0,790),48)
label('ICA15_Niagara_Label','NIAGARA',(0,-300,700),34)
label('ICA15_Plane_Label','FLIPBOOK MATERIAL',(0,300,700),34)
label('ICA15_Niagara_Detail','CAMERA-FACING SPRITE',(0,-300,655),20)
label('ICA15_Plane_Detail','ANIMATED PLANE',(0,300,655),20)
key=spawn(ue.DirectionalLight,'ICA15_KeyLight',(0,0,1500),(-50,-30,0))
key.get_component_by_class(ue.DirectionalLightComponent).set_intensity(3)
fill=spawn(ue.SkyLight,'ICA15_Ambient',(0,0,1000))
sc=fill.get_component_by_class(ue.SkyLightComponent)
sc.set_editor_property('source_type',ue.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
sc.set_cubemap(ue.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap.DaylightAmbientCubemap'))
sc.set_intensity(.6)
pp=spawn(ue.PostProcessVolume,'ICA15_Exposure',(0,0,0));pp.set_editor_property('unbound',True)
ps=pp.get_editor_property('settings')
for k,v in [('override_auto_exposure_method',True),('auto_exposure_method',ue.AutoExposureMethod.AEM_MANUAL),('override_auto_exposure_bias',True),('auto_exposure_bias',0.0),('override_auto_exposure_apply_physical_camera_exposure',True),('auto_exposure_apply_physical_camera_exposure',False),('override_bloom_intensity',True),('bloom_intensity',.25)]:ps.set_editor_property(k,v)
pp.set_editor_property('settings',ps)
CAMERA=spawn(ue.CameraActor,'ICA15_Camera',(1700,0,480))
rotation=ue.MathLibrary.find_look_at_rotation(CAMERA.get_actor_location(),ue.Vector(0,0,380))
CAMERA.set_actor_rotation(rotation,False)
CAMERA.get_component_by_class(ue.CameraComponent).set_editor_property('field_of_view',52)
spawn(ue.PlayerStart,'ICA15_PlayerStart',(1650,0,480),(rotation.pitch,rotation.yaw,rotation.roll))
ue.EditorLevelLibrary.set_level_viewport_camera_info(CAMERA.get_actor_location(),rotation)
actors.set_selected_level_actors([])
ue.EditorAssetLibrary.save_directory(BASE,only_if_is_dirty=False,recursive=True)
assert level.save_current_level()
progress('complete',map=map_path,niagara=sys.get_path_name(),plane_material=materials['Plane'].get_path_name(),frames=81,fps=24)
