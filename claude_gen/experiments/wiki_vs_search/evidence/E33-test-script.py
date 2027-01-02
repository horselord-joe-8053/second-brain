"""e33.py <questions> <tries> [only these questions]: every system alone, with the time and the price of each answer. The judge is not counted."""
import sys,os,json,time,threading,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R=Path.home()/'projects/second-brain'; sys.path[:0]=[str(R),str(R/'scripts/retail')]
from evals.wiki_vs_search import run as r
from evals.wiki_vs_search.answer import answer,fill_text,fill_summaries_first
from evals.wiki_vs_search.share import fill_dial,fill_two_tails,how_big,is_detail,ONLY_WIKI
from evals.wiki_vs_search.questions import Fact
from evals.wiki_vs_search.real_ai import Budget,OpenAi
from evals.wiki_vs_search.score import judge_answer
from evals.wiki_vs_search.search import Hit,RawSearch,strong_search,rank_chunks_vector,reciprocal_rank_fusion
from evals.wiki_vs_search.wiki_app import WikiSearch
LIMIT=2500; W=(R/'evals/wiki_vs_search/runs/Start-check').resolve(); out=R/'evals/wiki_vs_search/runs/small/e14'; path=out/os.environ.get('OUT','e33.jsonl')
Q=[q for q in json.load(open(sys.argv[1])) if len(sys.argv)<4 or q['key'] in sys.argv[3].split(',')]; TRIES=int(sys.argv[2])
SYSTEMS='rag wiki_c_s app_chunks wiki_rag one_index two_tails dial two_tails_c dial_c'.split()
purse=Budget(26.0,out/'spent.json')
class Local:   # the price of one answer, and the shared purse behind it
    def __init__(s): s.usd=0.0
    def reserve(s,m): purse.reserve(m)
    def charge(s,u): s.usd+=u; purse.charge(u)
class Ai(OpenAi):   # one per answer, so nothing is remembered between answers
    def __init__(s): super().__init__(Local(),key=os.environ['OPENAI_API_KEY']); s.calls=0; s.steps={}; s.busy=0.0
    def _call(s,p,b):
        s.calls+=1; return super()._call(p,b)
    def wait(s,x): pass
    def ask(s,role,prompt):
        t=time.perf_counter(); v=super().ask(role,prompt); s.steps[role]=s.steps.get(role,0)+time.perf_counter()-t; return v
docs={p.stem:p.read_text() for p in sorted((W/'raw/sources').glob('*.md'))}
def pages():
    o={}
    for p in sorted((W/'wiki').rglob('*.md')):
        k=str(p.relative_to(W/'wiki'))[:-3]
        if k not in ('index','log'): t=p.read_text(); o['wiki/'+k]=t.split('---',2)[-1].strip() if t.startswith('---') else t
    return o
base=Ai(); wp=pages()
def index(name,d):
    t,u=time.perf_counter(),base.budget.usd; a=Ai(); x=RawSearch(d,a.embed,Path(tempfile.mkdtemp()),named=True); print('index',name,len(x.rows),'chunks',round(time.perf_counter()-t,1),'s',round(a.budget.usd,5),'usd',flush=True); return x
