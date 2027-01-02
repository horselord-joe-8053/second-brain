"""e14.py <set> <limit> <tries> <systems>: set = port (18 own questions), gen (generated questions for the open wiki). All systems share one search per side and try."""
import sys,os,json,time,threading,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.abspath(__file__)); R=Path.home()/'projects/second-brain'; C=Path(os.environ.get('CODE',R)); sys.path[:0]=[str(C),str(C/'scripts/retail')]
from evals.wiki_vs_search import run as r
from evals.wiki_vs_search.answer import answer,fill_text
from evals.wiki_vs_search.answer import fill_hybrid,fill_summaries_first
from evals.wiki_vs_search.share import fill_by_range,fill_by_score,fill_dial,fill_two_tails,how_big,is_detail
from evals.wiki_vs_search.questions import Fact
from evals.wiki_vs_search.real_ai import Budget,OpenAi
from evals.wiki_vs_search.score import judge_answer,score
from evals.wiki_vs_search.search import RawSearch,strong_search
from evals.wiki_vs_search.wiki_app import WikiSearch
which,LIMIT,TRIES,NAMES=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(',')
W=(R/'evals/wiki_vs_search/runs/Start-check').resolve(); out=R/'evals/wiki_vs_search/runs/small/e14'; out.mkdir(parents=True,exist_ok=True)
if which=='port':
    exec(open(S+'/e13_questions.py').read())
    Q=[(f'{q[0]}',KIND[q[0]],q[2],[Fact('core',q[3],'')]+[Fact(f'more{i+1}',m,'') for i,m in enumerate(q[4])]) for q in QS]
else:
    wide={'wrong_belief','broken_rule','late_supplier','city_picture','model_picture','dear_model','own'}
    data=json.load(open(which)); Q=[(q['key'],q['kind'] if q['kind'] in ('big','lost','detail') else 'big' if q['kind'] in wide else 'detail',q['question'],[Fact(f['key'],f['statement'],'') for f in q['facts']]) for q in data if q['kind']!='many_faces']
PA={'passages':True} if os.environ.get('PASS') else {}
tag=Path(which).stem+os.environ.get('BUILD',''); path=out/f'{tag}-{LIMIT}.jsonl'
ai=OpenAi(Budget(19.0,out/'spent.json'),key=os.environ['OPENAI_API_KEY'])
docs={p.stem:p.read_text() for p in sorted((W/'raw/sources').glob('*.md'))}; raw=RawSearch(docs,ai.embed,Path(tempfile.mkdtemp()),named=bool(os.environ.get('NAMED')))
# the wiki read like RAG: its pages cut into chunks, with their titles; and one index with chunks of both
def pages():
    out={}
    for p in sorted((W/'wiki').rglob('*.md')):
        k=str(p.relative_to(W/'wiki'))[:-3]
        if k in ('index','log'): continue
        t=p.read_text(); out['wiki/'+k]=t.split('---',2)[-1].strip() if t.startswith('---') else t
    return out
if any(s in NAMES for s in ('wiki_rag','one_index','app_chunks','two_tails_c','dial_c')):
    wp=pages(); chunked=RawSearch(wp,ai.embed,Path(tempfile.mkdtemp()),named=True); one=RawSearch({**docs,**wp},ai.embed,Path(tempfile.mkdtemp()),named=True)
class Patient:
    def __init__(s,w): s.w,s.seen,s.lock,s.gate=w,{},threading.Lock(),threading.Semaphore(5)
    def search(s,q):
        if q in s.seen: return s.seen[q]
        for n in range(20):
            try:
                with s.gate: found=s.w.search(q)
                with s.lock: s.seen[q]=found
                return s.seen[q]
            except r.AppNotReady as e:
                if '429' not in str(e): raise
                time.sleep(2+n)
        raise RuntimeError('still 429')
class Cached(r.LlmWikiHttpClient):
    pages={}
    def read(s,p):
        if p not in s.pages: s.pages[p]=super().read(p)
        return s.pages[p]
wiki=Patient(WikiSearch(Cached(str(W)))); print('wiki pages',len(wiki.search('fridge')),flush=True)
# the app's own search picks 20 pages, and only those are read in chunks, ranked like the chunks of RAG
from evals.wiki_vs_search.search import Hit,rank_chunks_vector,reciprocal_rank_fusion
class AppPagesInChunks:
    def search(s,q):
        top=[h['path'][:-3] for h in APP.search(q) if Path(h['path']).name not in ('index.md','log.md')][:20]
        rows=[r for r in chunked.rows if r['chunk_id'].rsplit('#',1)[0] in top]; ids={r['chunk_id'] for r in rows}
        if not rows: return []
        meaning=rank_chunks_vector(chunked.embed([q])[0],rows,top_n=30)
        words=[k for k in chunked.word_index.search_ids(q,k=len(chunked.rows)) if k in ids][:30]
        merged=reciprocal_rank_fusion([[r['chunk_id'] for r in meaning],words])
        return [Hit(k,chunked.by_id[k]) for k,_ in merged[:30]]
