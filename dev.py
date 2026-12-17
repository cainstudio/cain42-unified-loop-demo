import sys,time
from loop import *
from collections import defaultdict
S=defaultdict(list);t=time.process_time()
for s in range(int(sys.argv[1]),int(sys.argv[2])+1):
    o,_=one_seed(s)
    for k,v in o.items(): S[k].append([100*sum(r[0] for r in v)/len(v), 100*sum(r[0] for r in v[:20])/20, sum(r[1] for r in v)/len(v)])
print('cpu',round(time.process_time()-t,1))
for k,v in S.items(): print(k,*[round(sum(z)/len(z),1) for z in zip(*v)],'seeds',[round(a[0]) for a in v])
