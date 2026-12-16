"""Editable primitives for illustrated method figures. Run with an output SVG path."""
from contextlib import contextmanager
from pathlib import Path
import math
import sys
from pen import Fig, width, K, D, B, T, O, W, ICE, MINT, SAND

# Strong stroke / close background / light stroke / distant background
TONES = {
    'blue': (B, ICE, '#A9BEDD', '#F0F5FD'),
    'amber': (O, SAND, '#D99555', '#FFF3E2'),
    'green': (T, MINT, '#9BCAC1', '#EEF8F6'),
    'gray': (D, '#EFF3F7', '#AABBCF', '#F5F8FB'),
}

class Diagram(Fig):
    def arrow(self, ps, c=D, lw=3.2, dash="", head=13, halo=0, name="flow", *, open_tip=False):
        """A short solid tip sits flush against its target. Pass open_tip for a route overlay."""
        if open_tip:
            return super().arrow(ps,c,lw,dash,head,halo,name)
        if len(ps)<2 or tuple(ps[-1])==tuple(ps[-2]):
            raise ValueError("Give the final segment a direction")
        x,y=ps[-1]
        dx,dy=x-ps[-2][0],y-ps[-2][1]
        distance=math.hypot(dx,dy)
        u,v=dx/distance,dy/distance
        h=min(head,distance*.86)
        a,b=x-u*h,y-v*h
        tail=list(ps[:-1])+[(x-.82*h*u,y-.82*h*v)]
        with self.group(name):
            if halo:
                self.line(ps,W,lw+halo)
            self.line(tail,c,lw,dash)
            self.path(f'M{x} {y} L{a+h*.48*v} {b-h*.48*u} L{a-h*.48*v} {b+h*.48*u} Z',None,0,fill=c)

    @contextmanager
    def region(self, name, x, y, w, h, tone='blue', *, strong=False, radius=19):
        """Explicit containment. Keep unboxed steps in group() instead."""
        accent, fill, stroke, wash = TONES[tone]
        with self.group(name):
            self.rect(x,y,w,h,fill if strong else wash,accent if strong else stroke,radius,2.4 if strong else 2)
            yield self

    def relation(self, name, points, color=D, *, detail=False):
        """Use a leader without a tip for identity or magnification."""
        if detail:
            self.line(points,color,2,'7 7',name=name)
        else:
            self.arrow(points,color,3.1,head=13,name=name)

    def transfer(self, name, x1, x2, y, label, color=D, z=29, bold=False):
        """Horizontal transfer with a true gap under its label."""
        mid=(x1+x2)/2
        reach=width(label,z,bold,font=self.font)/2+13
        sign=1 if x1<x2 else -1
        if abs(x1-x2)/2 < reach+22:
            raise ValueError('Use a shorter label or a wider channel: '+label)
        with self.group(name):
            self.line([(x1,y),(mid-sign*reach,y)],color,3)
            self.t(mid,y,label,z,K,bold)
            self.arrow([(mid+sign*reach,y),(x2,y)],color,3,head=13)

    def operator(self, name, x, y, glyph, tone='green', radius=24):
        """Connect separate inputs to the circumference, then draw the output."""
        with self.group(name):
            self.dot(x,y,radius,W,TONES[tone][0],2.6)
            self.eq(x,y,glyph,round(radius*1.38),K)

    def stage(self, name, x, y, letter, tone='blue', r=24):
        with self.group(name):
            a,b,_,_=TONES[tone]
            self.dot(x,y,r,b,a,2.3)
            self.t(x,y,letter,r*1.29,K,True)

