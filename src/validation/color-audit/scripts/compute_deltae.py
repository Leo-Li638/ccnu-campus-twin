import numpy as np, json, math, sys, os
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
def arr(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)
def hx(m): return '#%02x%02x%02x'%tuple(int(round(float(v))) for v in m)
def lab(rgb):
    c=np.array(rgb,dtype=float)/255.0; c=np.where(c>0.04045,((c+0.055)/1.055)**2.4,c/12.92)
    M=np.array([[0.4124564,0.3575761,0.1804375],[0.2126729,0.7151522,0.0721750],[0.0193339,0.1191920,0.9503041]])
    xyz=M@c; xyz=xyz/np.array([0.95047,1.0,1.08883]); f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.array([116*f[1]-16,500*(f[0]-f[1]),200*(f[1]-f[2])])
def de2000(l1,l2):
    L1,a1,b1=l1; L2,a2,b2=l2; avgL=(L1+L2)/2; C1=math.hypot(a1,b1); C2=math.hypot(a2,b2); avgC=(C1+C2)/2
    G=0.5*(1-math.sqrt(avgC**7/(avgC**7+25**7))) if avgC>0 else 0.5
    a1p=(1+G)*a1; a2p=(1+G)*a2; C1p=math.hypot(a1p,b1); C2p=math.hypot(a2p,b2)
    h1p=math.degrees(math.atan2(b1,a1p))%360 if (a1p or b1) else 0; h2p=math.degrees(math.atan2(b2,a2p))%360 if (a2p or b2) else 0
    dLp=L2-L1; dCp=C2p-C1p; dhp=0
    if C1p*C2p!=0:
        dhp=h2p-h1p
        if dhp>180: dhp-=360
        elif dhp<-180: dhp+=360
    dHp=2*math.sqrt(C1p*C2p)*math.sin(math.radians(dhp/2)); avgLp=(L1+L2)/2; avgCp=(C1p+C2p)/2; avghp=h1p+h2p
    if C1p*C2p!=0:
        if abs(h1p-h2p)<=180: avghp=(h1p+h2p)/2
        elif h1p+h2p<360: avghp=(h1p+h2p+360)/2
        else: avghp=(h1p+h2p-360)/2
    T=1-0.17*math.cos(math.radians(avghp-30))+0.24*math.cos(math.radians(2*avghp))+0.32*math.cos(math.radians(3*avghp+6))-0.20*math.cos(math.radians(4*avghp-63))
    dTheta=30*math.exp(-((avghp-275)/25)**2); Rc=2*math.sqrt(avgCp**7/(avgCp**7+25**7)) if avgCp>0 else 0; Sl=1+0.015*(avgLp-50)**2/math.sqrt(20+(avgLp-50)**2); Sc=1+0.045*avgCp; Sh=1+0.015*avgCp*T; Rt=-math.sin(math.radians(2*dTheta))*Rc
    return math.sqrt((dLp/Sl)**2+(dCp/Sc)**2+(dHp/Sh)**2+Rt*(dCp/Sc)*(dHp/Sh))
