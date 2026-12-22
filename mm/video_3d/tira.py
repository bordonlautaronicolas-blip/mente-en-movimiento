import sys,glob
from PIL import Image
fs=[f"cache/pruebas/{float(x):05.2f}.jpg" for x in sys.argv[2].split(",")];n=int(sys.argv[3]) if len(sys.argv)>3 else 2
w=1920//n;h=w*9//16;o=Image.new("RGB",(w*n,h*((len(fs)+n-1)//n)))
for i,f in enumerate(fs):o.paste(Image.open(f).resize((w-4,h-4),3),((i%n)*w,(i//n)*h))
o.save(sys.argv[1])
