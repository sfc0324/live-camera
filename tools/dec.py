import json,gzip,numpy as np,sys
D='/home/user/bp/dagno/package/model/'
a=json.load(open(D+'atlas.json'))
chunks={}
def chunk(i):
    if i not in chunks: chunks[i]=gzip.open(D+a['chunks'][i]['gzip']).read()
    return chunks[i]
def mesh(p):
    b=chunk(p['chunk']); n=p['vertexCount']
    pos=np.frombuffer(b,dtype='<f4',count=n*3,offset=p['positions']).reshape(-1,3)
    idx=np.frombuffer(b,dtype='<u4',count=p['indexCount'],offset=p['indices']).reshape(-1,3)
    return pos.copy(),idx.copy()
byname={}
for p in a['parts']:
    byname.setdefault(p['name'],[]).append(p)
if __name__=='__main__':
    for nm in ['Left femur','Right femur','Nasal bone','Left nasal bone','Mandible','Sacrum','Body of sternum','Left humerus','Left patella']:
        for p in byname.get(nm,[]):
            pos,idx=mesh(p); print(nm, p['bounds'], pos.mean(0).round(3), len(idx))
