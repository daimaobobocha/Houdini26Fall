import hou, os, time, json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
for path in ['cache/source','cache/loop','textures','preview','render/intermediate']:
    os.makedirs(ROOT+'/'+path,exist_ok=True)
hou.hipFile.clear(suppress_save_prompt=True)
hou.hipFile.setName(ROOT+'/ICA15.hipnc')
hou.putenv('JOB',ROOT)
hou.setFps(24)
hou.playbar.setFrameRange(1,171)
hou.playbar.setPlaybackRange(90,170)
hou.setFrame(1)

def create(parent,typ,prev=None,parms=None):
    n=parent.createNode(typ)
    if prev is not None:n.setInput(0,prev)
    if parms:
        for key,val in parms.items():
            p=n.parm(key)
            if p is None:raise ValueError(n.path()+' missing '+key)
            p.deleteAllKeyframes();p.set(val)
    return n

geo=create(hou.node('/obj'),'geo')
quad=create(geo,'labs::quad_sphere_generator::1.1')
mountain=create(geo,'mountain::2.0',quad,{'height':.2})
mountain.parm('offsetx').setExpression('$T * 10',hou.exprLanguage.Hscript)
trail=create(geo,'trail',mountain,{'result':3,'velapproximation':1})
source=create(geo,'pyrosource',trail,{'mode':0,'attributes':4})
for i,a in enumerate([1,2,6,0],1):source.parm('attribute'+str(i)).set(a)
raster=create(geo,'volumerasterizeattributes',source,{'attributes':'burn density temperature v','voxelsize':.1})
solver=create(geo,'pyrosolver',raster,{'divsize':.1,'flames_lifespan':.5,'s_densityscale':.52,'buoyancylift':.5,'enable_turbulence':1,'turbulence':.3,'turbulence_swirlsize':3,'enable_disturbance':1,'enable_shredding':1,'shredding':.03,'shredding_blocksize':3,'cachemaxsize':512})
# Look parameter names changed across versions; select by the installed labels.
for p in solver.parms():
    if p.parmTemplate().label()=='Intensity Scale' and 'scatter' not in p.name():
        p.set(5)
    if p.parmTemplate().label()=='Color Mode':
        try:
            if 'blackbody' in p.menuItems():p.set(p.menuItems().index('blackbody'))
        except:pass
raw=create(geo,'filecache',solver,{'filemethod':1,'file':'$HIP/cache/source/ICA15.$F4.bgeo.sc','f1':1,'f2':171,'f3':1,'missingframe':0})
loop=create(geo,'labs::make_loop::2.1',raw,{'inputtype':0,'start_frame':90,'end_frame':171,'loops':1})
cache=create(geo,'filecache',loop,{'filemethod':1,'file':'$HIP/cache/loop/ICA15.$F4.bgeo.sc','f1':90,'f2':170,'f3':1,'missingframe':0})
bake=create(geo,'pyrobakevolume',cache,{'densityscale':.25,'enablescatter':1,'kscatter':100,'scattercolormode':1,'enablefire':1,'kfire':1,'firecolormode':1,'scatterdotm':1,'firedotm':1,'firek_volumename':'flame','sourcevolume':'flame'})
bake.setDisplayFlag(True);bake.setRenderFlag(True)
geo.layoutChildren()
cam=create(hou.node('/obj'),'cam',parms={'resx':512,'resy':512,'tx':0,'ty':13,'tz':40,'projection':1,'orthowidth':34,'near':.1,'far':100})
light=create(hou.node('/obj'),'hlight',parms={'light_type':7,'light_intensity':1,'light_exposure':1.5,'rx':-65,'ry':45})
light.parmTuple('light_color').set((.075,.1875,.3))
light2=create(hou.node('/obj'),'envlight',parms={'light_intensity':1})
light2.parmTuple('light_color').set((1,.75,.5))
rop=create(hou.node('/out'),'labs::flipbook_textures::1.0',parms={'frange1':90,'frange2':170,'frange3':1,'camerapath':cam.path(),'bakevolpath1':bake.path(),'frameresx':512,'frameresy':512,'gridsizex':9,'gridsizey':9,'interdir':'$HIP/render/intermediate/','outputtomplay':0})
for i,suffix in enumerate(['FC','ECD','MDC1','MDC2','MVN'],1):
    rop.parm('output_tex'+str(i)).set('$HIP/textures/ICA15_'+suffix+'.exr')
hou.node('/obj').layoutChildren();hou.node('/out').layoutChildren()
hou.hipFile.save()
print('SCENE_SAVED',hou.hipFile.path(),flush=True)
start=time.time()
for frame in range(1,172):
    hou.setFrame(frame)
    g=solver.geometry()
    if solver.errors():raise RuntimeError(solver.errors())
    g.saveToFile(ROOT+'/cache/source/ICA15.%04d.bgeo.sc'%frame)
    if frame%10==0 or frame==1:print('SIM',frame,'elapsed',round(time.time()-start,1),'bounds',g.boundingBox(),flush=True)
raw.parm('loadfromdisk').set(1)
hou.hipFile.save()
for frame in range(90,171):
    hou.setFrame(frame)
    g=loop.geometry()
    if loop.errors():raise RuntimeError(loop.errors())
    g.saveToFile(ROOT+'/cache/loop/ICA15.%04d.bgeo.sc'%frame)
    if frame%10==0:print('LOOP',frame,'elapsed',round(time.time()-start,1),flush=True)
cache.parm('loadfromdisk').set(1)
hou.setFrame(120)
bake.cook(force=True)
hou.hipFile.save()
print('COMPLETE',hou.hipFile.path(),flush=True)
