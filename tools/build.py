import json,numpy as np,re,sys
sys.path.insert(0,'/home/user/bpw')
from dec import a,mesh,byname
names=set(p['name'] for p in a['parts'])
ORD=['First','Second','Third','Fourth','Fifth','Sixth','Seventh','Eighth','Ninth','Tenth','Eleventh','Twelfth']
G={}
def add(g,nm):
    if nm in byname: G.setdefault(g,[]).extend(byname[nm])
    else: print('missing',nm)
skull=['Frontal bone','Occipital bone','Sphenoid bone','Ethmoid','Vomer','Mandible','Hyoid bone']+[f'{s} {b}' for s in ['Left','Right'] for b in ['maxilla','zygomatic bone','nasal bone','palatine bone','parietal bone','temporal bone']]
for n in skull: add('head',n)
add('C1','Atlas');add('C2','Axis')
for i in range(3,8): add(f'C{i}',f'{ORD[i-1]} cervical vertebra')
for i in range(1,13): add(f'T{i}',f'{ORD[i-1]} thoracic vertebra')
for i in range(1,6): add(f'L{i}',f'{ORD[i-1]} lumbar vertebra')
add('sacrum','Sacrum')
for n in ['Manubrium','Body of sternum','Xiphoid process']: add('thorax',n)
for s in ['Left','Right']:
    for i in range(12): add('thorax',f'{s} {ORD[i].lower()} rib')
    for i in range(7): add('thorax',f'{s} {ORD[i].lower()} costal cartilage')
    k=s[0]
    add('clav'+k,f'{s} clavicle'); add('scap'+k,f'{s} scapula'); add('pelvis',f'{s} hip bone')
    add('hum'+k,f'{s} humerus'); add('fore'+k,f'{s} radius'); add('fore'+k,f'{s} ulna')
    add('fem'+k,f'{s} femur'); add('pat'+k,f'{s} patella'); add('leg'+k,f'{s} tibia'); add('leg'+k,f'{s} fibula')
    sl=s.lower()
    hand=[n for n in names if re.search(rf'\b{sl}\b',n,re.I) and re.search(r'(metacarpal|capitate|hamate|lunate|pisiform|scaphoid|trapezium|trapezoid|triquetral|finger|thumb)',n,re.I)]
    foot=[n for n in names if re.search(rf'\b{sl}\b',n,re.I) and re.search(r'(metatarsal|calcaneus|cuboid|cuneiform bone|talus|navicular|toe|sesamoid bone of)',n,re.I)]
    for n in hand: add('hand'+k,n)
    for n in foot: add('foot'+k,n)
M={}
for g,ps in G.items():
    P=[];I=[];off=0
    for p in ps:
        pos,idx=mesh(p);P.append(pos);I.append(idx+off);off+=len(pos)
    M[g]=(np.concatenate(P),np.concatenate(I))
def top(pos,h): return pos[pos[:,1]>pos[:,1].max()-h]
def bot(pos,h): return pos[pos[:,1]<pos[:,1].min()+h]
A={}
for k,s in [('L',1),('R',-1)]:
    hp=top(M['hum'+k][0],.045); hp=hp[np.abs(hp[:,0])<np.median(np.abs(hp[:,0]))+.01]; A['shoulder'+k]=hp.mean(0)
    A['elbow'+k]=bot(M['hum'+k][0],.025).mean(0)
    A['wrist'+k]=bot(M['fore'+k][0],.02).mean(0)
    fp=top(M['fem'+k][0],.06); fp=fp[np.abs(fp[:,0])<np.percentile(np.abs(fp[:,0]),40)]; A['hip'+k]=fp.mean(0)
    A['knee'+k]=bot(M['fem'+k][0],.02).mean(0)
    tal=[p for p in G['foot'+k] if 'talus' in p['name'].lower()][0]; A['ankle'+k]=mesh(tal)[0].mean(0)
    fpos=M['foot'+k][0]; A['toe'+k]=fpos[fpos[:,2]>fpos[:,2].max()-.01].mean(0); A['heel'+k]=fpos[fpos[:,2]<fpos[:,2].min()+.01].mean(0)
    hpos=M['hand'+k][0]
    mc=[p for p in G['hand'+k] if re.search('(second|fifth) metacarpal',p['name'],re.I)]
    A['knuckle'+k]=np.mean([bot(mesh(p)[0],.008).mean(0) for p in mc],axis=0)
    A['fingertip'+k]=bot(hpos,.01).mean(0)
    tb=[p for p in G['head'] if p['name']==f"{'Left' if k=='L' else 'Right'} temporal bone"][0]; tp=mesh(tb)[0]
    ear=tp.mean(0).copy(); ear[0]=tp[:,0].max() if k=='L' else tp[:,0].min(); A['ear'+k]=ear
for g,(pos,idx) in M.items(): print(g,len(pos),len(idx), pos.min(0).round(3), pos.max(0).round(3))
for k,v in A.items(): print(k, np.round(v,3))
# vertebra centers
for g in M:
    if re.match(r'^[CTL]\d+$',g) or g=='sacrum': A['c_'+g]=M[g][0].mean(0)
