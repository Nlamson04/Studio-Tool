"""SFX Skill integration using documented sound-effects/1 schema and CLI.
Requires separately fetched upstream code; do not install or download samples implicitly.
"""
import subprocess,sys
from pathlib import Path
from .visual import save_json

def project(spec):
    kind=spec['kind']; d=spec['duration']; base={'shadow':120,'fire':220,'ice':440,'holy':520,'nature':280,'arcane':330,'lightning':390,'blood':150,'water':260}[spec['style']]; impact=kind in ('impact','spark'); rise=kind in ('ring','portal','aura'); dur=max(.25,d); attack=min(.045,dur*.12)
    def layer(source,length,gain,attack,decay,**kw): return {'source':source,'start':0,'length':length,'gain_db':gain,'env':{'attack':attack,'decay':decay},**kw}
    layers=[layer({'type':'noise','color':'white'},min(.18,dur),-7,.003,min(.15,dur*.8),filter={'type':'highpass','cutoff':1800},spread=.4),layer({'type':'osc','wave':'sine'},dur,-9,attack,dur-attack,pitch=[[0,base*.5 if rise else base],[dur,base*1.8 if rise else base*.36]]),layer({'type':'osc','wave':'sine'},dur,-8 if impact else -14,.008,dur-.008,pitch=[[0,85],[dur,35]]),layer({'type':'noise','color':'pink'},dur,-13,attack,dur-attack,filter={'type':'bandpass','cutoff':800 if impact else 2200,'q':.707},spread=.5),layer({'type':'fm','ratio':1.5,'index':1.1},dur,-17,attack,dur-attack,pitch=base*1.5)]
    return {'schema':'sound-effects/1','title':'FX Studio '+kind+' '+spec['style'],'seed':spec['seed'],'variants':spec['variants'],'channels':2,'sounds':[{'id':'fx_'+kind,'category':'impact' if impact else 'magic','layers':layers,'vary':{'pitch_cents':22,'gain_db':1.2},'chain':{'fade':{'out':.015}},'notes':spec['prompt'][:500]}]}

def render(folder,spec,skill_file,progress):
    if not skill_file: raise RuntimeError('SFX Skill not installed. Run FETCH-TOOLS.bat sfx-skill or set sfx_root in config.json.')
    script=Path(skill_file).parent/'scripts'/'sfx.py'
    if not script.is_file(): raise RuntimeError('SFX Skill CLI scripts/sfx.py not found.')
    p=folder/'sfx-project.json'; save_json(p,project(spec)); target=folder/'sfx-render'; log=folder/'sfx-upstream.log'
    with log.open('wb') as f:
        for command in [['doctor'],['validate',str(p)],['render',str(p),'--output',str(target)]]:
            progress('SFX Skill: '+command[0],.35 if command[0]!='render' else .55)
            result=subprocess.run([sys.executable,str(script),*command],cwd=folder,stdout=f,stderr=subprocess.STDOUT,timeout=900)
            if result.returncode: raise RuntimeError('Upstream SFX '+command[0]+' failed. See sfx-upstream.log.')
    if not list(target.rglob('*.wav')): raise RuntimeError('SFX Skill produced no WAV; see log.')
