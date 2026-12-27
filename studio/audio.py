"""Editable layered DSP, original synthesis, 48 kHz / 24 bit PCM."""
import json, math, wave
from pathlib import Path
import numpy as np
from .visual import save_json
RATE=48000
LAYERS=('attack','body','low','texture','tail')

def pcm(path,a,rate=RATE):
    a=np.asarray(a); a=a[:,None] if a.ndim==1 else a
    x=np.round(np.clip(a,-1,1)*8388607).astype('<i4'); bytes3=x.view(np.uint8).reshape(-1,4)[:,:3].copy()
    with wave.open(str(path),'wb') as f: f.setnchannels(a.shape[1]); f.setsampwidth(3); f.setframerate(rate); f.writeframes(bytes3.tobytes())

def metrics(x):
    peak=max(1e-10,float(np.max(abs(x)))); rms=max(1e-10,float(np.sqrt(np.mean(x*x)))); return {'peakSampleDbFS':round(20*math.log10(peak),2),'rmsDbFS':round(20*math.log10(rms),2),'clippedSamples':int(np.sum(abs(x)>=1)),'duration':round(len(x)/RATE,4),'boundaryDelta':float(np.max(abs(x[0]-x[-1])))}

def design(kind,style,seed,duration,intensity,gains=None):
    rng=np.random.default_rng(seed); n=round(RATE*duration); t=np.arange(n)/RATE; p=t/duration; noise=rng.normal(size=n); freqs=np.fft.rfftfreq(n,1/RATE)
    def band(lo,hi):
        filt=(1-np.exp(-(freqs/max(lo,1))**2))*np.exp(-(freqs/hi)**4); a=np.fft.irfft(np.fft.rfft(noise)*filt,n); return a/(np.std(a)+1e-8)
    def sine(f0,f1): return np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*duration)))
    def env(attack,decay): return np.minimum(1,t/max(attack,.001))*np.exp(-t/max(.001,decay))
    airy=band(500,9500); mid=band(110,4200); low_noise=band(25,400); mult={'fire':.84,'ice':1.38,'shadow':.65,'nature':.91,'lightning':1.2,'holy':1.35,'blood':.8,'water':.94}.get(style,1); mult*=rng.uniform(.92,1.08)
    attack=airy*env(.003,.047)*.30; body=sine(260*mult,85*mult)*env(.014,duration*.17)*.33; low=sine(79,32)*env(.007,duration*.24)*.35; texture=mid*env(.035,duration*.22)*.11; tail=(sine(520*mult,300*mult)+.45*sine(782*mult,450*mult))*env(.04,duration*.33)*.07
    if kind in ('slash','beam','lightning'):
        whoosh=np.sin(np.pi*np.clip(p*2.4,0,1))**1.35*np.exp(-p*2); attack=airy*env(.003,.025)*.14; body=(airy*.28+sine(830*mult,180*mult)*.18)*whoosh; low=sine(105,45)*env(.025,duration*.12)*.16; texture=mid*whoosh*.12
        if kind=='lightning': attack+=mid*np.maximum(0,np.sin(2*np.pi*27*t))**8*env(.004,duration*.28)*.20
    elif kind in ('ring','aura','portal'):
        rise=np.sin(np.pi*p)**1.2; attack=airy*env(.015,.07)*.06; body=(sine(110*mult,390*mult)+.36*sine(220*mult,780*mult))*rise*.24; low=sine(55,110)*rise*.22; texture=mid*rise*.08; tail+=sine(660*mult,700*mult)*rise*.1
    elif kind in ('fire','smoke'):
        attack=airy*env(.009,.12)*.12; body=mid*env(.07,duration*.4)*.19; low=low_noise*env(.04,duration*.5)*.19; texture=airy*np.maximum(0,np.sin(2*np.pi*19*t))**8*env(.03,duration*.4)*.13
    elif kind=='spark':
        low*=.18; body=sine(1400*mult,820*mult)*env(.004,duration*.18)*.20; attack*=.35
    # Short decorrelated taps create stereo width, without wrapping samples.
    def stereo(v,spread):
        shift=int(RATE*spread); delayed=np.zeros_like(v); delayed[shift:]=v[:-shift]; return np.stack((v+.19*delayed,v-.14*delayed),axis=1)
    tail_st=stereo(tail,.019)
    for delay,level in ((.043,.15),(.087,.09),(.143,.055)):
        d=int(delay*RATE)
        if d<n: tail_st[d:]+=stereo(body*.45+attack*.2,.011)[:-d]*level
    layers=dict(zip(LAYERS,[stereo(attack,.007),stereo(body,.012),np.column_stack((low,low)),stereo(texture,.016),tail_st])); gains=gains or dict.fromkeys(LAYERS,1.)
    fade=np.minimum(1,t/.004)*np.minimum(1,(duration-t)/min(.065,duration*.12)); fade[-1]=0
    for k in layers: layers[k]*=float(gains.get(k,1))*fade[:,None]
    # Same scaling on all stems, so summing them reconstructs the mix.
    mixed=sum(layers.values()); target=10**((-1.5-4*(1-intensity))/20); scale=target/max(1e-8,np.max(abs(mixed)))
    for k in layers: layers[k]*=scale
    return sum(layers.values()),layers