out=open('groups.bin','wb'); meta={'groups':{},'anchors':{k:[float(x) for x in v] for k,v in A.items()}}
for g,(pos,idx) in M.items():
    # vertex normals
    v=pos[idx]; fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); nrm=np.zeros_like(pos)
    for j in range(3): np.add.at(nrm,idx[:,j],fn)
    nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-12
    o=out.tell(); out.write(pos.astype('<f4').tobytes()); out.write(nrm.astype('<f4').tobytes()); out.write(idx.astype('<u4').tobytes())
    meta['groups'][g]={'off':o,'nv':len(pos),'ni':idx.size,'min':pos.min(0).tolist(),'max':pos.max(0).tolist()}
json.dump(meta,open('groups.json','w'))
print('bytes',out.tell())

# ---- per-bone hand groups (front view only, high-res) ----
FING={'thumb':'thumb','index':'index finger','middle':'middle finger','ring':'ring finger','little':'little finger'}
MCN=['first','second','third','fourth','fifth']
def axis_ends(pos, ref):
    c=pos.mean(0); u,s,vt=np.linalg.svd(pos-c,full_matrices=False); d=vt[0]; t=(pos-c)@d
    a=pos[t<t.min()+0.12*(t.max()-t.min())].mean(0); b=pos[t>t.max()-0.12*(t.max()-t.min())].mean(0)
    # proximal = closer to ref
    return (a,b) if np.linalg.norm(a-ref)<np.linalg.norm(b-ref) else (b,a)
extra={}; HA={}; HO={}
# Each finger bone is curled toward the camera in the model, so a front view shortens it.
# Turn every bone so that its long axis is in the image plane and the palm faces the camera.
def straight(pos,idx,a,b,n):
    L=np.linalg.norm(b-a); d=(b-a)/L; z=n-(n@d)*d; z/=np.linalg.norm(z); x=np.cross(d,z)
    R=np.stack([x,d,z]); return ((pos-a)@R.T+a,idx),(a,a+np.array([0,L,0]))
PN={}
for s in ['Left','Right']:
    k=s[0]; wr=A['wrist'+k]
    c1=mesh(byname[f'{s} second metacarpal bone'][0])[0].mean(0); c4=mesh(byname[f'{s} fifth metacarpal bone'][0])[0].mean(0)
    n=np.cross(c4-wr,c1-wr); n/=np.linalg.norm(n); PN[k]=n if n[2]>0 else -n
    print('palm normal',k,PN[k].round(3))
for s in ['Left','Right']:
    k=s[0]; wr=A['wrist'+k]
    for i,f in enumerate(['thumb','index','middle','ring','little']):
        p=byname[f'{s} {MCN[i]} metacarpal bone'][0]; pos,idx=mesh(p); key=f'mc{i}{k}'
        HO[key]=axis_ends(pos,wr); extra[key],HA[key]=straight(pos,idx,*HO[key],PN[k])
        for ph in (['Proximal','Distal'] if f=='thumb' else ['Proximal','Middle','Distal']):
            nm=f'{ph} phalanx of {s.lower()} {FING[f]}'; p=byname[nm][0]; pos,idx=mesh(p); key=f'{ph[0].lower()}{i}{k}'
            HO[key]=axis_ends(pos,wr); extra[key],HA[key]=straight(pos,idx,*HO[key],PN[k])
    carp=[p for p in G['hand'+k] if re.search(r'(capitate|hamate|lunate|pisiform|scaphoid|trapezium|trapezoid|triquetral)',p['name'],re.I)]
    P2=[];I2=[];o=0
    for p in carp:
        pos,idx=mesh(p);P2.append(pos);I2.append(idx+o);o+=len(pos)
    extra['carp'+k]=(np.concatenate(P2),np.concatenate(I2))
    HA['carp'+k]=(wr, (HA['mc1'+k][1]+HA['mc4'+k][1])/2)
meta=json.load(open('groups.json')); out=open('groups.bin','ab')
for g,(pos,idx) in extra.items():
    v=pos[idx]; fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); nrm=np.zeros_like(pos)
    for j in range(3): np.add.at(nrm,idx[:,j],fn)
    nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-12
    o=out.tell(); out.write(pos.astype('<f4').tobytes()); out.write(nrm.astype('<f4').tobytes()); out.write(idx.astype('<u4').tobytes())
    meta['groups'][g]={'off':o,'nv':len(pos),'ni':idx.size,'min':pos.min(0).tolist(),'max':pos.max(0).tolist(),'pxm':2400,'frontOnly':1}
for g,(a,b) in HA.items(): meta['anchors']['h_'+g]=[[float(x) for x in a],[float(x) for x in b]]
for g,(a,b) in HO.items(): meta['anchors']['ho_'+g]=[[float(x) for x in a],[float(x) for x in b]]
json.dump(meta,open('groups.json','w')); print('hand groups',len(extra))
