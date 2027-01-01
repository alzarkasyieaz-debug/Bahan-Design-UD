import sys,re,io,json,time,os,urllib.request,concurrent.futures as cf
import pyarrow.parquet as pq, pyarrow as pa, shapely.wkb, shapely.geometry as sg
import requests
B="https://overturemaps-us-west-2.s3.amazonaws.com/"; R="2026-12-16.0"
W,S,E,N=103.7213,1.4268,103.7813,1.4868
theme,typ=sys.argv[1:3]; G=sys.argv[3].rstrip("/")+"/"
ses=requests.Session(); a=requests.adapters.HTTPAdapter(pool_maxsize=40,max_retries=3); ses.mount('https://',a)
class RF(io.RawIOBase):
    def __init__(s,k,size): s.k=k;s.n=size;s.p=0;s.c=None
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0): s.p=o if w==0 else (s.p+o if w==1 else s.n+o); return s.p
    def rng(s,a,b): return ses.get(B+s.k,headers={'Range':f'bytes={a}-{b-1}'},timeout=120).content
    def read(s,n=-1):
        if n<0:n=s.n-s.p
        a=s.p;b=min(s.n,a+n)
        if s.c is None: t0=max(0,s.n-1500000); s.c=(t0,s.rng(t0,s.n))
        if a>=s.c[0]: d=s.c[1][a-s.c[0]:b-s.c[0]]
        else: d=s.rng(a,b)
        s.p=b; return d
x=ses.get(B,params={'list-type':2,'prefix':f'release/{R}/theme={theme}/type={typ}/'}).text
files=re.findall(r'<Key>([^<]+\.parquet)</Key>.*?<Size>(\d+)</Size>',x,re.S)
def one(f):
    k,n=f; rf=RF(k,int(n)); p=pq.ParquetFile(rf); md=p.metadata
    names={md.schema.column(i).path:i for i in range(md.num_columns)}
    ix={q:names['bbox.'+q] for q in('xmin','xmax','ymin','ymax')}; hit=[]
    for g in range(md.num_row_groups):
        r=md.row_group(g); st={q:r.column(i).statistics for q,i in ix.items()}
        if st['xmin'].min<E and st['xmax'].max>W and st['ymin'].min<N and st['ymax'].max>S: hit.append(g)
    out=[]
    for g in hit:
        cols=[c for c in p.schema_arrow.names if c in('id','geometry','bbox','names','height','num_floors','class','subtype','subclass','roof_shape','categories','sources','width_rules')]
        t=p.read_row_group(g,columns=cols)
        bb=t['bbox'].to_pylist(); keep=[i for i,b in enumerate(bb) if b['xmin']<E and b['xmax']>W and b['ymin']<N and b['ymax']>S]
        for r in ([x for x in t.take(pa.array(keep,pa.int64())).to_pylist()] if keep else []):
            geo=shapely.wkb.loads(r.pop('geometry')); r.pop('bbox'); 
            nm=r.pop('names',None); r['name']=nm and nm.get('primary')
            src=r.pop('sources',None); r['src']=src and src[0].get('dataset')
            out.append({'type':'Feature','properties':r,'geometry':sg.mapping(geo)})
    return out,len(hit)
t=time.time(); F=[];h=0
with cf.ThreadPoolExecutor(12) as ex:
    for o,n in ex.map(one,files): F+=o;h+=n
json.dump({'type':'FeatureCollection','features':F},open(G+f'{typ}.geojson','w'),default=str)
print(typ,len(files),'files',h,'groups',len(F),'features',round(time.time()-t),'s',flush=True)
