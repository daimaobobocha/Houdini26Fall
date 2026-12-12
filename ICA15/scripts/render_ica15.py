import hou, os, time, traceback
ROOT=hou.expandString('$HIP')
log=open(ROOT+'/render/progress.txt','w',buffering=1)
rop=hou.node('/out/flipbook_textures1')
rop.setParms({'frange1':90,'frange2':170,'gridsizex':9,'gridsizey':9,'frameresx':512,'frameresy':512,'interdir':'$HIP/render/intermediate/','outputtomplay':0,'warmuptime':.5})
hou.hipFile.save()
try:
    mod=rop.hdaModule()
    for name,func in [('color',mod.renderFinalColor),('non_emissive',mod.renderNonEmissiveColor),('directional',mod.renderMDC),('normals',mod.renderSurfaceNormal),('motion',mod.renderMotionVector)]:
        log.write('START '+name+' '+time.strftime('%H:%M:%S')+'\n')
        func(rop)
        log.write('DONE '+name+' '+time.strftime('%H:%M:%S')+'\n')
    log.write('START export\n')
    mod.exportAll(rop)
    log.write('EXPORT_COMPLETE\n')
    hou.setFrame(120)
    hou.hipFile.save()
except:
    log.write(traceback.format_exc())
finally:log.close()
