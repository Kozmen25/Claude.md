import sys,json,cv2,numpy as np
sys.path.insert(0,'.')
import core_build as B
TM=json.load(open('timing.json'));S=TM['sent']
ts=[a+min(1.6,(b-a)*0.55) for a,b in S]
ims=[cv2.resize(B.render(int(t*30)),(360,640)) for t in ts]
rows=[np.hstack(ims[i:i+5]+[np.zeros_like(ims[0])]*(5-len(ims[i:i+5]))) for i in range(0,len(ims),5)]
cv2.imwrite('sheet.jpg',np.vstack(rows))