def cart(f,name,x,y,s,loaded=True):
    # Cart centered at x with its floor at y. Widths 78 (cart) and 132 (parcel).
    with f.group(name):
        f.raw(f'<g transform="translate({x} {y}) scale({s})">')
        f.raw('<ellipse cx="0" cy="-2" rx="48" ry="6" fill="#26384c" opacity=".14"/>')
        for side in (-1,1):
            a=side*31
            f.rect(a-8,-33,16,32,'#172638','#13253d',6,2)
            for b in (-25,-17,-9):f.line([(a-5,b),(a+5,b)],'#637998',1.25)
        f.rect(-36,-48,72,39,'url(#paint)','#142f4c',11,2)
        f.rect(-27,-41,54,25,'#142c43','#577086',10,1.3)
        for a in (-11,11):f.rect(a-2.7,-35,5.4,11,'#76fada',None,2.7)
        f.rect(-39,-54,78,9,'#457bab','#163450',3,2)
        if loaded:
            f.rect(-66,-123,132,68,'url(#kraft)','#72411a',2,1.5)
            f.path('M-66 -123 L-51 -134 H51 L66 -123 Z','#72411a',1.5,fill='#f3d7a4')
            f.rect(-9,-123,18,67,'#eed8a8',None,0)
            f.path('M-9 -123L-7 -134H7L9 -123Z',None,0,fill='#fff0c5')
            f.rect(21,-106,31,22,'#fffaf0','#865a2d',1,1)
            for a in [25,28,33,36,39,44,47]:f.line([(a,-102),(a,-89)],'#534139',1.8)
            for a in [-48,-35]:f.arrow([(a,-67),(a,-85)],'#72411a',2,head=4)
        f.raw('</g>')

