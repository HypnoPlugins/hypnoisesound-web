import math,random
random.seed(7)
C=1000.0
out=[]
def P(r,t): return (C+r*math.cos(t), C+r*math.sin(t))
def poly(pts,col,w,op=1,close=False,fill="none"):
    d="M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)+("Z" if close else "")
    out.append(f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linejoin="miter"/>')
def arcpts(r,t0,t1,n=None):
    n=n or max(2,int(abs(t1-t0)*r/6))
    return [P(r,t0+(t1-t0)*i/n) for i in range(n+1)]
def ring(r,col,w,op=1): out.append(f'<circle cx="{C}" cy="{C}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}"/>')
def band(r0,r1,col): out.append(f'<circle cx="{C}" cy="{C}" r="{(r0+r1)/2}" fill="none" stroke="{col}" stroke-width="{r1-r0}"/>')
# polar stepped path: list of (dtheta_steps, dr) moves
def stepped(r,t,moves,st_t,st_r,col,w,op=1,par=True):
    if par and w>=4:
        for off in (-11,11):
            stepped(r+off,t,moves,st_t,st_r,col,1.4,op*.75,False)
    pts=[P(r,t)]
    for kind,n in moves:
        if kind=='t':
            t2=t+n*st_t; pts+=arcpts(r,t,t2)[1:]; t=t2
        else:
            r+=n*st_r; pts.append(P(r,t))
    poly(pts,col,w,op)
BG='#07060b'
BLUE='#3d6fd1';BLUE2='#2a4f9e';GREEN='#5fae7a';VIO='#7d6ce0';GOLD='#f2c14e';CREAM='#efd9a8';TER='#c4643a';TEAL='#4fb8b0';PINK='#e07a6a'
# background bands
band(0,1000,BG)
for gy in range(0,2000,26):
    for gx in range(0,2000,26):
        dx,dy=gx-C,gy-C
        if dx*dx+dy*dy<1000*1000: continue
        x,y=gx+(13 if (gy//26)%2 else 0),gy
        out.append(f'<path d="M{x-6} {y}h4v-4h4v4h4v4h-4v4h-4v-4h-4z" fill="none" stroke="{GREEN}" stroke-width="1.2" stroke-opacity=".55"/>')
for k in range(4):
    pass
band(560,980,'#0b1020'); band(330,560,'#0a0d18'); band(180,330,'#120a08'); band(0,180,'#160c06')
# --- fine green kene filler in outer zone (small stepped crosses)
for rr in range(590,965,15):
    n=int(2*math.pi*rr/24)
    for i in range(n):
        t=2*math.pi*i/n+(rr%44)/rr
        s=4.5/rr
        stepped(rr,t,[('t',1),('r',1),('t',1),('r',1),('t',1),('r',-1),('t',1),('r',-1),('t',1)],s,3.2,GREEN,1.4,.8,False)
# --- outer meander band (blue) between 860-960 with violet diamonds
def meander(r0,r1,N,col,w,op=1):
    for k in range(N):
        t0=2*math.pi*k/N; dt=2*math.pi/N
        h=(r1-r0)
        st=dt/8
        stepped(r0,t0,[('t',2),('r',h/ (h/ (h/4)) if False else 0)],st,1,col,w,op)
for k in range(12):
    t0=2*math.pi*k/12; dt=2*math.pi/12
    # big kene line: hook shape across 700-940
    st=dt/12
    stepped(940,t0,[('t',3),('r',-2),('t',2),('r',-3),('t',2),('r',2),('t',2),('r',3),('t',3)],st,40,BLUE,7,.95)
    stepped(620,t0,[('t',1),('r',2),('t',2),('r',-1),('t',2),('r',1),('t',2),('r',-2),('t',5)],st,28,BLUE,5,.95)
    stepped(700,t0+dt/2,[('t',-2),('r',2),('t',1),('r',2),('t',2),('r',-2),('t',1),('r',-2),('t',-2)],st,30,VIO,5,.9)
    # diamond (stepped) in violet at mid
    tm=t0+dt/2; rm=830
    for s,col,w in [(1.0,VIO,4),(0.6,'#a99bff',3)]:
        a=st*1.6*s; b=36*s
        poly([P(rm-b,tm),P(rm-b,tm+a/2),P(rm-b/2,tm+a/2),P(rm-b/2,tm+a),P(rm+b/2,tm+a),P(rm+b/2,tm+a/2),P(rm+b,tm+a/2),P(rm+b,tm-a/2),P(rm+b/2,tm-a/2),P(rm+b/2,tm-a),P(rm-b/2,tm-a),P(rm-b/2,tm-a/2),P(rm-b,tm-a/2)],col,w,1,True)
    x,y=P(rm,tm); out.append(f'<rect x="{x-9}" y="{y-9}" width="18" height="18" fill="{VIO}" transform="rotate({math.degrees(tm)+45:.1f} {x:.1f} {y:.1f})"/>')
    # teal / gold beads on the 975 ring
    x,y=P(972,t0); out.append(f'<rect x="{x-14}" y="{y-8}" width="28" height="16" fill="{TEAL}" transform="rotate({math.degrees(t0)+90:.1f} {x:.1f} {y:.1f})"/>')
ring(985,BLUE2,10); ring(968,'#000',2,.6)
# --- gold ring with teal/peach beads at 560
band(548,566,'#e8b65a')
for k in range(16):
    t=2*math.pi*k/16
    x,y=P(557,t); col=[TEAL,PINK][k%2]
    out.append(f'<rect x="{x-11}" y="{y-11}" width="22" height="22" fill="{col}" transform="rotate({math.degrees(t):.1f} {x:.1f} {y:.1f})"/>')
# --- inner blue ring 340-540: kene meanders + fine blue filler
for rr in range(350,545,13):
    n=int(2*math.pi*rr/20)
    for i in range(n):
        t=2*math.pi*i/n+(rr%36)/rr; s=4/rr
        stepped(rr,t,[('t',1),('r',1),('t',1),('r',1),('t',1),('r',-1),('t',1),('r',-1),('t',1)],s,3,'#5b8be8',1.3,.75,False)
for k in range(8):
    t0=2*math.pi*k/8; dt=2*math.pi/8; st=dt/10
    stepped(530,t0,[('t',2),('r',-3),('t',2),('r',2),('t',2),('r',-2),('t',2),('r',3),('t',2)],st,30,'#8fb0ff',5,.95)
    stepped(360,t0+dt/2,[('t',-2),('r',2),('t',1),('r',2),('t',2),('r',-2),('t',1),('r',-2),('t',-2)],st,25,CREAM,4,.9)
ring(340,'#d9a54a',6)
# --- terracotta inner ring 190-330
for k in range(10):
    t0=2*math.pi*k/10; dt=2*math.pi/10; st=dt/8
    stepped(320,t0,[('t',2),('r',-2),('t',1),('r',-2),('t',2),('r',2),('t',1),('r',2),('t',2)],st,30,TER,5,1)
    stepped(210,t0+dt/2,[('t',-1),('r',2),('t',2),('r',-1),('t',-2),('r',1)],st,25,CREAM,3,.9)
for rr in range(200,330,11):
    n=int(2*math.pi*rr/20)
    for i in range(n):
        t=2*math.pi*i/n+(rr%28)/rr; s=3.5/rr
        stepped(rr,t,[('t',1),('r',1),('t',1),('r',-1),('t',1)],s,3,'#b8683c',1.2,.8,False)
ring(190,'#c98a3a',5); ring(180,'#000',3,.8)
# --- centre rosette (gold)
for k in range(8):
    t=2*math.pi*k/8; st=math.pi/40
    stepped(30,t,[('r',3),('t',1),('r',2),('t',-2),('r',1),('t',2),('r',-1),('t',1),('r',-2)],st,22,GOLD,4,1)
    x,y=P(140,t); out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="none" stroke="{GOLD}" stroke-width="3"/>')
ring(160,GOLD,3,.9); ring(110,TER,3); ring(60,GOLD,4)
out.append(f'<circle cx="{C}" cy="{C}" r="22" fill="{GOLD}"/>')
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="2000" height="2000" viewBox="0 0 2000 2000"><rect width="2000" height="2000" fill="{BG}"/>'+"".join(out)+'</svg>'
open('/private/tmp/claude-501/s/135390719986/scratchpad/mand/m.svg','w').write(svg)
print(len(svg))
