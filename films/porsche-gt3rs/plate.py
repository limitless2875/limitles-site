from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math
S=2;W,H=2080*S,440*S;im=Image.new('RGB',(W,H),(236,237,233));d=ImageDraw.Draw(im);bl=(12,52,150);b=180*S
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
d.rectangle((0,0,b,H),fill=bl);d.rectangle((W-b,0,W,H),fill=bl)
for i in range(12):
    a=i*math.pi/6;cx=b/2+52*S*math.sin(a)+4;cy=125*S-52*S*math.cos(a);P=[]
    for k in range(10): r=(11 if k%2==0 else 4.4)*S;t=k*math.pi/5;P.append((cx+r*math.sin(t),cy-r*math.cos(t)))
    d.polygon(P,fill=(255,214,0))
def txt(s,cx,cy,h,w,col):
    f=ImageFont.truetype(F,600);x0,y0,x1,y1=f.getbbox(s);t=Image.new('L',(x1-x0,y1-y0),0);ImageDraw.Draw(t).text((-x0,-y0),s,font=f,fill=255);t=t.resize((int(w),int(h)),Image.LANCZOS);im.paste(col,(int(cx-w/2),int(cy-h/2)),t)
txt('F',b/2+4,320*S,120*S,82*S,(255,255,255));txt('75',W-b/2-4,320*S,104*S,118*S,(255,255,255))
txt('LIMITLESS',W/2,H/2,286*S,1560*S,(14,14,15))
m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),34*S,fill=255);ed=Image.new('L',(W,H),0);ImageDraw.Draw(ed).rounded_rectangle((8*S,8*S,W-8*S,H-8*S),28*S,outline=255,width=5*S);im.paste((60,62,64),(0,0),ed)
im.putalpha(m);im=im.resize((2080,440),Image.LANCZOS);im.save('env/plate.png');bg=Image.new('RGB',(2160,520),(40,42,45));bg.paste(im,(40,40),im);bg.save('obj/plate_prev.png')
