from bpy import context
from mathutils import noise
import json
s=.0012;o=[]
for f in range(77):
    t=f/24;o.append((s*(noise.noise((t*1.7,0,1))+.5*noise.noise((t*5,2,1))),s*(noise.noise((t*1.5,7,3))+.5*noise.noise((t*4.6,5,1)))))
json.dump(o,open('shk.json','w'))