raw,chunked,one=index('files',docs),index('wiki',wp),index('both',{**docs,**wp})
CPU,APPGATE=threading.Lock(),threading.Semaphore(2)
class Side:   # a search for one answer; waiting for another answer's search is not counted
    def __init__(s,kind,ai): s.kind,s.ai,s.queue,s.time,s.n,s.limited=kind,ai,0.0,0.0,0,0; s.client=r.LlmWikiHttpClient(str(W)); s.read={}
    def _local(s,x,q,keep=None):
        v=s.ai.embed([q])[0]; a=time.perf_counter()
        with CPU:
            s.queue+=time.perf_counter()-a
            rows=x.rows if keep is None else [w for w in x.rows if w['chunk_id'].rsplit('#',1)[0] in keep]
            if not rows: return []
            m=rank_chunks_vector(v,rows,top_n=30); ids={w['chunk_id'] for w in rows}
            words=x.word_index.search_ids(q,k=30) if keep is None else [k for k in x.word_index.search_ids(q,k=len(x.rows)) if k in ids][:30]
            return [Hit(k,x.by_id[k]) for k,_ in reciprocal_rank_fusion([[w['chunk_id'] for w in m],words])[:30]]
    def _app(s,f):
        for n in range(40):
            a=time.perf_counter(); APPGATE.acquire(); s.queue+=time.perf_counter()-a
            a=time.perf_counter()
            try: return f()
            except Exception as e:
                if '429' not in str(e): raise
                s.limited+=1; s.queue+=time.perf_counter()-a
            finally: APPGATE.release()
            a=time.perf_counter(); time.sleep(1+n/4); s.queue+=time.perf_counter()-a
        raise RuntimeError('still 429')
    def search(s,q):
        s.n+=1; a,b=time.perf_counter(),s.queue
        try:
            if s.kind=='raw': return s._local(raw,q)
            if s.kind=='chunked': return s._local(chunked,q)
            if s.kind=='one': return s._local(one,q)
            if s.kind=='app_chunks':
                top=[h['path'][:-3] for h in s._app(lambda:s.client.search(q,limit=30)) if Path(h['path']).name not in ('index.md','log.md')][:20]
                return s._local(chunked,q,set(top))
            outer=s
            class C:
                def search(_,q,*,limit): return outer._app(lambda:outer.client.search(q,limit=limit))
                def read(_,p):
                    if p not in outer.read: outer.read[p]=outer._app(lambda:outer.client.read(p))
                    return outer.read[p]
            return WikiSearch(C()).search(q)
        finally: s.time+=time.perf_counter()-a-(s.queue-b)
done={(x['question'],x['try'],x['system']) for x in map(json.loads,path.open())} if path.exists() else set(); lock=threading.Lock()
def job(a):
    n,q,name=a
    if (q['key'],n,name) in done: return
    ask,facts=q['question'],[Fact(f['key'],f['statement'],'') for f in q['facts']]; ai=Ai(); sides=[]; took={}
    def find(kind,**k):
        x=Side(kind,ai); sides.append(x); t=time.perf_counter(); h=strong_search(x,ask,ai,**k); took[kind]=time.perf_counter()-t-x.queue; return h
    t=time.perf_counter(); big=None
    if name=='rag': text=fill_text(find('raw',whole_texts=True),LIMIT)
    elif name=='app_chunks': text=fill_text(find('app_chunks',whole_texts=True),LIMIT)
    elif name=='wiki_rag': text=fill_text(find('chunked',whole_texts=True),LIMIT)
    elif name=='one_index': text=fill_text(find('one',whole_texts=True),LIMIT)
    else:
        big=how_big(ask,ai); wiki=lambda:find('app',combined=True,detail=is_detail(big)) if not name.endswith('_c') else find('chunked',whole_texts=True)
        if name=='wiki_c_s': text=fill_summaries_first(wiki(),LIMIT)
        else:   # a router only searches the side that it will read
            tails=name.startswith('two'); needA=not(tails and big>=ONLY_WIKI) and big<10; needW=not(tails and is_detail(big)) and big>1
            A=find('raw',whole_texts=True) if needA else []; G=wiki() if needW else []
            text=(fill_two_tails if tails else fill_dial)(G,A,LIMIT,big)
    f=answer(ask,text,ai); wall=time.perf_counter()-t; queue=sum(x.queue for x in sides)
    x={'question':q['key'],'kind':q['kind'],'try':n,'system':name,'big':big,'seconds':wall-queue,'queue':queue,'usd':ai.budget.usd,'requests':ai.calls,'searches':sum(x.n for x in sides),'search_seconds':sum(x.time for x in sides),'limited':sum(x.limited for x in sides),'sides':took,'steps':dict(ai.steps),'chars':len(text),'load':os.getloadavg()[0]}
    u=ai.budget.usd; j=judge_answer(ask,facts,f,ai); x.update(judge_usd=ai.budget.usd-u,facts=len(facts),found=sorted(j.found),contradictions=j.contradictions,findings=f)
    with lock: open(path,'a').write(json.dumps(x,ensure_ascii=False)+'\n')
def safe(a):
    try: job(a)
    except Exception as e: print('FAILED',a[0],a[1]['key'],a[2],type(e).__name__,str(e)[:160],flush=True)
t=time.time(); jobs=[(n,q,SYSTEMS[(i+n+k)%9]) for n in range(1,TRIES+1) for k,q in enumerate(Q) for i in range(9)]
with ThreadPoolExecutor(int(os.environ.get('WORKERS','16'))) as p: list(p.map(safe,jobs))
print('usd',round(purse.spent,3),'run took',round(time.time()-t),'s'); 
