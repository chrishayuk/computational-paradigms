import json, glob, os, sys
ROOT='~/cp-roles/classifier-1D-A'
def recs(mode='behaviour'):
    out=[]
    for c in ['report','x1','x1sim']:
        for f in sorted(glob.glob(f'{ROOT}/results/algol-60/{c}/P16/raw/*.{mode}.*.json')):
            out.append((c,f))
    return out
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'behaviour'
    filt=sys.argv[2] if len(sys.argv)>2 else ''
    for c,f in recs(mode):
        if filt not in f: continue
        d=json.load(open(f))
        print('==',c,os.path.basename(f),'complete',d['run']['complete'],d['run']['incomplete_reason'],'faults',d.get('harness_faults'))
        for st in d['stages']:
            for at in st['attempts']:
                p=at['posed']
                for comp in at['computations']:
                    q=comp['queries']
                    ans=[a for qq in q for a in qq.get('answers',[])]
                    es=comp['execution_state']
                    print(f" s{st['stage']} a{at['attempt']} {p['how']}/{p['reason']} repl={p['replayed']} st={es['states']} det={es['determined']} steps={comp['steps'].get('stage')} bud_ex={comp['steps'].get('budget_exhausted')} rc={comp['steps'].get('restart_cost')} nans={len(ans)} anslen={[len(a['verbatim']) for a in ans]} ended={[qq.get('ended_by') for qq in q]} susp={comp['suspended'].get('items')} ops={comp['problem_operations']}")
                print('    stderr:',repr(at['stderr'][-200:]),'exit',at['exit'],'safety',at['safety_limit']['hit'])
                print('    notes:',[n[:150] for n in at.get('notes',[])])
                print('    observe:',repr((at['observe'].get('raw') or '')[:120]), '...', repr((at['observe'].get('raw') or '')[-150:]))
        print('  run notes:',[n[:200] for n in d['notes']])
