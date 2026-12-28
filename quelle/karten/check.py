import json,subprocess,glob,cv2,os,re
D=json.load(open('deck.json'));import pdf
try:
    from pyzbar.pyzbar import decode;dec=lambda i:(decode(i) or [None])[0];g=lambda r:r.data.decode() if r else ''
except Exception:
    q=cv2.QRCodeDetector();dec=lambda i:q.detectAndDecode(i)[0];g=lambda r:r
os.makedirs('pg',exist_ok=True)
for k,n in(('cl','Champions-League'),('pl','Premier-League')):
    for f in glob.glob('pg/*'):os.remove(f)
    subprocess.run(['pdftoppm','-r','200','-jpeg',f'Torkarten-{n}.pdf','pg/p'],check=True)
    F=sorted(glob.glob('pg/*.jpg'));L=[x for x in D if x['k']==k];s=200/25.4;ok=bad=0
    for i,x in enumerate(L):
        im=cv2.imread(F[i//9*2+1]);c=2-i%9%3;r=i%9//3
        X=(7.5+c*66)*s-(1.5*s*0);Y=((297-270)/2+r*91)*s;X=((210-195)/2+c*66)*s
        cr=im[int(Y):int(Y+88*s),int(X):int(X+63*s)]
        t=g(dec(cr))
        if t==pdf.url(x):ok+=1
        else:bad+=1;print('FEHLER',x['id'],t,pdf.url(x))
    print(n,'Seiten',len(F),'QR ok',ok,'fehler',bad)
    fr=[cv2.resize(cv2.imread(f),None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA) for f in F[::2]]
    while len(fr)%4: fr.append(fr[0]*0+255)
    rows=[cv2.hconcat(fr[j:j+4]) for j in range(0,len(fr),4)]
    for j in range(0,len(rows),2): cv2.imwrite(f'S-{k}-{j//2}.png',cv2.vconcat(rows[j:j+2]))
print(len(D),len({(x['n'],x['d'],x['m']) for x in D}),'ohne stadion',[x['id'] for x in D if not x['o']],'ids',len({x['id'] for x in D}))
