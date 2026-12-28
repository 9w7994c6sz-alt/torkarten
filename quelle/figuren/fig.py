import numpy as np,math
from numba import njit,prange
from skimage.measure import marching_cubes
n=lambda v:np.asarray(v,float)/np.linalg.norm(v)
# Primitive: 0 Kegel(a,b,r1,r2[,Schnittebene am Ende]) 1 Ellipsoid(c,Achsen,Radien)
@njit(parallel=True,fastmath=True)
def field(O,h,sh,P,k,fold):
    out=np.empty(sh,np.float32)
    for i in prange(sh[0]):
        for j in range(sh[1]):
            for l in range(sh[2]):
                x=O[0]+i*h;y=O[1]+j*h;z=O[2]+l*h;d=9.
                for q in range(P.shape[0]):
                    p=P[q]
                    if p[0]==0:
                        ax,ay,az=p[1],p[2],p[3];bx,by,bz=p[4]-ax,p[5]-ay,p[6]-az;L2=bx*bx+by*by+bz*bz
                        t=((x-ax)*bx+(y-ay)*by+(z-az)*bz)/L2;tc=min(1.,max(0.,t))
                        e=math.sqrt((x-ax-tc*bx)**2+(y-ay-tc*by)**2+(z-az-tc*bz)**2)-(p[7]+(p[8]-p[7])*tc)
                        if p[9]>0:
                            L=math.sqrt(L2);e=max(e,(t-1)*L)
                    else:
                        u=x-p[1];v=y-p[2];w=z-p[3]
                        a=(u*p[4]+v*p[5]+w*p[6])/p[13];b=(u*p[7]+v*p[8]+w*p[9])/p[14];c=(u*p[10]+v*p[11]+w*p[12])/p[15]
                        r=math.sqrt(a*a+b*b+c*c);g=math.sqrt((a/p[13])**2+(b/p[14])**2+(c/p[15])**2)
                        e=r*(r-1)/(g+1e-9)
                    hh=max(k-abs(d-e),0.)/k;d=min(d,e)-hh*hh*k*.25
                if fold>0:
                    w1=math.sin(13*(x*.8-z*.6)+4*math.sin(5*z+3*y+1));w2=math.sin(17*(x*.5+z*.85)+4*math.sin(4*x+2*y));s=.9*(1-2*abs(w1)**.7)+.6*(1-2*abs(w2)**.8)
                    d+=fold*s
                out[i,j,l]=d
    return out
class G:
    def __init__(s): s.p=[];s.pts=[]
    def cone(s,a,b,r1,r2,cut=0): s.p.append([0,*a,*b,r1,r2,cut]+[0]*6);s.pts+=[np.array(a)+r1,np.array(a)-r1,np.array(b)+r2,np.array(b)-r2]
    def ell(s,c,X,Y,Z,r): s.p.append([1,*c,*X,*Y,*Z,*r]);m=max(r);s.pts+=[np.array(c)+m,np.array(c)-m]
    def mesh(s,h=.006,k=.03,fold=0.):
        P=np.array(s.p,float);Q=np.array(s.pts);lo=Q.min(0)-.04;hi=Q.max(0)+.04;sh=tuple(int(v) for v in np.ceil((hi-lo)/h))
        F=field(lo,h,sh,P,k,fold);v,f,_,_=marching_cubes(F,0.);return v*h+lo,f[:,::-1]
