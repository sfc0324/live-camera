import json,numpy as np
from PIL import Image
S=json.load(open('sprites.json'))
imgs={}
for k,v in S.items():
    a=np.array(v['raw'],dtype=np.float32).reshape(v['h'],v['w'])
    nz=a[a>0]
    ref=np.percentile(nz,99.3) if len(nz) else 1
    a=np.clip(a/ref,0,1)**0.85
    imgs[k]=(a*255).astype(np.uint8)
np.save('imgs.npy',imgs,allow_pickle=True)
# preview composite front
PXM=420
W,H=int(0.8*PXM),int(1.9*PXM); can=np.zeros((H,W),np.float32)
for k,v in S.items():
    if not k.endswith('_f'): continue
    x0,y0,bw,bh=v['box']; im=imgs[k].astype(np.float32)/255
    px=int(round((x0+0.4)*PXM)); py=int(round(H-(y0+0.05+bh)*PXM))
    h,w=im.shape; can[py:py+h,px:px+w]=np.maximum(can[py:py+h,px:px+w],0)+im
can=np.clip(can,0,1)
rgb=np.stack([can*0.8,can*0.92,can],-1)
Image.fromarray((rgb*255).astype(np.uint8)).save('preview_front.png')