def rack(f,x,y,w,h):
    f.rect(x,y,w,h,'#adc2d3','#39566f',5,2)
    f.rect(x+5,y+5,w-10,h-10,'#ccdae5',None,2)
    for v in [y+10,y+h-12]:f.line([(x+6,v),(x+w-6,v)],'#8198ac',2)
    for i in range(int(w//38)):
        j=x+12+i*36
        if j+21<x+w-3:
            f.rect(j,y+16,21,h-32,'#f0d1a3','#9a6f3c',2,1.3)
            f.line([(j+10,y+18),(j+10,y+h-18)],'#fff0cd',4)

def opening(f,name,x,y,gap,tone):
    # All three widths share one scale: 78 < 96 < 132 < 164.
    a=TONES[tone][0]
    scale=1.33
    d=gap*scale/2
    with f.group(name):
        f.rect(x-204,y,408,226,W,'#A9BEDD',12,1.8)
        f.line([(x-192,y+205),(x+192,y+205)],'#93a5b7',2)
        cart(f,'load-'+name,x,y+204,scale)
        for side in (-1,1):
            start=x-191 if side<0 else x+d
            f.rect(start,y+20,191-d,184,'#d4e1ed','#607c96',2,2)
            for j in (0,1,2):
                top=y+27+58*j
                f.rect(start+7,top,177-d,46,'#9aaec0',None,0)
                f.rect(start+12,top+5,167-d,39,'#b6c9d8','#7d98b1',1,1)
                f.rect(start+(191-d)/2-15,top+11,30,8,'#f5f8fa',None,2)
            edge=x+d*side
            f.line([(edge,y+10),(edge,y+211)],a,3.4)
            load=x+side*66*scale
            if d<66*scale:
                f.rect(min(load,edge),y+38,abs(load-edge),91,'url(#hatch)',a,1,1.7)
            else:
                f.line([(load,y+25),(load,y+140)],a,1.8,'4 4')
                f.line([(load,y+93),(edge,y+93)],a,3)
                for z in [load,edge]:f.line([(z,y+86),(z,y+100)],a,2.2)

def demo(out):
    f=Diagram(2056,656,'Illustrative clearance check for a loaded cart')
    f.defs.extend([
        '<linearGradient id="paint" x2="0" y2="1"><stop stop-color="#ffffff"/><stop offset=".72" stop-color="#e6f3ff"/><stop offset="1" stop-color="#779ab4"/></linearGradient>',
        '<linearGradient id="kraft" x2=".2" y2="1"><stop stop-color="#eabc7e"/><stop offset="1" stop-color="#c28b4a"/></linearGradient>',
        '<pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M-2 2L2 -2M0 12L12 0M10 14L14 10" fill="none" stroke="#b85000" stroke-width="3"/></pattern>'])
    with f.group('task'):
        f.rect(12,9,122,57,'#8f1f32',None,25)
        f.t(73,36,'Goal',36,W,True)
        f.t(159,36,'Deliver the parcel by the shortest safe route.',37,K,True,'l')
    with f.group('map'):
        f.t(244,129,'Two routes to the dock',35,K,True)
        f.rect(13,167,469,414,'#fbf9f4','#a8b5bf',16,2)
        for i in range(1,10):
            x=13+47*i
            f.line([(x,185),(x,567)],'#e5e2d8',1.3)
        for j in range(1,9):
            y=167+46*j
            f.line([(28,y),(469,y)],'#e5e2d8',1.3)
        # A and B are 48 and 82 units on this plan with a parcel width of 66.
        for x,w in [(23,72),(143,180),(405,67)]:rack(f,x,330,w,90)
        f.arrow([(148,491),(364,491),(364,226),(152,226)],T,5,head=16,halo=5)
        f.arrow([(119,472),(119,244)],O,4.8,'11 9',head=15,halo=5)
        f.stage('plan-a',119,298,'A','amber')
        f.stage('plan-b',364,298,'B','green')
        f.rect(67,186,104,52,'#f3fbf9',T,7,2.5)
        f.t(119,210,'Dock',29,K,True)
        f.rect(86,477,66,44,'#e7b579','#754619',3,2)
        f.line([(119,480),(119,518)],'#ffedc8',9)
        f.t(119,549,'Start',29,K,True)
        f.t(240,619,'A is shorter than B.',30,K,True)
    f.arrow([(486,367),(573,367)],D,3.3)
    with f.region('clearance',580,94,916,546,'blue',strong=True):
        f.t(1038,133,'(a) Clearance check',38,B,True)
        f.t(1038,186,'Compare each gap with the loaded width.',33,K,True)
        for name,x,tone,gap,caption,sub in [('A',814,'amber',96,'Narrow opening','The parcel hits both sides.'),('B',1262,'green',164,'Wide opening','The parcel clears both sides.')]:
            f.stage('passage-'+name,x-154,248,name,tone)
            f.t(x+23,248,caption,32,K,True)
            opening(f,name,x,292,gap,tone)
            f.t(x,560,sub,29)
        f.line([(1038,225),(1038,590)],'#a9bedd',1.8)
        f.t(1038,608,'Only B leaves room for the load.',31,K,True)
    f.arrow([(1496,422),(1614,422)],B,3.4)
    f.t(1556,391,'Safe',29,K,True)
    f.t(1556,454,'routes',29,K,True)
    with f.region('choose',1620,143,420,394,'green',strong=True):
        f.t(1830,184,'(b) Route choice',36,T,True)
        f.t(1830,235,'Take the shortest',31,K,True)
        f.t(1830,280,'feasible route.',31,K,True)
        f.rect(1669,309,322,205,'#fcfdfb','#96b9b0',9,1.8)
        for x,w in [(1680,44),(1764,105),(1940,38)]:
            rack(f,x,389,w,55)
        f.arrow([(1770,476),(1904,476),(1904,345),(1797,345)],T,5,head=14,halo=4)
        f.stage('chosen-route',1904,415,'B','green',24)
        f.rect(1696,322,92,48,MINT,T,6,2)
        f.t(1742,345,'Dock',29,K,True)
        f.rect(1715,458,57,36,'#e7b579','#754619',3,2)
        f.line([(1743,462),(1743,490)],'#ffedc8',9)
    f.arrow([(1830,537),(1830,585)],T,3.3)
    f.t(1830,618,'Use the detour.',33,K,True)
    f.line([(246,99),(246,81),(1525,81)],D,2.7)
    f.t(1653,80,'Route lengths',29)
    f.arrow([(1788,81),(1830,81),(1830,140)],D,2.7,head=12)
    f.save(out)

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('python illustrated.py OUTPUT.svg')
    demo(Path(sys.argv[1]))