def ball(c,r=.11,sub=6):
    # Fußball: 32 Flächen, Rillen dazwischen
    ph=(1+5**.5)/2;ico=np.array([(0,a,b*ph) for a in(1,-1) for b in(1,-1)]);ico=np.vstack([ico,ico[:,[2,0,1]],ico[:,[1,2,0]]]);ico/=np.linalg.norm(ico[0])
    dod=np.array([(a,b,d) for a in(1,-1) for b in(1,-1) for d in(1,-1)]+[(0,a/ph,b*ph) for a in(1,-1) for b in(1,-1)]+[(a/ph,b*ph,0) for a in(1,-1) for b in(1,-1)]+[(b*ph,0,a/ph) for a in(1,-1) for b in(1,-1)],float);dod/=np.linalg.norm(dod[0])
    N,Mm=360,180;th=np.linspace(0,2*np.pi,N,endpoint=False);pp=np.linspace(0,np.pi,Mm)
    V=np.array([[math.sin(q)*math.cos(t),math.sin(q)*math.sin(t),math.cos(q)] for q in pp for t in th])
    a=np.arccos(np.clip(V@ico.T,-1,1))-.0;b=np.arccos(np.clip(V@dod.T,-1,1))+.045
    A=np.sort(np.hstack([a,b]),1);gap=A[:,1]-A[:,0];pent=(a.min(1)<b.min(1))
    rr=r*(1-.05*np.exp(-(gap/.03)**2));R=np.array([[.8,.36,-.48],[-.6,.48,-.64],[0,.8,.6]])
    f=[]
    for i in range(Mm-1):
        for j in range(N):
            p,q=i*N+j,i*N+(j+1)%N;f+=[(p,p+N,q+N),(p,q+N,q)]
    return (V*rr[:,None])@R.T+np.array(c),np.array(f),pent
