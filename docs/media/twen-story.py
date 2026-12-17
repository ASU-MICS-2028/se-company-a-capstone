# Draws docs/media/twen-story.gif. Needs Pillow and the macOS Arial fonts.
import math, os
OUT=os.path.dirname(os.path.abspath(__file__))+os.sep
from PIL import Image, ImageDraw, ImageFont
W,H,S=960,540,2
MAROON,GOLD,INK,PAPER,LINE,WHITE,GREY="#8A1C2B","#E0A21B","#22181A","#FBF6F1","#E9DEDA","#FFFFFF","#776669"
GREEN,TEAL,SKIN,SKIN2,BLUSH="#2E7D5B","#2F6F73","#8D5524","#6B3E1E","#F4E3D7"
P="/System/Library/Fonts/Supplemental/"
FC={}
def F(s,b=False):
    if (s,b) not in FC: FC[(s,b)]=ImageFont.truetype(P+("Arial Bold.ttf" if b else "Arial.ttf"),s*S)
    return FC[(s,b)]
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
class C:
    def __init__(s): s.im=Image.new("RGB",(W*S,H*S),PAPER); s.d=ImageDraw.Draw(s.im)
    def q(s,v): return [n*S for n in v]
    def rr(s,x,y,w,h,f,r=12,o=None,wd=2): s.d.rounded_rectangle(s.q([x,y,x+w,y+h]),r*S,f,o,wd*S)
    def el(s,x,y,rx,ry,f,o=None,wd=2): s.d.ellipse(s.q([x-rx,y-ry,x+rx,y+ry]),f,o,wd*S)
    def ln(s,pts,f,w=3): s.d.line([(x*S,y*S) for x,y in pts],f,w*S,joint="curve")
    def poly(s,pts,f): s.d.polygon([(x*S,y*S) for x,y in pts],f)
    def arc(s,x,y,r,a,b,f,w=3): s.d.arc(s.q([x-r,y-r,x+r,y+r]),a,b,f,w*S)
    def t(s,x,y,v,size=15,c=INK,b=False,a="mm"): s.d.text((x*S,y*S),v,c,ImageFont.truetype(P+"Arial Unicode.ttf",size*S) if "\u2713" in v else F(size,b),anchor=a)
def person(c,x,y,top,skin,kind,bob=0):
    y+=bob
    c.rr(x-32,y+28,64,70,top,26)
    c.rr(x-9,y+14,18,22,skin,6)
    if kind=="ama":
        c.el(x,y-14,30,30,"#1F1412"); c.el(x,y-42,13,12,"#1F1412")
    c.el(x,y,24,26,skin)
    if kind=="ama":
        c.d.chord(c.q([x-25,y-29,x+25,y+5]),180,360,GOLD); c.el(x-24,y+10,3,4,GOLD); c.el(x+24,y+10,3,4,GOLD)
    elif kind=="nurse":
        c.d.chord(c.q([x-25,y-28,x+25,y+6]),180,360,"#1F1412"); c.rr(x-18,y-37,36,15,WHITE,5,LINE); c.ln([(x,y-34),(x,y-26)],MAROON,3); c.ln([(x-4,y-30),(x+4,y-30)],MAROON,3)
    else:
        c.d.chord(c.q([x-25,y-28,x+25,y+4]),180,360,"#2B1C18")
        c.poly([(x-10,y+30),(x,y+56),(x+10,y+30)],"#CFE3E4")
        c.arc(x,y+34,17,10,170,INK,3); c.el(x+17,y+55,5,5,"#9AA5A8",INK,1)
    for dx in(-9,9): c.el(x+dx,y+1,2.6,3,INK)
    c.arc(x,y+6,9,30,150,INK,2)