S='Leo-Li638__ccnu-campus-twin/src/validation/color-audit/screenshots/'
REG={
'gate_stone':('gate.png',(930,380,1100,580),'stone','#cfc0b2','官网正门石材中亮面'),
'gate_tablet':('gate.png',(490,362,800,398),'tablet','#ddd0bc','官网正门校名石底'),
'gate_ink':('gate.png',(490,362,800,398),'dark','#141719','官网正门校名字色'),
'old_wall':('oldlib.png',(350,500,1000,650),'warm','#c6b48f','知乎旧图淡黄墙(曝光归一)'),
'old_eave':('oldlib.png',(340,490,1000,545),'red','#7e4038','知乎旧图砖红檐(曝光归一)'),
'dun_wall':('dunpin.png',(540,340,860,510),'warm','#c6b48f','无实拍·暂定淡黄'),
'dun_trim':('dunpin.png',(540,340,860,510),'bright','#d8d5c9','无实拍·暂定米白'),
'new_wall':('newlib.png',(220,340,1080,600),'red','#8a4c3e','无实拍·文字方向暂定红棕'),
'new_glass':('newlib.png',(240,490,390,590),'teal','#6a8bbe','无实拍·暂定玻璃'),
'gym_wall':('gym.png',(300,380,1000,440),'bright','#b5b7b1','官网体育馆浅灰墙'),
'gym_glass':('gym.png',(300,450,1000,500),'teal','#6298b5','官网体育馆蓝绿玻璃'),
'hon_wall':('hongyi.png',(350,620,700,800),'warm','#e9e0c5','搜狐/长师官微2017米色门架'),
'hon_glass':('hongyi.png',(780,610,1040,810),'cyan_dark','#5a6f6e','搜狐/长师官微2017玻璃'),
'hon_sign':('hongyi.png',(780,720,1020,790),'red','#994445','搜狐/长师官微2017红字'),
'main_wall':('main.png',(300,360,520,480),'bright','#d7dee4','官网22222墙面'),
'main_glass':('main.png',(700,420,790,600),'blue','#5886b1','官网22222玻璃'),
'dorm_wall':('dorm.png',(300,370,900,560),'bright','#e3ded2','官网宿舍米白墙'),
'dorm_trim':('dorm.png',(150,340,1050,590),'trim','#8d9db4','官网宿舍蓝灰腰线'),
}
def sample(png,box,kind):
    a=arr(S+png); x0,y0,x1,y1=box; r=a[y0:y1,x0:x1].reshape(-1,3); L=r.mean(axis=1); sat=r.max(axis=1)-r.min(axis=1)
    if kind=='warm': m=(L>110)&(r[:,0]>r[:,2]+8)&(r[:,1]>r[:,2]+2)
    elif kind=='stone': m=(L>120)&(r[:,0]>r[:,2]+6)&(sat<45)
    elif kind=='bright': m=(L>150)&(sat<35)
    elif kind=='tablet': m=(L>170)&(r[:,0]>r[:,2]+15)&(sat<55)
    elif kind=='trim': m=(r[:,2]>r[:,0]+5)&(L>105)&(L<190)&(sat<70)
    elif kind=='dark': m=(L<85)
    elif kind=='red': m=(r[:,0]>r[:,1]+15)&(r[:,0]>r[:,2]+15)&(L>60)
    elif kind=='teal': m=(r[:,1]>r[:,0]+12)&(r[:,2]>r[:,0]+15)&(L>50)&(L<190)
    elif kind=='blue': m=(r[:,2]>r[:,0]+15)&(r[:,2]>r[:,1]+4)&(L>60)
    elif kind=='cyan_dark': m=(L<140)&(r[:,1]>r[:,0])&(r[:,2]>r[:,0]+2)
    x=r[m]; return np.median(x,axis=0), len(x)
round_name=sys.argv[1] if len(sys.argv)>1 else 'r1'
rows=[]; per={}
for k,(png,box,kind,tgt,note) in REG.items():
    rgb,n=sample(round_name+'_'+png,box,kind); t=np.array([int(tgt[i:i+2],16) for i in (1,3,5)],dtype=float)
    d=de2000(lab(t),lab(rgb)); b=k.split('_')[0]; per.setdefault(b,[]).append(d)
    rows.append({'key':k,'render':hx(rgb),'target':tgt,'dE00':round(d,2),'n':n,'note':note})
    print(f'{k:12s} render={hx(rgb)} target={tgt} dE00={d:5.2f} n={n}')
print('--- per building ---')
for b,v in per.items(): print(f'{b:6s} mean={np.mean(v):5.2f} max={max(v):5.2f} '+('PASS' if np.mean(v)<=8 and max(v)<=12 else 'FAIL'))
json.dump({'round':round_name,'rows':rows,'per':{b:[round(float(x),2) for x in v] for b,v in per.items()}},open(f'_de_{round_name}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
