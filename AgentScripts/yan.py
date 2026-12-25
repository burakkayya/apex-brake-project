import sys
from PIL import Image
o=sys.argv[1];F=sys.argv[2:];h=720
I=[Image.open(f).convert('RGB') for f in F];I=[i.resize((i.width*h//i.height,h),Image.LANCZOS) for i in I]
b=Image.new('RGB',(sum(i.width for i in I),h));x=0
for i in I:b.paste(i,(x,0));x+=i.width
b.save(o)
