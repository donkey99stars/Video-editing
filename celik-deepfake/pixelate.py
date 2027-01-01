import sys
from PIL import Image
W=sys.argv[1]; i=Image.open(W+'/muka_raw.png').convert('RGBA'); w,h=i.size; n=24
p=i.resize((w//n,h//n),Image.BOX).resize((w//n*n,h//n*n),Image.NEAREST)
c=w//2//n*n; i.paste(Image.new('RGBA',(w-c,h)),(c,0)); i.paste(p.crop((c,0,w//n*n,h)),(c,0)); i.save(W+'/muka.png')
