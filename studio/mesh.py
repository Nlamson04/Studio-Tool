"""Small self-contained glTF 2.0 builder for original procedural props and animation."""
import json, math, struct
from pathlib import Path
import numpy as np
from .visual import save_json

MODELS=('sword','crystal','shield','staff','potion','portal','orb','mannequin')
class Builder:
    def __init__(self,color):
        rgb=[float(x/255) for x in color]; self.data=bytearray(); self.j={'asset':{'version':'2.0','generator':'FX Designer Studio 2'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'FX_Root','children':[]}],'meshes':[],'materials':[{'name':'Obsidian metal','pbrMetallicRoughness':{'baseColorFactor':[.075,.09,.135,1],'metallicFactor':.82,'roughnessFactor':.29}},{'name':'Energy core','pbrMetallicRoughness':{'baseColorFactor':rgb+[1],'metallicFactor':.35,'roughnessFactor':.24},'emissiveFactor':[x*.65 for x in rgb]},{'name':'Edge alloy','pbrMetallicRoughness':{'baseColorFactor':[.57,.62,.72,1],'metallicFactor':.85,'roughnessFactor':.22}},{'name':'Grip','pbrMetallicRoughness':{'baseColorFactor':[.16,.085,.06,1],'metallicFactor':.08,'roughnessFactor':.8}}],'bufferViews':[],'accessors':[]}
    def accessor(self,arr,typ,component,target=None,bounds=False):
        a=np.asarray(arr,dtype={5126:'<f4',5125:'<u4'}[component]); offset=len(self.data); raw=a.tobytes(); self.data.extend(raw); self.data.extend(b'\0'*((-len(self.data))%4)); view={'buffer':0,'byteOffset':offset,'byteLength':len(raw)}
        if target: view['target']=target
        ix=len(self.j['bufferViews']); self.j['bufferViews'].append(view); ac={'bufferView':ix,'componentType':component,'count':len(a),'type':typ}
        if bounds: ac.update({'min':np.atleast_1d(a.min(axis=0)).tolist(),'max':np.atleast_1d(a.max(axis=0)).tolist()})
        i=len(self.j['accessors']); self.j['accessors'].append(ac); return i
    def node(self,name,translation=None,parent=0):
        ix=len(self.j['nodes']); item={'name':name}; self.j['nodes'].append(item)
        if translation is not None: item['translation']=list(translation)
        if parent is None: self.j['scenes'][0]['nodes'].append(ix)
        else: self.j['nodes'][parent].setdefault('children',[]).append(ix)
        return ix
    def mesh(self,name,vertices,faces,material=0,parent=0,translation=None):
        # Duplicate triangle vertices for flat shading; correct outward normals supplied by winding.
        v=np.asarray(vertices,dtype=float)[np.asarray(faces,dtype=int)].reshape(-1,3); tri=v.reshape(-1,3,3); normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); lengths=np.linalg.norm(normal,axis=1); valid=lengths>1e-9; tri=tri[valid]; normal=normal[valid]/lengths[valid,None]; v=tri.reshape(-1,3); normal=np.repeat(normal,3,axis=0); ia=self.accessor(np.arange(len(v)), 'SCALAR',5125,34963); pa=self.accessor(v,'VEC3',5126,34962,True); na=self.accessor(normal,'VEC3',5126,34962); m=len(self.j['meshes']); self.j['meshes'].append({'name':name,'primitives':[{'attributes':{'POSITION':pa,'NORMAL':na},'indices':ia,'material':material}]}); nd=self.node(name,translation,parent); self.j['nodes'][nd]['mesh']=m; return nd
    def box(self,name,center,scale,mat=0,parent=0):
        x,y,z=np.asarray(scale)/2; v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]; faces=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(3,7,6),(3,6,2),(0,4,7),(0,7,3),(1,2,6),(1,6,5)]; return self.mesh(name,v,faces,mat,parent,center)
    def lathe(self,name,profile,mat=0,segments=12,center=(0,0,0),parent=0):
        v=[]; f=[]
        for y,r in profile:
            for i in range(segments):
                a=2*math.pi*i/segments; v.append((r*math.cos(a),y,r*math.sin(a)))
        for j in range(len(profile)-1):
            for i in range(segments):
                a=j*segments+i; b=j*segments+(i+1)%segments; c=b+segments; d=a+segments; f.extend(((a,c,b),(a,d,c)))
        return self.mesh(name,v,f,mat,parent,center)
    def torus(self,name,major,minor,center,mat=1,segments=40,sides=8):
        v=[]; f=[]
        for i in range(segments):
            a=math.tau*i/segments
            for j in range(sides):
                b=math.tau*j/sides; v.append(((major+minor*math.cos(b))*math.cos(a),(major+minor*math.cos(b))*math.sin(a),minor*math.sin(b)))
        for i in range(segments):
            for j in range(sides):
                a=i*sides+j;b=((i+1)%segments)*sides+j;c=((i+1)%segments)*sides+(j+1)%sides;d=i*sides+(j+1)%sides;f.extend(((a,b,c),(a,c,d)))
        return self.mesh(name,v,f,mat,0,center)
    def animate(self,name,tracks):
        samplers=[]; channels=[]
        for node,path,times,values in tracks:
            ti=self.accessor(times,'SCALAR',5126,bounds=True); vi=self.accessor(values,'VEC4' if path=='rotation' else 'VEC3',5126); si=len(samplers); samplers.append({'input':ti,'output':vi,'interpolation':'LINEAR'}); channels.append({'sampler':si,'target':{'node':node,'path':path}})
        self.j.setdefault('animations',[]).append({'name':name,'samplers':samplers,'channels':channels})
    def save(self,path):
        self.j['buffers']=[{'byteLength':len(self.data)}]; j=json.dumps(self.j,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); size=12+8+len(j)+8+len(self.data); Path(path).write_bytes(struct.pack('<4sII',b'glTF',2,size)+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(self.data),b'BIN\0')+self.data)

