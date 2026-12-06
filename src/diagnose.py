"""Audit already recorded scores, by query. Results are descriptive aggregates only."""
from stats_core import *
def run(lab,sc,methods,groups,pairs,out,complete=True):
 qs=sorted(set(q for q,r in lab));need(qs and len(methods)==len(set(methods)) and methods,'empty roster or bad method list')
 base={q:tuple(sorted(k for k in lab if k[0]==q)) for q in qs}
 kept={(m,q):frozenset(k for k in base[q] if sc.get(k,{}).get(m) is not None) for m in methods for q in qs}
 mem={}
 def calc(m,q,ids):
  key=(m,q,ids)
  if key not in mem:
   d=stat((lab[k],sc[k][m]) for k in sorted(ids));mem[key]=d
  return mem[key]
 basic={(m,q):calc(m,q,kept[m,q]) for m in methods for q in qs}
 sets=[('B','individual',[m]) for m in methods]+[('C',g,ms) for g,ms in groups.items()]+[('pair','P%03d'%j,ms) for j,ms in enumerate(pairs,1)]
 summaries=[];detail=[];contrasts=[];pairrows=[];freq=[];blocks={};hist=[]
 def fmtblocks(d):
  s=d['blocks'];h=sha(s.encode());blocks[h]=s;return h
 for mode,grp,ms in sets:
  need(len(set(ms))==len(ms) and ms and set(ms)<=set(methods),'invalid comparison group')
  targets={q:kept[ms[0],q].intersection(*(kept[m,q] for m in ms[1:])) for q in qs}
  included=[q for q in qs if calc(ms[0],q,targets[q])['status']=='ok']
  freqid=sha(json.dumps([(q,sorted(k[1] for k in targets[q])) for q in included]).encode())
  if mode!='pair':
   counts=defaultdict(lambda:[0,0])
   for q in included:
    for k in targets[q]:counts[k[1]][lab[k]]+=1
   freq.append(dict(scope=mode,comparison=grp,members='|'.join(ms),eligible_set=freqid,entities=len(counts),unequal_label_frequencies=sum(a!=b for a,b in counts.values()),only_negative=sum(b==0 for a,b in counts.values()),only_positive=sum(a==0 for a,b in counts.values()),max_abs_gap=max((abs(a-b) for a,b in counts.values()),default=None),training_conditions='unknown from evaluation scores'))
  this=[]
  for m in ms:
   chosen=[calc(m,q,targets[q]) for q in included];valid=[q for q in qs if basic[m,q]['status']=='ok']
   for q in qs:
    d=calc(m,q,targets[q]);b=basic[m,q];N=len(base[q]);absent=sum(m not in sc.get(k,{}) for k in base[q]);invalid=N-absent-b['n']
    item=dict(scope=mode,comparison=grp,method=m,query=q,roster_rows=N,roster_positive=sum(lab[k] for k in base[q]),absent=absent,missing_score=invalid,removed_by_intersection=b['n']-d['n'],coverage=d['n']/N if complete else None,**{k:v for k,v in d.items() if k!='blocks'},block_key=fmtblocks(d))
    need(absent+invalid+item['removed_by_intersection']+d['n']==N,'coverage accounting')
    if mode=='pair':pairrows.append(item)
    else:detail.append(item)
   count=sum(len(x) for x in targets.values());n=sum(x['n'] for x in chosen)
   rec=dict(scope=mode,comparison=grp,method=m,eligible_set=freqid,queries_total=len(qs),queries_used=len(included),queries_empty=sum(not x for x in targets.values()),queries_single_class=sum(bool(targets[q]) and q not in included for q in qs),roster_rows=len(lab),scored=count,rows_used=n,positive=sum(x['positive'] for x in chosen),negative=sum(x['negative'] for x in chosen),query_coverage=len(included)/len(qs) if complete else None,score_coverage=count/len(lab) if complete else None,analysis_coverage=n/len(lab) if complete else None,all_tied_queries=sum(x['all_tied'] for x in chosen),queries_with_ties=sum(x['largest_tie']>1 for x in chosen),tied_items=sum(x['tied_items'] for x in chosen),**{k:avg(x[k] for x in chosen) for k in fields})
   summaries.append(rec);this.append(rec)
   if mode!='B':
    for k in ['ap','auc','d_strict','d_ties']:
     v0=avg(basic[m,q][k] for q in valid);v1=avg(basic[m,q][k] for q in included);v2=rec[k]
     contrasts.append(dict(scope=mode,comparison=grp,method=m,metric=k,from_queries=len(valid),to_queries=len(included),own=v0,retained_queries_original_rows=v1,common=v2,query_change=None if not included else v1-v0,within_query_change=None if not included else v2-v1))
  if len(ms)>1 and included:
   need(all(abs(x['strict']-this[0]['strict'])<1e-13 and abs(x['prevalence']-this[0]['prevalence'])<1e-13 for x in this),'different common reference')
   for i,x in enumerate(this):
    for y in this[:i]:need(abs((x['ap']-y['ap'])-(x['d_strict']-y['d_strict']))<1e-13,'common difference changed')
 emit(out/'by_query.csv',detail);emit(out/'summary.csv',summaries);emit(out/'frequency.csv',freq)
 if contrasts:emit(out/'coverage_changes.csv',contrasts)
 if pairrows:emit(out/'pair_queries.csv',pairrows)
 emit(out/'tie_blocks.csv',[dict(block_key=h,descending_sizes=blocks[h]) for h in sorted(blocks)])
 dump(out/'interpretation.json',dict(coverage_denominator='provided roster' if complete else 'unknown; counts refer to supplied rows only',metric='Noninterpolated binary AP. Equal query weights, two classes required. All ties enter together. Exact saved decimal equality.',references='All equal = prevalence. Strict = uniform total order. Ties = permute observed scores across all entries within query, preserving ordered block sizes. Differences are observed minus reference.',applicability='Descriptive scoring references only. No test of biological association or external independence. The conditional reference depends on each score distribution. Test data cannot certify a training theorem.',empty='Blank metrics mean not estimable. Queries with one class are excluded from all diagnostic means. Check denominators before comparing.',groups=groups,pairs=pairs))
 return summaries,detail
