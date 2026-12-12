import hou,os,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
hou.hipFile.load(ROOT+'/ICA15.hipnc',suppress_save_prompt=True,ignore_load_warnings=True)
rop=hou.node('/out/flipbook_textures1')
print('CHANNELS',list(zip(rop.parm('tex2_a').menuItems(),rop.parm('tex2_a').menuLabels())),flush=True)
rop.allowEditingOfContents()
rop.parm('renderer_d').set(0)
# The installed Education license writes picnc rather than pic.
# Use those original files directly, preserving their license watermark.
for n in rop.allSubChildren():
    for p in n.parms():
        if p.parmTemplate().type()!=hou.parmTemplateType.String:continue
        if not p.name().startswith('filename'):continue
        path=p.evalAsString()
        alternate=path.replace('.pic.gz','.picnc.gz')
        if path!=alternate and os.path.isfile(alternate):
            p.deleteAllKeyframes()
            p.set('$HIP/render/intermediate/'+os.path.basename(alternate))
# Depth is an optional OpenGL ROP pass that crashes in this H22 build.
# Use its emissive opacity instead of an unavailable depth channel.
rop.parm('tex2_a').set(11)
rop.parm('output_tex2').set('$HIP/textures/ICA15_EC.exr')
hou.hipFile.save()
for i in range(1,6):
    n=rop.node('channel_pack/ROP_TEX'+str(i))
    print('EXPORT',i,n.path(),flush=True)
    n.render()
    print('EXPORTED',i,flush=True)
hou.hipFile.save()