def figure(J):
    """J: Pose. s=Achse zur linken Schulter, u=Rumpf nach oben, Gliedmaßen als Richtungen"""
    u=n(J['u']);s=np.array(J['s'],float);s=n(s-u*(s@u));f=np.cross(u,s)*-1  # Blickrichtung
    if f@np.array(J['f'])<0: f=-f
    p=np.array(J.get('p',(0,0,1.)),float);hs=np.array(J.get('hs',s),float);hs=n(hs-u*(hs@u));at=lambda a,b,c,o=p:o+a*s+b*f+c*u
    skin,shirt,shorts,sock,boot,hair,hand=G(),G(),G(),G(),G(),G(),G()
    bend=J.get('bend',0)
    ch=at(0,.012+bend*.5,.36);ne=at(0,-.005+bend,.49)
    hd=n(J.get('head',u));hf=np.array(J.get('look',f),float);hf=n(hf-hd*(hf@hd));hr=np.cross(hf,hd)
    hc=ne+hd*.185+hf*.022
    skin.cone(ne-u*.03,ne+hd*.12,.058,.052)
    skin.ell(hc+hd*.02-hf*.005,hr,hf,hd,(.074,.094,.098));skin.ell(hc-hd*.052+hf*.03,hr,hf,hd,(.052,.058,.062))
    skin.cone(hc+hd*.012+hf*.088,hc-hd*.026+hf*.104,.009,.014);skin.ell(hc+hd*.024+hf*.075,hr,hf,hd,(.05,.02,.011))
    for a in(1,-1): skin.ell(hc+hr*.075*a-hf*.005,hr,hf,hd,(.012,.02,.03))
    hair.ell(hc+hd*.048-hf*.022,hr,hf,hd,(.081,.092,.084));hair.ell(hc+hd*.10+hf*.03,hr,hf,hd,(.055,.055,.035))
    # Trikot
    shirt.ell(ch,s,f,u,(.182,.125,.175));shirt.ell(at(0,.02,.17),s,f,u,(.152,.118,.17));shirt.cone(at(0,0,.22),at(0,.0,-.055),.14,.158,1)
    shirt.cone(at(-.115,-.0,.445)+f*bend,at(.115,-.0,.445)+f*bend,.066,.066);shirt.cone(ne-u*.05,ne+hd*.018,.088,.066,1)
    for sd,a in(('L',1),('R',-1)):
        S=at(.182*a,-.005,.425)+f*bend;d1=n(J['ua'+sd]);d2=n(J['fa'+sd]);E=S+d1*.29;Wr=E+d2*.255
        skin.cone(S,E,.05,.038);skin.ell(S+d1*.14+d2*.012,*(lambda x:(x,np.cross(d1,x),d1))(n(np.cross(d1,[.3,.8,.52]))),(.047,.047,.09))
        skin.cone(E,Wr,.041,.026);skin.ell(E+d2*.075,*(lambda x:(x,np.cross(d2,x),d2))(n(np.cross(d2,[.3,.8,.52]))),(.043,.043,.085))
        shirt.cone(S-d1*.02,S+d1*.175,.074,.077,1)
        # Hand
        hn=n(np.cross(d2,J.get('palm'+sd,(0,1,.2))));pn=np.cross(d2,hn);H=Wr+d2*.045
        skin.ell(H,hn,pn,d2,(.036,.016,.048));hand.ell(H+d2*.012,hn,pn,d2,(.037,.013,.040))
        for q in range(4):
            o=(q-1.5)*.0205;dd=n(d2+hn*o*9+pn*.12);K=H+hn*o+d2*.034;L=[.036,.042,.040,.031][q];hand.cone(K,K+dd*L,.0095,.0088);hand.cone(K+dd*L,K+dd*L+n(dd+pn*.55)*L*.85,.0088,.0072)
        T=H-hn*.026-d2*.022;hand.cone(T,T+n(d2*.55-hn*.85)*.034,.0125,.0105);hand.cone(T+n(d2*.55-hn*.85)*.034,T+n(d2*.55-hn*.85)*.034+n(d2*.9-hn*.45)*.028,.0105,.008)
        # Bein
        Hp=p+hs*.092*a-u*.02;t1=n(J['th'+sd]);t2=n(J['sh'+sd]);Kn=Hp+t1*.43;An=Kn+t2*.41
        bk=-n(np.cross(np.cross(t2,J.get('kf'+sd,f)),t2))
        skin.cone(Hp,Kn,.09,.056);skin.ell(Kn-bk*.012,*(lambda x:(x,np.cross(t2,x),t2))(n(np.cross(t2,bk))),(.05,.052,.055))
        sock.cone(Kn+t2*.07,An+t2*.02,.055,.04);sock.ell(Kn+t2*.15+bk*.022,*(lambda x:(x,np.cross(t2,x),t2))(n(np.cross(t2,bk))),(.053,.055,.11));sock.cone(Kn+t2*.05,Kn+t2*.085,.06,.061)
        shorts.cone(Hp-t1*.02,Hp+t1*.25,.112,.125,1)
        ft=n(J.get('ft'+sd,-bk+t2*.35));fu=n(-t2+ft*(t2@ft));fr=np.cross(ft,fu)
        hl=An+t2*.028-ft*.03;toe=An+t2*.045+ft*.165
        boot.cone(hl,An+t2*.034+ft*.08,.042,.038);boot.cone(An+t2*.034+ft*.08,toe,.040,.027);boot.cone(An,hl+ft*.03,.043,.045);boot.ell(An+t2*.05+ft*.095,ft,fr,fu,(.095,.045,.026))
        for w,o in((-.045,.02),(-.045,-.02),(.09,.026),(.09,-.026),(.135,0)):
            K=An+t2*.062+ft*w+fr*o;boot.cone(K,K-fu*.026,.010,.008,1)
    shorts.ell(p+u*.0,hs,f,u,(.168,.13,.12));shorts.cone(p+u*.10,p-u*.02,.142,.15)
    out=dict(skin=skin.mesh(k=.035),hand=hand.mesh(h=.0025,k=.006),hair=hair.mesh(k=.03,fold=.004),shirt=shirt.mesh(h=.005,k=.05,fold=.0042),shorts=shorts.mesh(h=.005,k=.03,fold=.0045),sock=sock.mesh(k=.03),boot=boot.mesh(h=.004,k=.022))
    if 'ball' in J: v,f,pe=ball(J['ball']);q=pe[f].all(1);out['ball']=(v,f[~q]);out['pent']=(v,f[q])
    return out
