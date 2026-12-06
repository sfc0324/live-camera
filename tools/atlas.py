import json,numpy as np
from PIL import Image
S=json.load(open('sprites.json')); imgs=np.load('imgs.npy',allow_pickle=True).item()
# gamma boost for sparse groups
for k in imgs:
    if k.startswith(('hand','foot')): imgs[k]=(np.clip((imgs[k]/255.)*1.8,0,1)*255).astype(np.uint8)
order=sorted(imgs,key=lambda k:-imgs[k].shape[0])
AW=1536; x=y=0; rowh=0; pos={}
for k in order:
    h,w=imgs[k].shape
    if x+w>AW: x=0;y+=rowh+1;rowh=0
    pos[k]=(x,y); x+=w+1; rowh=max(rowh,h)
AH=y+rowh
A=np.zeros((AH,AW),np.uint8)
for k,(x,y) in pos.items():
    h,w=imgs[k].shape; A[y:y+h,x:x+w]=imgs[k]
la=np.stack([np.full_like(A,255),A],-1)
Image.fromarray(la,'LA').save('bones.png',optimize=True)
meta={'pxm':600,'sprites':{k:{'r':[pos[k][0],pos[k][1],imgs[k].shape[1],imgs[k].shape[0]],'box':S[k]['box'],'k':S[k].get('pxm',600)} for k in imgs},
      'anchors':json.load(open('groups.json'))['anchors']}
json.dump(meta,open('bones.json','w'),separators=(',',':'))
print(AW,AH)
