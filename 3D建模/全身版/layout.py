import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
def draw(names,sz,file):
 w=int(sz*.56);W=w*len(names);H=sz+int(sz*.125)
 y,x=np.ogrid[:H,:W]
 f=np.clip(.7*y/H+.16*np.cos(x/W*2*np.pi),0,1)
 c=np.array([212,228,250]);B=Image.fromarray((c+(np.array([252,252,255])-c)*f[:,:,None]).astype('uint8'))
 d=ImageDraw.Draw(B)
 def txt(x,y,t,k,color='#1b345b',anchor='lm'):
  d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(sz*k)),fill=color,anchor=anchor)
 txt(.041*sz,.041*sz,'SUSU',.039)
 txt(W-.041*sz,.041*sz,'FULL BODY    /    02',.015,anchor='rm')
 d.line((.04*sz,.075*sz,W-.04*sz,.075*sz),fill='#9eb5d6',width=2)
 d.line((.04*sz,.075*sz,.154*sz,.075*sz),fill='#ffa92e',width=5)
 for i,(n,label) in enumerate(names):
  a=cv2.imread(n+'.png',-1)
  a[:,:,:3]=cv2.bilateralFilter(a[:,:,:3],9,42,4)
  a=Image.fromarray(a[:,:,[2,1,0,3]]).resize((int(sz*.61),sz),Image.Resampling.LANCZOS)
  cx=int((i+.5)*w)
  d.ellipse((cx-.18*sz,1.033*sz,cx+.18*sz,1.06*sz),fill='#d4e4f7')
  B.paste(a,(cx-a.width//2,int(.078*sz)),a)
  txt(cx,1.088*sz,label,.014,anchor='mm')
 B.save(file+'.png')
N=list(zip(['正面','斜侧','侧面','背面'],['FRONT','3/4 VIEW','PROFILE','BACK']))
draw(N[:2],1500,'全身像')
draw(N,1250,'四视图')
