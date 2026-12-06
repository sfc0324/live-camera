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
