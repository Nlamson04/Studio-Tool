"""Offline regression tests. Run from root: python -m tests.smoke."""
import json, tempfile, wave, zipfile, struct, hashlib, io
from pathlib import Path
import numpy as np
from PIL import Image
from studio import app, visual, audio, mesh, comfy, upstream

def glb(path):
    raw=path.read_bytes(); magic,version,length=struct.unpack_from('<4sII',raw); assert magic==b'glTF' and version==2 and length==len(raw); n,kind=struct.unpack_from('<I4s',raw,12); assert kind==b'JSON'; j=json.loads(raw[20:20+n]); b=raw[28+n:]; assert len(b)==j['buffers'][0]['byteLength']
    for a in j['accessors']:
        v=j['bufferViews'][a['bufferView']]; assert v['byteOffset']+v['byteLength']<=len(b)
        if 'min' in a: assert all(x<=y for x,y in zip(a['min'],a['max']))
    for m in j['meshes']:
        for p in m['primitives']:
            a=j['accessors'][p['indices']]; v=j['bufferViews'][a['bufferView']]; idx=np.frombuffer(b[v['byteOffset']:v['byteOffset']+v['byteLength']],dtype='<u4'); assert len(idx)%3==0 and max(idx)<j['accessors'][p['attributes']['POSITION']]['count']
    return j

def check(folder,mod):
    assert (folder/'manifest.json').is_file(); z=zipfile.ZipFile(folder/'assets.zip'); assert z.testzip() is None and 'manifest.json' in z.namelist() and 'reference.png' not in z.namelist(); z.close()
    for p in folder.rglob('*.png'):
        with Image.open(p) as im: im.verify()
    for p in folder.rglob('*.wav'):
        with wave.open(str(p),'rb') as w: assert w.getframerate()==48000 and w.getsampwidth()==3 and w.getnchannels()==2 and w.getnframes()>0
    if mod in ('3d','combo','animation','cutscene'):
        j=glb(folder/'asset.glb'); assert j['meshes']
        if mod!='3d': assert j.get('animations')
        if mod=='cutscene': assert j.get('cameras')
    if mod=='combo':
        t=json.loads((folder/'timeline.json').read_text()); assert len(t['events'])==4
        for e in t['events']:
            assert 0<=e['time']<t['duration']
            for k in ('vfx','sprite','spriteMeta','sfx','preview'): assert (folder/e[k]).is_file()
            assert json.loads((folder/e['spriteMeta']).read_text())['frames']>0
    if mod=='sfx':
        p=json.loads((folder/'sfx-recipe.json').read_text()); assert all(m['clippedSamples']==0 and m['peakSampleDbFS']<=-1.49 for m in p['measurements']); assert len(list((folder/'sfx-stems').glob('*.wav')))==5
    if mod in ('vfx','sprite'):
        p=next(folder.glob('*.png')) if mod=='sprite' else folder/'effect.png'; im=Image.open(p); assert im.mode=='RGBA'; assert im.getchannel('A').getextrema()[0]==0 and im.getchannel('A').getextrema()[1]>100

def main():
    with tempfile.TemporaryDirectory() as td:
        root=Path(td); spec={'size':256,'frames':8,'duration':1.0,'variants':2,'seed':7}; ref=root/'ref.png'; Image.new('RGB',(160,160),(215,52,30)).save(ref)
        for mod in ('vfx','sfx','texture','sprite','material','combo','music','3d','animation','cutscene'):
            folder=root/mod; folder.mkdir(); app.generate(folder,{**spec,'module':mod},settings={}); check(folder,mod); print('PASS',mod)
        for kind in visual.EFFECTS:
            im=visual.effect_image(128,'fire',kind,2); assert im.getchannel('A').getextrema()[1]>30
        for m in mesh.MODELS:
            folder=root/m; folder.mkdir(); mesh.generate(folder,app.spec_from({**spec,'model':m}),visual.PALETTES['ice'],'animation'); glb(folder/'asset.glb')
        print('PASS all VFX and mesh presets')
        for m in visual.MATERIALS:
            folder=root/('mat-'+m); folder.mkdir(); s=app.spec_from({**spec,'material':m}); visual.material(folder,s,visual.PALETTES['fire'],ref); assert (folder/'orm.png').is_file()
        print('PASS all material presets, reference mirror')
        s=app.spec_from({**spec,'module':'image','checkpoint':'test.safetensors','prompt':'arcane sword'}); graph=comfy.builtin_graph(s,None,'test'); assert graph['5']['inputs']['latent_image']==['4',0]; assert comfy.builtin_graph(s,'ref.png','test')['8']['inputs']['image']=='ref.png'; assert upstream.project(app.spec_from(spec))['schema']=='sound-effects/1'
        try: app.spec_from({'size':999})
        except ValueError: pass
        else: raise AssertionError('Invalid resolution accepted')
        print('PASS spec validation and offline adapter graph/schema construction')
        a=root/'repeat1';b=root/'repeat2';a.mkdir();b.mkdir();s=app.spec_from({**spec,'module':'sfx'}); audio.render(a,s);audio.render(b,s); assert hashlib.sha256((a/'sfx-01.wav').read_bytes()).digest()==hashlib.sha256((b/'sfx-01.wav').read_bytes()).digest(); print('PASS deterministic WAV')
    print('ALL OFFLINE TESTS PASSED')
if __name__=='__main__': main()
