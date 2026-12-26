import sys,json,numpy as np
from PIL import Image,ImageDraw
site=sys.argv[1];z=np.load(f'data/{site}_bands.npz');K=sorted(z.files,key=lambda k:k.split('_')[2]);N=int(sys.argv[2]) if len(sys.argv)>2 else 60;off=int(sys.argv[3]) if len(sys.argv)>3 else 0
K=K[off:off+N];s=130;c=10;im=Image.new('RGB',(c*s,(len(K)+c-1)//c*(s+12)))
d=ImageDraw.Draw(im)
for n,k in enumerate(K):
    a=z[k][[4,3,1]].astype(float);a=np.clip((a-1000)/3000,0,1)**.6*255
    im.paste(Image.fromarray(a.transpose(1,2,0).astype('uint8')).resize((s-2,s-2)),(n%c*s,n//c*(s+12)+12));d.text((n%c*s,n//c*(s+12)),k.split('_')[2][:8],fill='white')
im.save(f'out/sheet_{off}.png');print(im.size)