def quat(axis,angle):
    a=np.asarray(axis,dtype=float); a/=np.linalg.norm(a); return [*(a*math.sin(angle/2)),math.cos(angle/2)]
def look_at(pos,target=(0,0,0)):
    # Camera local -Z points at target; Y up.
    z=np.asarray(pos,dtype=float)-target; z/=np.linalg.norm(z); x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); m=np.stack((x,y,z),axis=1); tr=np.trace(m)
    if tr>0:
        s=math.sqrt(tr+1)*2; q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,.25*s]
    else:
        k=int(np.argmax(np.diag(m))); i=(k+1)%3;j=(k+2)%3;s=math.sqrt(max(1e-9,1+m[k,k]-m[i,i]-m[j,j]))*2;q=[0.,0.,0.,0.];q[k]=.25*s;q[i]=(m[i,k]+m[k,i])/s;q[j]=(m[j,k]+m[k,j])/s;q[3]=(m[j,i]-m[i,j])/s
    return (np.array(q)/np.linalg.norm(q)).tolist()

def generate(folder,spec,color,mode='3d'):
    b=Builder(color); model=spec['model']; root=0; joints=[]
    if model=='sword':
        b.lathe('Leather grip',[(-1.25,0),(-1.25,.12),(-.65,.12),(-.65,0)],3,12); b.lathe('Pommel',[(-1.48,0),(-1.40,.17),(-1.25,.19),(-1.20,0)],2,8)
        b.box('Cross guard',(0,-.60,0),(.98,.16,.23),0); b.box('Guard gem',(0,-.56,.10),(.27,.25,.13),1)
        # Diamond cross-section blade with inset energy ridge.
        v=[(-.23,-.52,0),(0,-.52,.10),(.23,-.52,0),(0,-.52,-.10),(-.17,1.02,0),(0,1.02,.08),(.17,1.02,0),(0,1.02,-.08),(0,1.52,0)]; f=[]
        for i in range(4): j=(i+1)%4; f.extend(((i,j,j+4),(i,j+4,i+4),(i+4,j+4,8)))
        f.extend(((0,2,1),(0,3,2))); b.mesh('Forged blade',v,f,2); b.box('Runic energy channel',(0,.22,.093),(.055,1.35,.025),1)
        for y in (-.28,.05,.38,.70): b.box('Rune',(0,y,.113),(.15,.035,.019),1)
    elif model in ('crystal','orb'):
        if model=='orb':
            b.lathe('Orb',[(math.sin(t)*.78,math.cos(t)*.78) for t in np.linspace(-math.pi/2,math.pi/2,18)],1,32); b.torus('Orbit',.92,.035,(0,0,0),2); b.torus('Inner seal',.85,.022,(0,0,0),1)
        else:
            for x,y,z,r in [(0,0,0,.48),(-.47,-.35,.13,.27),(.43,-.42,-.13,.23),(.05,-.48,.44,.25)]: b.lathe('Crystal shard',[(-.63,0),(-.48,r),(.44,r*.8),(.94,0)],1,6,(x,y,z))
            b.lathe('Stone base',[(-.78,0),(-.78,.77),(-.64,.68),(-.52,0)],0,9)
    elif model=='shield':
        # Polygon shield in XY, raised central ridge.
        v=[(-.65,.72,0),(.65,.72,0),(.56,-.22,0),(0,-.88,0),(-.56,-.22,0),(0,0,.26),(0,0,-.12)]; f=[]
        for i in range(5): j=(i+1)%5; f.extend(((j,i,5),(i,j,6)))
        b.mesh('Shield plate',v,f,0); b.box('Vertical inlay',(0,.05,.27),(.095,1.22,.06),1); b.box('Horizontal inlay',(0,.20,.27),(.88,.095,.06),2)
    elif model=='staff':
        b.lathe('Staff',[(-1.45,0),(-1.45,.08),(1.0,.11),(1,0)],3,12); b.lathe('Crown gem',[(.82,0),(.99,.30),(1.28,.20),(1.57,0)],1,6); b.torus('Halo',.44,.036,(0,1.15,0),2)
    elif model=='potion':
        b.lathe('Potion flask',[(-.7,0),(-.7,.34),(-.56,.49),(-.1,.56),(.26,.35),(.36,.14),(.65,.14),(.65,0)],1,24); b.lathe('Cork',[(.59,0),(.59,.17),(.80,.17),(.80,0)],3,12); b.lathe('Collar',[(.32,.14),(.33,.23),(.45,.23),(.47,.14)],2,24)
    elif model=='portal':
        for r,minor,m in [(1.05,.12,0),(.90,.037,1),(1.22,.035,2)]: b.torus('Portal ring',r,minor,(0,0,0),m)
        for i in range(12):
            a=i*math.tau/12; nd=b.box('Rune',(1.06*math.cos(a),1.06*math.sin(a),.13),(.14,.055,.055),1); b.j['nodes'][nd]['rotation']=quat([0,0,1],a)
    else:
        # Articulated rigid mannequin. No skin weights; actual rigging belongs in Blender.
        b.box('Torso',(0,.2,0),(.55,.74,.28),0); b.box('Head',(0,.81,0),(.35,.35,.32),1)
        for side in (-1,1):
            arm=b.node(f'Arm {side}',(.34*side,.49,0)); b.box('Upper arm',(0,-.21,0),(.19,.42,.22),2,arm); elbow=b.node('Elbow',(0,-.42,0),arm); b.box('Forearm',(0,-.18,0),(.17,.36,.19),1,elbow); leg=b.node(f'Leg {side}',(.17*side,-.20,0)); b.box('Thigh',(0,-.24,0),(.23,.48,.25),0,leg); knee=b.node('Knee',(0,-.48,0),leg); b.box('Shin',(0,-.25,0),(.20,.5,.22),2,knee); joints.extend([(arm,side),(elbow,-side),(leg,-side),(knee,side)])
    if mode in ('animation','cutscene','combo'):
        dur=spec['duration']; times=[0,.25*dur,.46*dur,.68*dur,dur] if mode=='combo' else [0,.18*dur,.40*dur,.62*dur,dur]; tracks=[(root,'rotation',times,[quat([0,0,1],x) for x in [0,-.6,1.10,-.4,0]])]
        for node,side in joints: tracks.append((node,'rotation',times,[quat([1,0,0],side*a) for a in [0,.5,-.65,.3,0]]))
        if mode=='cutscene':
            positions=[(3,2,5),(1.6,1,3.8),(-3,1.8,4.6)]; cam=b.node('Cinematic camera',positions[0],None); b.j['cameras']=[{'name':'Cinematic camera','type':'perspective','perspective':{'yfov':.72,'znear':.05,'zfar':100}}]; b.j['nodes'][cam].update({'camera':0,'rotation':look_at(positions[0])}); tracks.extend([(cam,'translation',[0,dur*.5,dur],positions),(cam,'rotation',[0,dur*.5,dur],[look_at(p) for p in positions])])
        b.animate('FX_Combo' if mode=='combo' else 'FX_Motion',tracks)
    b.save(folder/'asset.glb'); save_json(folder/'model.json',{'model':model,'units':'meters (glTF Y-up)','generator':'procedural low-poly props','triangles':sum(a['count']//3 for a in b.j['accessors'] if a['componentType']==5125),'nodes':len(b.j['nodes']),'animation':mode in ('animation','cutscene','combo'),'rig':'rigid articulated hierarchy; not skinned' if model=='mannequin' else 'object transforms','camera':mode=='cutscene'})
