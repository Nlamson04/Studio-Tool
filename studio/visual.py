"""Seeded procedural textures. RGBA is straight alpha (not premultiplied)."""
import math
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

PALETTES={'arcane':(170,86,255),'fire':(255,103,28),'ice':(75,192,255),'shadow':(115,67,207),'nature':(65,216,138),'lightning':(105,161,255),'holy':(255,205,85),'blood':(235,49,77),'water':(35,191,218)}
EFFECTS=('slash','ring','impact','lightning','fire','smoke','aura','portal','spark','beam')
MATERIALS=('stone','metal','wood','lava','fabric','crystal','reference')

def save_json(path,data): Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def color_for(style,reference=None):
    if reference:
        with Image.open(reference) as im:
            a=np.asarray(im.convert('RGB').resize((64,64)),dtype=float).reshape(-1,3)
        sat=a.max(axis=1)-a.min(axis=1); light=a.mean(axis=1); weight=(sat+4)**1.7*(light>30)*(light<248)
        if weight.sum()>0:
            c=(a*weight[:,None]).sum(axis=0)/weight.sum(); return tuple(np.clip(c*min(1.6,255/max(1,c.max())),0,255).astype(int))
    return PALETTES[style]

def field(n,seed,octaves=5):
    """Smooth periodic Fourier noise, sampled on a tile."""
    rng=np.random.default_rng(seed); f=np.fft.fftfreq(n)*n; r=np.hypot(f[:,None],f[None,:]); out=np.zeros((n,n),np.float32)
    for i in range(octaves):
        width=2.0*2**i; band=np.exp(-((r-width)/max(1,width*.65))**2); band[0,0]=0
        v=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*band).real
        out+=(v/(v.std()+1e-8)*.56**i).astype(np.float32)
    return np.clip(.5+out*.19,0,1)

def rgba_from_fields(core,glow,c,fade=1):
    core=np.clip(core,0,1); glow=np.clip(glow,0,1); alpha=np.clip(core*.92+glow*.65,0,1)*fade
    tint=np.asarray(c,dtype=np.float32)/255; rgb=tint[None,None,:]*(.68+.32*glow[:,:,None])+(1-tint[None,None,:])*np.power(core[:,:,None],1.6)*.96
    return Image.fromarray(np.dstack((np.clip(rgb*255,0,255),alpha*255)).astype(np.uint8),'RGBA')