class AppList:
    def __init__(s,c): s.c=c
    def search(s,q):
        try: return s.c.search(q,limit=30)
        except Exception as e: raise r.AppNotReady(str(e))
APP=Patient(AppList(Cached(str(W)))); app_chunks=AppPagesInChunks()
rows=[json.loads(l) for l in path.open()] if path.exists() else []; done={(x['question'],x['try'],x['system']) for x in rows}; lock=threading.Lock()
def job(a):
    n,(num,kind,ask,facts)=a; names=[s for s in NAMES if (num,n,s) not in done]
    if not names: return
    big=how_big(ask,ai)
    A=strong_search(raw,ask,ai,whole_texts=True) if any(s.startswith(('rag','hybrid','by_','two_','dial')) for s in names) else []
    B=strong_search(wiki,ask,ai) if 'wiki' in names or 'hybrid' in names else []
    C=strong_search(wiki,ask,ai,combined=True,detail=is_detail(big)) if any('_c' in s or s.startswith(('hybrid','by_','two_','dial')) for s in names) else []
    G=strong_search(chunked,ask,ai,whole_texts=True) if any(x in names for x in ('wiki_rag','two_tails_c','dial_c')) else []
    J=strong_search(app_chunks,ask,ai,whole_texts=True) if 'app_chunks' in names else []
    H=strong_search(one,ask,ai,whole_texts=True) if 'one_index' in names else []
    if not 3<big<8: names=[s for s in names if '_2x' not in s]
    make={'app_chunks':lambda:fill_text(J,LIMIT),'two_tails_c':lambda:fill_two_tails(G,A,LIMIT,big),'dial_c':lambda:fill_dial(G,A,LIMIT,big),'wiki_rag':lambda:fill_text(G,LIMIT),'one_index':lambda:fill_text(H,LIMIT),'two_tails':lambda:fill_two_tails(C,A,LIMIT,big),'dial':lambda:fill_dial(C,A,LIMIT,big),'rag_2x':lambda:fill_text(A,2*LIMIT),'wiki_c_2x':lambda:fill_summaries_first(C,2*LIMIT),'by_score':lambda:fill_by_score(C,A,LIMIT,big),'by_range':lambda:fill_by_range(C,A,LIMIT,big),'rag':lambda:fill_text(A,LIMIT),'wiki':lambda:fill_text(B,LIMIT),'wiki_c':lambda:fill_text(C,LIMIT),'wiki_c_s':lambda:fill_summaries_first(C,LIMIT),
      'hybrid_t':lambda:fill_hybrid(C,A,LIMIT),
      'hybrid_s':lambda:fill_summaries_first(C,LIMIT//2)+'\n\n'+fill_text(A,LIMIT//2)}
    for s in names:
        text=make[s](); f=answer(ask,text,ai); j=judge_answer(ask,facts,f,ai)
        x={'set':tag,'question':num,'kind':kind,'try':n,'system':s,'limit':LIMIT,'big':big,'right':facts[0].key in j.found,'score':score(len(facts),j),'found':sorted(j.found),'contradictions':j.contradictions,'order':{'rag':[h.key for h in A[:5]],'wiki':[h.key for h in B[:5]],'wiki_c':[h.key for h in C[:5]]},'text':text,'findings':f}
        with lock: rows.append(x); open(path,'a').write(json.dumps(x,ensure_ascii=False)+'\n')
def safe(a):
    try: job(a)
    except Exception as e: print('FAILED',a[0],a[1][0],type(e).__name__,str(e)[:160],flush=True)
with ThreadPoolExecutor(14) as p: list(p.map(safe,[(n,q) for n in range(1,TRIES+1) for q in Q]))
print('usd',round(ai.budget.spent,3),'answers',len(rows))
names=list(dict.fromkeys(x['system'] for x in rows)); m=lambda v:sum(v)/len(v) if v else 0
print('question'.ljust(50),*[s.rjust(11) for s in names])
for num,kind,ask,_ in Q: print((num+' '+kind[:3]+' '+ask)[:50].ljust(50),*[f"{sum(x['right'] for x in rows if x['question']==num and x['system']==s)} {m([x['score'] for x in rows if x['question']==num and x['system']==s]):4.0f}".rjust(11) for s in names])
for k in dict.fromkeys(q[1] for q in Q): print(k.ljust(50),*[f"{sum(x['right'] for x in rows if x['kind']==k and x['system']==s)}/{sum(x['kind']==k and x['system']==s for x in rows)} {m([x['score'] for x in rows if x['kind']==k and x['system']==s]):3.0f}".rjust(11) for s in names])
