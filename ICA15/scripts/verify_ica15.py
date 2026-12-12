import hou, os, json, numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
hou.hipFile.load(ROOT+'/ICA15.hipnc',suppress_save_prompt=True,ignore_load_warnings=True)
report={'scene':hou.hipFile.path(),'frames':[],'errors':[],'nodes':[]}
geo=hou.node('/obj/geo1')
for n in geo.children():
    report['nodes'].append({'name':n.name(),'type':n.type().name(),'inputs':[x.path() for x in n.inputs() if x]})
for frame in range(90,171):
    hou.setFrame(frame)
    cache=geo.node('filecache2')
    g=cache.geometry()
    fields=[p.attribValue('name') for p in g.prims()]
    for required in ['density','temperature','flame','vel.x','vel.y','vel.z']:
        if required not in fields:report['errors'].append('Frame %s missing %s'%(frame,required))
    if cache.errors():report['errors'].append(str(cache.errors()))
    report['frames'].append(frame)
samples=[(float(x),float(y),float(z)) for z in np.linspace(-2,2,9) for y in np.linspace(-1,28,60) for x in np.linspace(-3,3,13)]
def data(frame):
    hou.setFrame(frame)
    ps=geo.node('filecache2').geometry().prims()
    return np.array([[p.sample(pos) for pos in samples] for p in ps if p.attribValue('name') in ['density','flame']])
values={f:data(f) for f in [90,91,169,170]}
report['loop_mean_absolute_differences']={str(a)+'_'+str(b):float(np.abs(values[a]-values[b]).mean()) for a,b in [(90,91),(169,170),(170,90)]}
hou.setFrame(120)
for n in [geo.node('pyrobakevolume1'),geo.node('filecache1'),geo.node('filecache2')]:
    n.cook(force=True)
    if n.errors():report['errors'].append({n.path():n.errors()})
rop=hou.node('/out/flipbook_textures1')
report['export_settings']={k:rop.evalParm(k) for k in ['frange1','frange2','frameresx','frameresy','gridsizex','gridsizey','camerapath','bakevolpath1']}
report['texture_files']=[{'name':x,'bytes':os.path.getsize(ROOT+'/textures/'+x)} for x in os.listdir(ROOT+'/textures')]
with open(ROOT+'/verification.json','w') as f:json.dump(report,f,indent=2)
print(json.dumps({k:v for k,v in report.items() if k not in ['nodes','frames']}),flush=True)
print('VALIDATED_FRAMES',len(report['frames']),flush=True)
assert not report['errors'],report['errors']
