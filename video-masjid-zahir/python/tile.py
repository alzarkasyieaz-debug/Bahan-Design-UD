import sys
from PIL import Image
F=sys.argv[2:];a=[Image.open(f) for f in F];w,h=a[0].size;n=int(__import__('math').ceil(len(a)/2)) if len(a)>4 else len(a);r=-(-len(a)//n)
im=Image.new('RGB',(w*n,h*r));[im.paste(i,((k%n)*w,(k//n)*h)) for k,i in enumerate(a)]
s=min(1,1900/max(im.size));im.resize((int(im.width*s),int(im.height*s))).save(sys.argv[1],quality=88)
