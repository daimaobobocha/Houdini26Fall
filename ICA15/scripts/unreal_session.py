import unreal,os,json,traceback,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
os.makedirs(ROOT+'/unreal',exist_ok=True)
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
def task_tick(delta):
    pending=ROOT+'/unreal/pending.py'
    if not os.path.isfile(pending):return
    running=ROOT+'/unreal/running.py'
    os.replace(pending,running)
    try:
        exec(compile(open(running,encoding='utf-8').read(),running,'exec'),globals())
    except Exception:
        error=traceback.format_exc()
        unreal.log_error(error)
        open(ROOT+'/unreal/error.txt','w').write(error)
    finally:
        os.remove(running)
TASK_HANDLE=unreal.register_slate_post_tick_callback(task_tick)
report={'version':unreal.SystemLibrary.get_engine_version(),'converter':hasattr(unreal,'FXConverterUtilitiesLibrary')}
for name in ['NiagaraSystem','NiagaraEmitterConversionContext','NiagaraSystemConversionContext','NiagaraSpriteRendererProperties','FXConverterUtilitiesLibrary']:
    cls=getattr(unreal,name,None)
    report[name]=[x for x in dir(cls) if not x.startswith('_')] if cls else []
with open(ROOT+'/unreal/session.json','w') as f:json.dump(report,f,indent=2)
unreal.log('ICA15 Unreal session ready')
