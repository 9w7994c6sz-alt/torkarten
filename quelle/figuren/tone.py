import cv2,numpy as np,os
MAP=dict(common=['0a0f1c','3c4660','8f9bb0','d9e0ea','ffffff'],rare=['02191c','0b4a50','2c9aa0','9beef0','ffffff'],epic=['1f0410','6a1436','c13a68','ff9ab8','fff0f5'],legendary=['1c0f02','6b3f08','c98d1e','ffd66e','fff8e0'],iconic=['2a1a04','8a5c14','dfa934','ffe596','ffffff'])
def tone(i,cols):
    a=i[...,3];g=cv2.cvtColor(i[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32)/255;g=np.clip(g,0,1)**.9
    C=np.array([[int(c[k:k+2],16) for k in(4,2,0)] for c in cols],np.float32);X=[0,.18,.45,.78,1]
    o=np.dstack([np.interp(g,X,C[:,k]) for k in range(3)]+[a]).astype(np.uint8);return o
if __name__=='__main__':
    os.makedirs('img',exist_ok=True);T=[]
    for p in 'volley bike header jubel schuss'.split():
        i=cv2.imread(f'f_{p}.png',-1);R=[]
        for r,c in MAP.items():
            o=tone(i,c);cv2.imwrite(f'img/{p}-{r}.webp',cv2.resize(o,(560,560),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82])
            if r in('legendary','iconic'): cv2.imwrite(f'big_{p}_{r}.png',o)
            q=cv2.resize(o,(420,420),interpolation=cv2.INTER_AREA).astype(float);a=q[...,3:]/255;R.append((q[...,:3]*a+np.array([92,30,12])*(1-a)).astype('uint8'))
        T.append(cv2.vconcat(R))
    cv2.imwrite('T.png',cv2.hconcat(T))
