"""Exact authored appliance schedules with and without a laundry dependency."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import json,hashlib,time
ROOT=Path(__file__).resolve().parent

def solve(spec,carbon,price,inflex,cap,lag,horizon,weights):
    alpha,beta=map(F,weights);jobs=spec['jobs'];feasible=[]
    for starts in product(*(range(horizon-j['duration']+1)for j in jobs)):
        demand=[sum(j['power']for j,s in zip(jobs,starts)if s<=t<s+j['duration'])for t in range(horizon)]
        if any(a+b>cap for a,b in zip(demand,inflex)):continue
        co=sum(F(e)*c for e,c in zip(demand,carbon));cost=sum(F(e)*F(c)for e,c in zip(demand,price));value=alpha*co+beta*cost
        chain=starts[1]>=starts[0]+jobs[0]['duration']+lag
        feasible.append(dict(starts=list(starts),demand=demand,carbon_g=str(co),cost_dollars=str(cost),objective=str(value),chain_valid=chain))
    def optimal(rows):
        if not rows:return dict(status='infeasible',feasible_count=0,optimal_starts=[],selected=None)
        best=min(F(x['objective'])for x in rows);ties=[x for x in rows if F(x['objective'])==best]
        return dict(status='feasible',feasible_count=len(rows),optimal_starts=[x['starts']for x in ties],selected=ties[0],chain_valid_optima=sum(x['chain_valid']for x in ties))
    chainrows=[x for x in feasible if x['chain_valid']]
    return dict(relaxed=optimal(feasible),chain=optimal(chainrows),earliest_control=chainrows[0]if chainrows else None)

def census():
    spec=json.loads((ROOT/'inputs.json').read_text());cases=[];counts=dict(cases=0,baseline_feasible=0,baseline_infeasible=0,chosen_baseline_breaks_chain=0,no_chain_valid_baseline_optimum=0,chain_feasible=0,chain_infeasible=0,both_feasible=0,strict_objective_penalty=0,objective_ties=0)
    keys=['carbon_profiles','price_profiles','inflexible_profiles','capacities','transfer_lags','horizons','policies']
    for ident,params in enumerate(product(*(spec[k]for k in keys)),1):
        cn,pn,ins,cap,lag,horizon,policy=params;c=spec['carbon_profiles'][cn][:horizon];p=spec['price_profiles'][pn][:horizon];inflex=spec['inflexible_profiles'][ins][:horizon]
        result=solve(spec,c,p,inflex,cap,lag,horizon,spec['policies'][policy]);rel=result['relaxed'];chain=result['chain'];counts['cases']+=1
        counts['baseline_'+rel['status']]+=1;counts['chain_'+chain['status']]+=1
        if rel['selected']:
            counts['chosen_baseline_breaks_chain']+=int(not rel['selected']['chain_valid']);counts['no_chain_valid_baseline_optimum']+=int(rel['chain_valid_optima']==0)
        penalty=None
        if rel['selected']and chain['selected']:
            counts['both_feasible']+=1;penalty=F(chain['selected']['objective'])-F(rel['selected']['objective']);assert penalty>=0;counts['strict_objective_penalty'if penalty>0 else'objective_ties']+=1
        cases.append(dict(id=ident,carbon_profile=cn,price_profile=pn,inflexible_profile=ins,capacity=cap,transfer_lag=lag,horizon=horizon,policy=policy,weights=spec['policies'][policy],carbon_g_per_kwh=c,price_dollars_per_kwh=p,inflexible_kw=inflex,objective_penalty=None if penalty is None else str(penalty),**result))
    return dict(schema=1,spec=spec,input_sha256=hashlib.sha256((ROOT/'inputs.json').read_bytes()).hexdigest(),summary=counts,cases=cases)

if __name__=='__main__':
    start=time.time();(ROOT/'results').mkdir(exist_ok=True);d=census();f=ROOT/'results/study.json';f.write_text(json.dumps(d,separators=(',',':'))+'\n');(ROOT/'analysis/run.json').write_text(json.dumps(dict(command='python3 run.py',seconds=time.time()-start,sha256=hashlib.sha256(f.read_bytes()).hexdigest()),indent=2)+'\n');print(json.dumps(d['summary'],indent=2))
