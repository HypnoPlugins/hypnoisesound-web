from collections import deque
G=80; cell=10; H=G//2
prim=set()
def put(i,j):
    for a,b in [(i,j),(j,i)]:
        for x,y in [(a,b),(G-1-a,b),(a,G-1-b),(G-1-a,G-1-b)]:
            prim.add((x%G,y%G))
def line(pts):
    for (a,b),(c,d) in zip(pts,pts[1:]):
        if a==c:
            for y in range(min(b,d),max(b,d)+1): put(a,y)
        else:
            for x in range(min(a,c),max(a,c)+1): put(x,b)
# stepped diagonal from corner to centre (stairs of 3)
p=[(0,0)];x=y=0
while x<H-4:
    x+=3;p.append((x,y));y+=3;p.append((x,y))
line(p)
# central cross
line([(H-9,H),(H,H)]); line([(H,H-9),(H,H)])
# square-spiral hooks hanging off the stairs
def hook(x,y,s):
    line([(x,y),(x,y+s),(x+s,y+s),(x+s,y+2),(x+3,y+2),(x+3,y+s-3)])
hook(6,15,10); hook(18,27,8); hook(3,30,7)
# edge midpoint motif (meets neighbour tile): stepped diamond
for k in range(6): put(H-k,0+k) ; put(H+k,0+k)
line([(H-12,5),(H-12,10),(H-6,10)])
# distance transform (toroidal)
INF=10**9; dist=[[INF]*G for _ in range(G)]; q=deque()
for (i,j) in prim: dist[i][j]=0;q.append((i,j))
while q:
    i,j=q.popleft()
    for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
        a,b=(i+di)%G,(j+dj)%G
        if dist[a][b]>dist[i][j]+1: dist[a][b]=dist[i][j]+1;q.append((a,b))
W=G*cell
out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}"><rect width="{W}" height="{W}" fill="#08070c"/>']
# primary as filled cells
d=''.join(f'M{i*cell} {j*cell}h{cell}v{cell}h-{cell}z' for i,j in prim)
out.append(f'<path d="{d}" fill="#3f68c0"/>')
# secondary contour lines at distance thresholds
cols={2:('#e8b65a',1.6),4:('#5fae7a',1.6),6:('#7d6ce0',1.6),8:('#c4643a',1.5),10:('#5fae7a',1.4),12:('#4f7fdc',1.3)}
for t,(col,w) in cols.items():
    segs=[]
    for i in range(G):
        for j in range(G):
            a=dist[i][j]>=t
            b=dist[(i+1)%G][j]>=t
            if a!=b: segs.append(f'M{(i+1)*cell} {j*cell}v{cell}')
            b=dist[i][(j+1)%G]>=t
            if a!=b: segs.append(f'M{i*cell} {(j+1)*cell}h{cell}')
    out.append(f'<path d="{"".join(segs)}" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="square"/>')
# tiny crosses where far from everything
for i in range(G):
    for j in range(G):
        if dist[i][j]>=14 and (i+j)%2==0:
            x,y=i*cell+cell/2,j*cell+cell/2
            out.append(f'<path d="M{x-3} {y}h6M{x} {y-3}v6" stroke="#5fae7a" stroke-width="1.2"/>')
out.append('</svg>')
open('cloth.svg','w').write(''.join(out))
print(len(prim))