POSE=dict(
 volley=dict(u=(-.52,.05,.85),s=(.8,.25,.45),f=(.35,-.95,.1),hs=(.75,.35,.35),p=(0,0,.95),uaL=(.55,.35,-.45),faL=(.8,-.35,.2),uaR=(-.93,-.2,.25),faR=(-.75,-.3,.6),thL=(.93,-.3,.18),shL=(.98,-.12,.1),ftL=(.72,-.2,-.35),kfL=(.1,-.4,.9),thR=(.16,-.1,-.98),shR=(-.13,.12,-.98),kfR=(.5,-.85,0),ftR=(.75,-.65,0),look=(.8,-.6,-.05),head=(-.2,-.1,.95),ball=(1.12,-.2,1.22)),
 bike=dict(u=(-.93,-.05,-.22),s=(.05,-1,.05),f=(-.2,0,1),p=(0,0,1.15),uaL=(-.25,-.85,-.4),faL=(-.35,-.55,-.75),uaR=(-.1,.8,-.45),faR=(-.4,.45,-.8),thL=(.5,-.12,.86),shL=(.08,-.05,1),ftL=(-.75,0,.55),kfL=(-1,0,.2),thR=(.93,.1,.1),shR=(.55,.05,-.83),kfR=(.7,0,.6),ftR=(.8,0,-.6),head=(-.8,-.05,.35),look=(.2,-.25,.95),ball=(-.02,-.1,2.32)),
 header=dict(u=(-.2,0,.98),s=(.35,-.93,.05),f=(1,-.4,.1),bend=.035,p=(0,0,1.),uaL=(-.55,-.65,.15),faL=(.05,-.6,.75),uaR=(.35,.75,.3),faR=(.7,.2,.65),thL=(.12,-.12,-.98),shL=(-.9,-.1,-.4),kfL=(1,-.3,-.1),ftL=(-.55,-.1,-.85),thR=(-.35,.12,-.92),shR=(-.78,.1,-.62),kfR=(1,-.3,0),ftR=(-.45,0,-.9),head=(.22,-.05,.97),look=(.95,-.35,.2),ball=(.42,-.2,1.83)),
 jubel=dict(u=(.03,.1,.99),s=(.98,.15,.05),f=(-.15,-1,.1),bend=.03,p=(0,0,1.05),uaL=(.88,-.05,.42),faL=(.6,-.12,.8),uaR=(-.9,-.1,.35),faR=(-.55,-.15,.83),thL=(.22,-.72,-.62),shL=(.02,.55,-.85),kfL=(.2,-1,0),ftL=(.2,-.15,-.95),thR=(-.16,.18,-.97),shR=(-.1,.5,-.86),kfR=(-.1,-1,0),ftR=(-.1,-.1,-1),head=(.04,.12,.98),look=(-.15,-.95,.3)),
 schuss=dict(u=(-.12,.02,.99),s=(.55,-.82,.05),f=(.85,-.55,-.05),hs=(.25,-.95,0),p=(0,0,.93),uaR=(.62,.55,-.25),faR=(.75,-.25,.3),uaL=(-.75,-.6,.05),faL=(-.6,-.55,.55),thL=(-.5,-.2,-.84),shL=(-.86,-.05,.32),kfL=(.8,-.2,-.6),ftL=(-.5,0,.8),thR=(.42,.0,-.9),shR=(-.2,.05,-.97),kfR=(1,-.2,0),ftR=(.97,-.25,0),head=(.12,-.04,.98),look=(.85,-.4,-.35),ball=(.5,-.32,.115)))
if __name__=='__main__':
    import pickle,sys
    for k,J in POSE.items():
        M=figure(J);pickle.dump(M,open(k+'.pkl','wb'));print(k,{a:len(b[0]) for a,b in M.items()})