def additive_check(evidence):
 required=['specified_additive_logistic_objective','separable_features','positive_penalty_all_slopes','intercept_as_specified','both_endpoint_effective_weights_balanced','nonempty_positive_total_weight','same_training_design_and_fit_scope']
 for k in required:need(evidence.get(k) in ('yes','no',None,'unknown'),'invalid evidence code')
 status='not_met' if any(evidence.get(k)=='no' for k in required) else ('declared_conditions_met' if all(evidence.get(k)=='yes' and str(evidence.get(k+'_source','')).strip() for k in required) else 'insufficient_evidence')
 return dict(status=status,required=required,evidence=evidence,meaning='Checklist of documented assumptions only. Declared conditions are not independent proof of training history, numerical convergence, or exactly constant exported scores.')
def general(folder,out):
 cfg=json.loads((folder/'config.json').read_text('utf8'));need(cfg['direction'] in ('higher','lower'),'direction must be higher or lower');need(bool(cfg['query_definition'].strip()),'query definition required')
 ms=cfg['methods'];lab={};sc=defaultdict(dict);seen=set();tr=[];src={}
 for i,x in enumerate(loadcsv(folder/'roster.csv'),2):
  k=x['query'],x['candidate'];need(all(k) and k not in lab and x['label'] in ('0','1'),'empty, duplicate or conflicting roster key/label')
  lab[k]=int(x['label']);src[k]=i
 for i,x in enumerate(loadcsv(folder/'scores.csv'),2):
  k=x['query'],x['candidate'];m=x['method'];need(k in lab and m in ms and m not in sc[k],'unknown or duplicate score key')
  if 'label' in x:need(x['label']==str(lab[k]),'conflicting label')
  tr.append(dict(query=k[0],candidate=k[1],method=m,roster_record=src[k],score_record=i))
  v=score(x['score']);sc[k][m]=v.copy_negate() if v is not None and cfg['direction']=='lower' else v
 need(type(cfg['complete_roster']) is bool,'declare completeness explicitly')
 run(lab,sc,ms,cfg['groups'],cfg.get('secondary_pairs',[]),out,cfg['complete_roster'])
 emit(out/'source_lines.csv',tr,['query','candidate','method','roster_record','score_record'])
 dump(out/'applicability.json',additive_check(cfg.get('training_evidence',{})))
 dump(out/'inputs.json',dict(config=cfg,hashes={n:sha((folder/n).read_bytes()) for n in ['config.json','roster.csv','scores.csv']}))
