"""Independent slot-state enumeration for saved laundry schedules."""
from pathlib import Path
from itertools import product,combinations
from fractions import Fraction as Q
from functools import lru_cache
from copy import deepcopy
import hashlib,json
ROOT=Path(__file__).resolve().parent

@lru_cache(None)
def schedules(durations,powers,horizon,inflex,capacity):
    out=set()
    def visit(t,remaining,starts):
        if t==horizon:
            if all(s>=0 for s in starts)and not any(remaining):out.add(starts)
            return
        unstarted=[i for i,s in enumerate(starts)if s<0 and t+durations[i]<=horizon]
        for count in range(len(unstarted)+1):
            for launch in combinations(unstarted,count):
                rem=list(remaining);st=list(starts)
                for i in launch:rem[i]=durations[i];st[i]=t
                if inflex[t]+sum(p for p,r in zip(powers,rem)if r)>capacity:continue
                visit(t+1,tuple(max(0,r-1)for r in rem),tuple(st))
    visit(0,(0,)*len(durations),(-1,)*len(durations));return sorted(out)

def validate(d):
    spec=json.loads((ROOT/'inputs.json').read_text());assert d['spec']==spec and len(d['cases'])==1296
    assert d['input_sha256']==hashlib.sha256((ROOT/'inputs.json').read_bytes()).hexdigest()
    keys=['carbon_profiles','price_profiles','inflexible_profiles','capacities','transfer_lags','horizons','policies'];jobs=spec['jobs'];dur=tuple(j['duration']for j in jobs);powers=tuple(j['power']for j in jobs)
    counts=dict(cases=0,baseline_feasible=0,baseline_infeasible=0,chosen_baseline_breaks_chain=0,no_chain_valid_baseline_optimum=0,chain_feasible=0,chain_infeasible=0,both_feasible=0,strict_objective_penalty=0,objective_ties=0);checked=0
    for ident,(case,params)in enumerate(zip(d['cases'],product(*(spec[k]for k in keys))),1):
        cn,pn,ins,cap,lag,h,policy=params;assert case['id']==ident and tuple(case[k]for k in ['carbon_profile','price_profile','inflexible_profile','capacity','transfer_lag','horizon','policy'])==params
        carbon=spec['carbon_profiles'][cn][:h];prices=spec['price_profiles'][pn][:h];inflex=spec['inflexible_profiles'][ins][:h];weights=spec['policies'][policy];alpha,beta=map(Q,weights)
        assert case['weights']==weights and case['carbon_g_per_kwh']==carbon and case['price_dollars_per_kwh']==prices and case['inflexible_kw']==inflex
        starts=schedules(dur,powers,h,tuple(inflex),cap)
        def record(st):
            demand=[0]*h
            for i,s in enumerate(st):
                for t in range(s,s+dur[i]):demand[t]+=powers[i]
            co=Q(0);cost=Q(0)
            for i,s in enumerate(st):
                co+=sum(Q(powers[i])*carbon[t]for t in range(s,s+dur[i]));cost+=sum(Q(powers[i])*Q(prices[t])for t in range(s,s+dur[i]))
            return dict(starts=list(st),demand=demand,carbon_g=str(co),cost_dollars=str(cost),objective=str(alpha*co+beta*cost),chain_valid=bool(st[1]>=st[0]+dur[0]+lag))
        rows=[record(s)for s in starts];checked+=len(rows);chains=[r for r in rows if r['chain_valid']]
        for name,candidates in [('relaxed',rows),('chain',chains)]:
            stored=case[name];assert stored['feasible_count']==len(candidates)
            if not candidates:assert stored['status']=='infeasible'and stored['selected']is None and stored['optimal_starts']==[];continue
            best=min(Q(r['objective'])for r in candidates);ties=[r for r in candidates if Q(r['objective'])==best]
            assert stored['status']=='feasible'and stored['optimal_starts']==[r['starts']for r in ties]and stored['selected']==ties[0]and stored['chain_valid_optima']==sum(r['chain_valid']for r in ties)
        assert case['earliest_control']==(chains[0]if chains else None)
        if chains:assert Q(case['chain']['selected']['objective'])<=Q(chains[0]['objective'])
        counts['cases']+=1;counts['baseline_'+case['relaxed']['status']]+=1;counts['chain_'+case['chain']['status']]+=1
        if rows:
            counts['chosen_baseline_breaks_chain']+=int(not case['relaxed']['selected']['chain_valid']);counts['no_chain_valid_baseline_optimum']+=int(case['relaxed']['chain_valid_optima']==0)
        if rows and chains:
            penalty=Q(case['chain']['selected']['objective'])-Q(case['relaxed']['selected']['objective']);assert penalty>=0 and Q(case['objective_penalty'])==penalty;counts['both_feasible']+=1;counts['strict_objective_penalty'if penalty else'objective_ties']+=1
        else:assert case['objective_penalty']is None
    assert d['summary']==counts
    return dict(summary=counts,feasible_schedule_records_checked=checked,independent_state_spaces=schedules.cache_info().currsize)

if __name__=='__main__':
    original=json.loads((ROOT/'results/study.json').read_text());out=validate(original);rejected=[];idx=next(i for i,c in enumerate(original['cases'])if c['chain']['selected'])
    for name in ['broken_order','altered_objective','missing_case']:
        bad=deepcopy(original)
        if name=='broken_order':bad['cases'][idx]['chain']['selected']['starts'][1]=0
        elif name=='altered_objective':bad['cases'][idx]['chain']['selected']['objective']='-1'
        else:bad['cases'].pop()
        try:validate(bad)
        except(AssertionError,KeyError):rejected.append(name)
        else:raise AssertionError('Accepted corruption '+name)
    out.update(corruptions_rejected=rejected,study_sha256=hashlib.sha256((ROOT/'results/study.json').read_bytes()).hexdigest(),scope='Separate same-author state-space implementation, not external review');(ROOT/'results/independent-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