def clock(c,x,y,mins):
    c.el(x,y,50,50,WHITE,MAROON,5)
    for i in range(12):
        a=i*math.pi/6; c.ln([(x+38*math.sin(a),y-38*math.cos(a)),(x+43*math.sin(a),y-43*math.cos(a))],GREY,2)
    for ang,l,w,col in[(mins/720*2*math.pi,23,5,INK),(mins/60*2*math.pi,35,3,MAROON)]:
        c.ln([(x,y),(x+l*math.sin(ang),y-l*math.cos(ang))],col,w)
    c.el(x,y,4,4,GOLD)
    c.rr(x-42,y+58,84,26,INK,13); c.t(x,y+71,"%02d:%02d"%(mins//60,mins%60),15,WHITE,True)
def bubble(c,x,y,head,body,col,p):
    if p<=0: return
    y+=(1-ease(p))*24
    c.rr(x+3,y+4,200,58,LINE,14); c.rr(x,y,200,58,WHITE,14,col,2)
    c.t(x+14,y+19,head,14,col,True,"lm"); c.t(x+14,y+41,body,13,INK,False,"lm")
STEPS=["Request","Wait time","At home","Come now","Check-in","Doctor"]
CAP=[("Ama joins the queue from her phone","She dials *920*260#. No smartphone or data needed."),
 ("Twɛn replies with her ticket and a wait range","Predicted from the queue as it is right now."),
 ("The clock ticks, the queue moves, Ama stays home","She spends the wait at home, not on a clinic bench."),
 ("Her turn is near: “Come now”","One text tells her when to set off."),
 ("The nurse checks her in","One tap on the staff board."),
 ("The doctor sees her","The visit is marked done and the next patient is called.")]
def frame(s,p):
    c=C()
    c.rr(0,0,W,64,MAROON,0); c.t(30,33,"Twɛn",28,WHITE,True,"lm"); c.t(112,35,"Your place in the queue, from anywhere",15,"#F3D9DC",False,"lm")
    for i,n in enumerate(STEPS):
        x=452+i*92
        if i: c.ln([(x-80,24),(x-12,24)],GOLD if i<=s else "#B45C68",2)
        c.el(x,24,9,9,GOLD if i<=s else "#A9434F",WHITE if i==s else None,2)
        c.t(x,48,n,11,WHITE if i==s else "#E7B9BE",i==s)
    # scenery
    c.rr(24,82,330,328,WHITE,20,LINE); c.rr(606,82,330,328,WHITE,20,LINE)
    at_clinic=s>=4
    c.poly([(52,128),(76,108),(100,128)],MAROON); c.rr(58,126,36,26,BLUSH,2); c.t(112,132,"Ama's home",17,INK,True,"lm")
    c.rr(632,110,42,42,TEAL,9); c.rr(649,118,8,26,WHITE,1); c.rr(640,127,26,8,WHITE,1); c.t(690,132,"The clinic",17,INK,True,"lm")
    bob=math.sin(p*math.pi*4)*2
    # Ama: home, then walking to the clinic
    if s<3 or (s==3 and p<0.55):
        person(c,110,240,TEAL,SKIN,"ama",bob if s==2 else 0)
        c.rr(162,188,150,176,INK,22); c.rr(169,198,136,152,"#F6EFEA",12)
        if s==0:
            code="*920*260#"; c.t(237,232,code[:max(1,int(p*1.7*len(code)))],21,INK,True)
            pressed=int(p*14)
            for k in range(9):
                kx,ky=205+(k%3)*32,265+(k//3)*27
                c.el(kx,ky,11,11,GOLD if k==pressed%9 and p<0.6 else WHITE,LINE); c.t(kx,ky,str(k+1),12,INK,True)
        elif s==1:
            c.t(237,226,"Your ticket",13,GREY); c.t(237,252,"B-015",28,MAROON,True)
            if p>0.3: c.rr(180,277,114,54,GOLD,12); c.t(237,294,"Wait about",12,INK); c.t(237,315,"30–60 min",17,INK,True)
        else:
            c.t(237,230,"B-015",24,MAROON,True)
            ahead=max(1,8-int(p*8)) if s==2 else 1
            c.t(237,272,str(ahead),38,INK,True); c.t(237,304,"ahead of you",13,GREY)
            c.rr(184,324,106,8,LINE,4); c.rr(184,324,max(8,106*(p if s==2 else 1)),8,GOLD,4)
        c.rr(60,338,100,12,"#C9A58D",5)
    elif s==3:
        person(c,110+ease((p-0.55)/0.45)*196,240,TEAL,SKIN,"ama",-abs(math.sin(p*40))*6); c.t(189,372,"Setting off for the clinic",15,GREY)
    else:
        c.t(189,250,"Ama has left",16,GREY); c.t(189,274,"for the clinic",16,GREY)
    # clinic people
    if s<5:
        person(c,858,236,WHITE if False else "#3C8C86",SKIN2,"nurse")
        c.rr(796,300,124,64,"#C9A58D",10); c.rr(812,268,80,48,INK,7); c.rr(817,273,70,38,"#DCEBE9",3)
        rows=["B-013","B-014","B-015"]
        for i,r in enumerate(rows): c.t(852,281+i*11,r+(" ✓" if (s==4 and i==2 and p>0.55) else ""),9,GREEN if (s==4 and i==2 and p>0.55) else INK,True)
        if at_clinic:
            ax=640+ease(p/0.4)*75
            person(c,ax,240,TEAL,SKIN,"ama",math.sin(p*30)*3 if p<0.4 else 0)
        if s==4 and p>0.5:
            c.rr(636,346,138,42,GREEN,21); c.t(705,367,"✓ Checked in",15,WHITE,True)
            c.arc(852,330,10+int((p-0.5)*40),0,360,GOLD,2)
    else:
        person(c,832,240,WHITE if False else "#E4EEF0",SKIN2,"doctor",bob)
        person(c,705,246,TEAL,SKIN,"ama")
        c.rr(652,332,240,14,"#C9A58D",6)
        done=p>0.6
        c.rr(688,356,166,38,GREEN if done else GOLD,19); c.t(771,375,"✓ Visit done" if done else "With the doctor",15,WHITE if done else INK,True)
    # middle: clock and messages
    starts=[502,503,505,560,568,576]; ends=[503,505,560,562,570,590]
    mins=int(starts[s]+(ends[s]-starts[s])*p)
    clock(c,480,160,mins)
    if s==0:
        bubble(c,380,272,"Ama  →  Twɛn","Please add me to the queue",TEAL,(p-0.5)*3)
    elif s==1:
        bubble(c,380,272,"Twɛn  →  Ama","B-015 · about 30–60 min",MAROON,p*3)
    elif s==2:
        bubble(c,380,272,"Queue update","Now serving B-0%02d"%(7+int(p*5)),MAROON,1)
    elif s==3:
        bubble(c,380,272,"SMS from Twɛn","Come now. Your turn is near.",GOLD if int(p*8)%2 else MAROON,p*4)
    elif s==4:
        bubble(c,380,272,"Staff board","B-015 has arrived",GREEN,(p-0.55)*4)
    else:
        bubble(c,380,272,"Queue","B-015 done · calling B-016",GREEN,(p-0.6)*4)
    # queue strip
    c.t(30,434,"THE QUEUE",12,GREY,True,"lm")
    shift=[0,0,ease(p)*4,4,4,4+ease((p-0.6)*3)][s]
    for n in range(10,22):
        x=130+(n-11-shift)*100
        if x<130 or x>870: continue
        me=n==15 and s>0
        if n==15 and s==0 and p<0.75: continue
        c.rr(x,420,86,32,GOLD if me else WHITE,16,MAROON if me else LINE,2)
        c.t(x+43,436,"B-0%d"%n+(" Ama" if me else ""),12 if me else 13,INK,me)
    c.rr(24,464,912,62,INK,16); c.el(62,495,19,19,GOLD); c.t(62,495,str(s+1),18,INK,True)
    c.t(96,484,CAP[s][0],19,WHITE,True,"lm"); c.t(96,509,CAP[s][1],13,"#D9CCCE",False,"lm")
    c.t(918,509,"Illustration · example figures",10,"#9C8C8F",False,"rm")
    return c.im.resize((W,H),Image.LANCZOS)
fr=[];du=[]
for s in range(6):
    for k in range(32):
        fr.append(frame(s,k/31)); du.append(1800 if k==31 else 110)
ref=Image.new("RGB",(W,H*3)); [ref.paste(fr[i*32+31],(0,n*H)) for n,i in enumerate((1,3,5))]
pal=ref.quantize(255)
out=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in fr]
out[0].save(OUT+"twen-story.gif",save_all=True,append_images=out[1:],duration=du,loop=0,optimize=True)



