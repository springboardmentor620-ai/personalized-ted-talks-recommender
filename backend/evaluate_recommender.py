"""Create a blinded judging pool and evaluate rankings using human relevance labels.
Run from backend using the working project-root venv. See BACKEND_UPDATE.md.
"""
import argparse
import csv
import json
import math
import statistics
import time
import random
from pathlib import Path

MODES = ('tfidf','word2vec','bert','hybrid')
QUERIES = ['machine learning for healthcare','artificial intelligence and jobs','climate change solutions','public speaking confidence','human memory and learning','entrepreneurship and innovation','mental health and stress','renewable energy','creative thinking','space exploration','data privacy','education technology']


def key(row):
    return (str(row.get('title') or '').strip().casefold(),str(row.get('speaker_name') or '').strip().casefold())


def rankings(query,k):
    from recommender import search_talks
    result={}
    for mode in MODES:
        start=time.perf_counter()
        rows=search_talks(query,n=k,mode=mode).to_dict('records')
        elapsed=(time.perf_counter()-start)*1000
        seen=set(); unique=[]
        for row in rows:
            if key(row) not in seen:
                unique.append(row);seen.add(key(row))
        result[mode]=(unique,elapsed)
    return result


def pool(path,k):
    if path.exists(): raise SystemExit('Judging CSV already exists; choose a different path to avoid overwriting labels.')
    rows=[]
    for query in QUERIES:
        candidates={}
        for records,_ in rankings(query,k).values():
            for row in records: candidates[key(row)]=row
        for row in candidates.values():
            rows.append({'query':query,'title':row['title'],'speaker_name':row.get('speaker_name',''),'link':row.get('Link',''),'description':row.get('about_talk',''),'relevance':''})
    random.Random(42).shuffle(rows)
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(f'{len(rows)} candidates written to {path}. Label every row 0 (irrelevant), 1 (related), or 2 (highly relevant).')


def metrics(ranked,labels,k):
    # Pool-relative recall; unjudged items are conservatively treated as 0.
    grades=[labels.get(item,0) for item in ranked[:k]]
    hits=sum(g>0 for g in grades); rel=sum(g>0 for g in labels.values())
    dcg=sum((2**g-1)/math.log2(i+2) for i,g in enumerate(grades))
    ideal=sum((2**g-1)/math.log2(i+2) for i,g in enumerate(sorted(labels.values(),reverse=True)[:k]))
    return {'precision_at_k':hits/k,'pool_recall_at_k':hits/rel if rel else 0,'ndcg_at_k':dcg/ideal if ideal else 0,'mrr_at_k':next((1/(i+1) for i,g in enumerate(grades) if g>0),0),'hit_rate_at_k':int(hits>0),'judged_fraction':sum(item in labels for item in ranked[:k])/k}


def evaluate(path,k,out):
    labels={}
    with path.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            if row['relevance'].strip() not in {'0','1','2'}: raise SystemExit('Every judgment must be labeled 0, 1 or 2 before evaluation.')
            labels.setdefault(row['query'],{})[key(row)]=int(row['relevance'])
    if not labels: raise SystemExit('No judgments supplied')
    # warm up model before timed runs
    rankings(next(iter(labels)),k)
    details=[]
    for query,judgments in labels.items():
        for mode,(rows,elapsed) in rankings(query,k).items():
            details.append({'query':query,'mode':mode,'latency_ms':elapsed,**metrics([key(r) for r in rows],judgments,k)})
    aggregate={mode:{field:round(statistics.mean(r[field] for r in details if r['mode']==mode),4) for field in details[0] if field not in ('query','mode')} for mode in MODES}
    out.write_text(json.dumps({'k':k,'query_count':len(labels),'notes':'Recall is relative to the judged pool, not the entire catalog; latency excludes startup and includes ranking. Scores are not classification accuracy.','mean_metrics':aggregate,'per_query':details},indent=2),encoding='utf-8')
    print(json.dumps(aggregate,indent=2))
    print('Saved',out)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['pool','evaluate']);parser.add_argument('--labels',type=Path,default=Path('ted_relevance_labels.csv'));parser.add_argument('--k',type=int,default=10);parser.add_argument('--output',type=Path,default=Path('ted_evaluation.json'));args=parser.parse_args()
    if not 1<=args.k<=100: parser.error('k must be between 1 and 100')
    if args.action=='pool': pool(args.labels,args.k)
    else: evaluate(args.labels,args.k,args.output)