def render(folder,spec,stem='sfx',variants=None,gains=None,stems=True):
    folder.mkdir(parents=True,exist_ok=True); variants=variants or spec['variants']; duration=spec['duration']; measurements=[]; files=[]
    for i in range(variants):
        seed=(spec['seed']+i*107)%2**32; mix,layers=design(spec['kind'],spec['style'],seed,duration,spec['intensity'],gains); name=f'{stem}-{i+1:02}.wav'; pcm(folder/name,mix); files.append(name); measurements.append({'file':name,'seed':seed,**metrics(mix)})
        if i==0 and stems:
            sub=folder/f'{stem}-stems'; sub.mkdir(exist_ok=True)
            for k,v in layers.items(): pcm(sub/f'{k}.wav',v)
    recipe={k:spec[k] for k in ('kind','style','seed','duration','intensity')}; recipe.update({'variants':variants,'gains':gains or dict.fromkeys(LAYERS,1.),'sampleRate':RATE,'bitDepth':24,'format':'PCM stereo','source':'original DSP synthesis','normalization':'sample peak, not LUFS or true peak','measurements':measurements})
    save_json(folder/f'{stem}-recipe.json',recipe); return files

def music(folder,spec):
    # Original, periodic ambient chord progression; endpoint fades ensure loop boundary.
    duration=max(4,min(32,spec['duration']*4)); n=round(RATE*duration); t=np.arange(n)/RATE; rng=np.random.default_rng(spec['seed']); out=np.zeros((n,2)); progression=[(110,130.81,164.81),(98,123.47,146.83),(87.31,110,130.81),(98,123.47,146.83)]; bar=duration/4
    for i,chord in enumerate(progression):
        mask=(t>=i*bar)&(t<(i+1)*bar); local=t[mask]-i*bar; win=np.sin(np.pi*np.clip(local/bar,0,1))**.65
        for j,f in enumerate(chord):
            phase=rng.uniform(0,2*np.pi); a=(np.sin(2*np.pi*f*local+phase)+.22*np.sin(2*np.pi*f*2*local+phase))*.12*win
            out[mask,0]+=a*(.9-j*.10); out[mask,1]+=a*(.65+j*.10)
    fade=np.minimum(1,t/.025)*np.minimum(1,(duration-t)/.025); out*=fade[:,None]; out[-1]=0; out*=.7/max(1e-8,np.max(abs(out))); pcm(folder/'ambient-loop.wav',out); save_json(folder/'music.json',{'source':'original procedural ambient chords','chordsHz':progression,'loop':True,'sampleRate':RATE,**metrics(out)})