def effect_image(size,style,kind,seed,phase=.66,intensity=.8,color=None,noise=None):
    if kind=='nova':
        from .nova import nova
        return nova(size,color if color is not None else PALETTES[style],seed,intensity)
    n=size; c=color if color is not None else PALETTES[style]; rng=np.random.default_rng(seed); y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)].astype(np.float32); r=np.hypot(x,y); theta=np.arctan2(y,x); p=np.clip(phase,.02,.98); q=noise if noise is not None else field(n,seed,4); z=(q-.5); fade=min(1,p*5,(1-p)*6); energy=.72+.48*intensity
    def gauss(v,w): return np.exp(-np.square(v/np.maximum(w,.0001)))
    if kind=='slash':
        # Curved, tapered crescent with turbulent streaks and trailing filaments.
        xx=x+.03; yy=y*.93+.07; rr=np.hypot(xx,yy); ang=np.arctan2(yy,xx)
        center=-1.1+p*.7; a=(ang-center+math.pi)%(2*math.pi)-math.pi; span=2.1; mask=np.clip(1-np.abs(a)/span,0,1); taper=np.sin(np.pi*np.clip((a+span)/(2*span),0,1))**.62
        radius=.63+.06*np.sin(ang*2.2)+z*.07; d=rr-radius; w=.012+.085*taper
        core=gauss(d,w*.45)*mask**.5; glow=gauss(d,w*1.9)*mask*(.72+.28*q)
        for k in range(4):
            off=.035*(k+1); glow+=gauss(d+off+.022*np.sin(a*9+k),.009+.004*k)*mask**(.8+k*.3)*(.16/(k+1))
    elif kind in ('ring','portal','aura'):
        rad=.24+.48*p if kind=='ring' else .61; ripple=.012*np.sin(theta*19+p*8)+z*.055; d=r-rad-ripple; core=gauss(d,.018)*(.6+.4*q); glow=gauss(d,.085)*(.72+.28*np.cos(theta*7-p*9)**2)
        core+=gauss(r-rad*.82,.009)*(.35+.35*np.cos(theta*12)**2); glow+=gauss(r-rad*1.14,.022)*.42
        if kind=='portal':
            spin=(theta*5-r*23+p*8+z*5); glow+=np.clip(1-r/rad,0,1)*(.20+.6*np.cos(spin)**6); core+=gauss(r-rad*.96,.025)*np.maximum(0,np.sin(theta*13-p*9))
        if kind=='aura':
            glow+=gauss(r,.55)*(.25+.5*q); core+=gauss(r,.15)*.45
    elif kind in ('impact','spark'):
        rad=.12+.69*p; streak=np.maximum(0,np.cos(theta*13+z*3))**10; streak+=.65*np.maximum(0,np.sin(theta*23+1.7+z))**16
        core=gauss(r,.08+.08*(1-p))*(1-p*.6)+streak*gauss(r-rad*.58,rad*.58)*.8+gauss(r-rad,.014)*.6
        glow=gauss(r,.18+.25*p)*(.9-.4*p)+gauss(r-rad,.065)*.75+streak*gauss(r-rad*.55,.32)*.5
        if kind=='spark': core*=streak+.25; glow*=.7
    elif kind=='lightning':
        pts=[(-.83,-.88),(-.51,-.58),(-.48,-.30),(-.07,-.15),(-.20,.12),(.28,.25),(.39,.51),(.78,.82)]; d=np.full_like(x,3)
        for i,((ax,ay),(bx,by)) in enumerate(zip(pts,pts[1:])):
            u=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1); d=np.minimum(d,np.hypot(x-ax-u*(bx-ax),y-ay-u*(by-ay)))
        core=gauss(d,.013); glow=gauss(d,.065)*(.6+.4*q)
        for a,b in [((-.07,-.15),(.6,-.55)),((.28,.25),(-.6,.65)),((-.48,-.30),(-.9,.15))]:
            ax,ay=a; bx,by=b; u=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1); dd=np.hypot(x-ax-u*(bx-ax),y-ay-u*(by-ay)); core+=gauss(dd,.007)*(1-u)*.75; glow+=gauss(dd,.036)*(1-u)*.6
    elif kind in ('fire','smoke'):
        yy=y+.2; shape=np.clip(1-np.abs(x)/(np.maximum(.06,.48+.33*yy)),0,1)*np.clip(1-np.abs(yy)*.78,0,1); turbulence=np.roll(q,int(p*n*.27),axis=0); body=np.clip((shape*(.5+turbulence)-.22)*1.5,0,1)
        if kind=='smoke': core=body*.10; glow=body*.95*gauss(r,.85)
        else: core=body**2.5*gauss(x,.29); glow=body*gauss(x,.58)
    else: # beam
        w=.06+.10*p; center=.045*np.sin(x*15+p*7)+.04*z; envelope=np.clip(1-np.abs(x)*.92,0,1); core=gauss(y-center,w*.35)*envelope; glow=gauss(y-center,w*1.5)*envelope+gauss(y,.28)*gauss(x,.75)*.2
    core*=energy; glow*=energy; edge=np.clip((.99-r)*7,0,1) if kind!='lightning' else np.clip((1-np.maximum(abs(x),abs(y)))*9,0,1); core*=edge; glow*=edge
    img=rgba_from_fields(core,glow,c,fade)
    # Add independently seeded sparks on transparent overlay, then composite.
    overlay=Image.new('RGBA',(n,n)); d=ImageDraw.Draw(overlay)
    if kind!='smoke':
        count=int(28+56*intensity)
        for i in range(count):
            a=rng.uniform(0,math.tau); rr=rng.uniform(.18,.88)*(.6+.4*p); xx=(.5+.5*rr*math.cos(a))*n; yy=(.5+.5*rr*math.sin(a))*n; s=max(.65,rng.uniform(.6,2.8)*n/512); alpha=int(rng.uniform(50,220)*fade)
            if kind in ('slash','beam') and abs(yy-n*.5)>n*.32: continue
            d.ellipse((xx-s,yy-s,xx+s,yy+s),fill=(*c,alpha)); d.point((xx,yy),fill=(255,251,240,alpha))
    return Image.alpha_composite(img,overlay)

def vfx(folder,spec,color,stem='effect'):
    n=spec['size']; style=spec['style']; kind=spec['kind']; seed=spec['seed']; q=field(n,seed,4)
    effect_image(n,style,kind,seed,.62,spec['intensity'],color,q).save(folder/f'{stem}.png')
    # A grayscale alpha mask for additive or distortion shader workflows.
    with Image.open(folder/f'{stem}.png') as im: im.getchannel('A').save(folder/f'{stem}-mask.png')
    save_json(folder/f'{stem}-effect.json',{'kind':kind,'color':list(map(int,color)),'alpha':'straight','blendHint':'additive or alpha','pivot':[.5,.5],'seed':seed,'size':n})

