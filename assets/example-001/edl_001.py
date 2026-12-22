import json
SRC_DUR=148.90
START=0.28; END=148.10
removals=[(13.60,13.82),(19.19,19.54),(23.32,23.70),(36.28,36.42),(45.12,48.18),(65.28,65.68),(74.92,75.06),(78.74,79.00),(92.08,92.36),(97.94,98.08),(114.94,115.06)]
segs=[]; cur=START
for a,b in sorted(removals):
    if a>cur: segs.append((cur,a))
    cur=max(cur,b)
if cur<END: segs.append((cur,END))
# compute final
out=[]; t=0.0; pad=0.0
for a,b in segs:
    d=b-a
    out.append({'start':round(t+pad,3),'end':round(t+pad+d,3),'src_in':round(a,3),'src_out':round(b,3),'dur':round(d,3)})
    t+=d+pad
total=t
def src2final(ts):
    for s in out:
        if s['src_in']-1e-6<=ts<=s['src_out']+1e-6:
            return s['start']+(ts-s['src_in'])
    # in removed: map to nearest boundary
    best=min(out,key=lambda s:min(abs(ts-s['src_in']),abs(ts-s['src_out'])))
    return best['start'] if ts<best['src_in'] else best['end']
if __name__=='__main__':
    print('TOTAL',round(total,3))
    for s in out: print(s)
    keys=[0.3,4.8,11.94,13.3,13.82,18.66,19.54,23.26,30.44,42.38,45.04,48.2,50.5,57.06,61.26,64.84,65.68,70.8,74.6,78.4,81.24,85.68,88.72,91.6,97.6,102.12,104.64,114.9,116.48,124.48,127.2,131.36,139.76,145.2,148.06]
    for k in keys: print(f'src {k:6.2f} -> final {src2final(k):6.2f}')
    json.dump({'total':round(total,3),'segs':out},open('edl.json','w'),ensure_ascii=False,indent=1)