def sprite(folder,spec,color,stem='sprite'):
    count=spec['frames']; n=min(spec['size'],512 if count<=16 else 384); cols=math.ceil(math.sqrt(count)); rows=math.ceil(count/cols); sheet=Image.new('RGBA',(cols*n,rows*n)); q=field(n,spec['seed'],4); frames=[]
    for i in range(count):
        frame=effect_image(n,spec['style'],spec['kind'],spec['seed'],(i+.5)/count,spec['intensity'],color,q); sheet.paste(frame,((i%cols)*n,(i//cols)*n)); frames.append(frame)
    sheet.save(folder/f'{stem}-sheet.png'); frames[0].save(folder/f'{stem}-preview.webp',save_all=True,append_images=frames[1:],duration=round(1000/spec['fps']),loop=0,lossless=True)
    save_json(folder/f'{stem}.json',{'texture':f'{stem}-sheet.png','columns':cols,'rows':rows,'frameWidth':n,'frameHeight':n,'frames':count,'fps':spec['fps'],'duration':count/spec['fps'],'order':'row-major, top-left','pivot':[.5,.5],'alpha':'straight'})

def material(folder,spec,color,reference=None):
    n=spec['size']; seed=spec['seed']; k=spec['material']; f=field(n,seed); g=field(n,seed+91,4); y,x=np.mgrid[0:1:complex(0,n+1),0:1:complex(0,n+1)][:,:n,:n]; tint=np.asarray(color)/255
    if k=='reference':
        if reference is None: raise ValueError('Material reference requires an uploaded image.')
        # Mirrored tiling makes edges continuous; this is not AI material recovery.
        with Image.open(reference) as im: tile=ImageOps.fit(im.convert('RGB'),(n//2,n//2)); a=np.asarray(tile,dtype=float)/255
        base=np.concatenate([a,a[:,::-1]],axis=1); base=np.concatenate([base,base[::-1]],axis=0); h=base@np.array([.2126,.7152,.0722]); rough=.45+.28*(1-h); metal=np.zeros_like(h); ao=.75+.25*h
    else:
        if k=='metal':
            scratches=np.sin((y*80+g*.18)*math.tau); h=.5+.15*f+.055*scratches; rough=.22+.23*g; metal=.88+.1*f; base=(.35+.42*f[:,:,None])*(.5+.5*tint)
        elif k=='wood':
            rings=np.sin(math.tau*(x*8+f*.48)); h=.43+.2*rings+.14*g; rough=.55+.28*g; metal=np.zeros_like(f); base=(.34+.28*h[:,:,None])*np.array([.97,.59,.30])*(.65+.35*tint)
        elif k=='lava':
            crack=np.exp(-((f-.5)/.055)**2); h=np.clip(.62+.3*g-.55*crack,0,1); rough=.7+.25*g; metal=np.zeros_like(f); base=(.10+.23*h[:,:,None])*(.55+.45*tint)+crack[:,:,None]*tint*.88
            Image.fromarray(np.uint8(np.clip(crack[:,:,None]*np.asarray(color),0,255))).save(folder/'emissive.png')
        elif k=='fabric':
            weave=np.sin(math.tau*x*32)*np.sin(math.tau*y*32); h=.52+.13*weave+.12*f; rough=.8+.15*g; metal=np.zeros_like(f); base=(.36+.48*h[:,:,None])*tint
        elif k=='crystal':
            facet=np.floor(f*9)/9; h=.2+.65*facet; rough=.12+.3*g; metal=.25+.2*g; base=(.28+.64*facet[:,:,None])*tint
        else:
            h=.15+.8*f; rough=.65+.27*g; metal=np.zeros_like(f); base=(.27+.5*h[:,:,None])*(.6+.4*tint)
        ao=np.clip(.72+.28*h,0,1)
    dx=(np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*n*.045; dy=(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*n*.045; norm=np.stack([-dx,dy,np.ones_like(dx)],axis=2); norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    def write(name,data): Image.fromarray(np.uint8(np.clip(data,0,1)*255)).save(folder/name)
    write('albedo.png',base); write('height.png',h); write('normal.png',norm*.5+.5); write('roughness.png',rough); write('metallic.png',metal); write('ao.png',ao); write('orm.png',np.stack((ao,rough,metal),axis=2)); save_json(folder/'material.json',{'workflow':'metallic-roughness','normal':'OpenGL (+Y); invert green for DirectX as needed','albedo':'sRGB','otherMaps':'linear','packedORM':{'R':'AO','G':'roughness','B':'metallic'},'tile':'periodic procedural' if k!='reference' else 'mirrored reference','size':n})
