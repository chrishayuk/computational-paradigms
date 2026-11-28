import json, glob, os
root = '~/cp-roles/classifier-1D-A/results/algol-60'
for f in sorted(glob.glob(root + '/*/P15/raw*/*.json*')):
    d = json.load(open(f)); r = d['run']
    print('==', os.path.relpath(f, root), '| faults', d['harness_faults'], '| manual', d['manual_actions'])
    for s in d['stages']:
        for a in s['attempts']:
            p = a['posed']
            for c in a['computations']:
                st = c['steps']
                print(' s%d a%d %s/%s rep%s | ans %s | %s err=%r | steps st=%s rs=%s rc=%s 1st=%s end=%s rw=%s | alt=%s pd=%s held=%s | susp=%s | ops=%s | safety=%s exit=%s' % (
                    s['stage'], a['attempt'], p['how'], p['reason'], p['replayed'],
                    [x['verbatim'] for q in c['queries'] for x in q['answers']], c['execution_state']['states'], c['execution_state']['error_verbatim'],
                    st['stage'], st['restated'], st['restart_cost'], st['to_first_answer'], st['to_end'], st.get('repeated_work'),
                    c['alternatives']['at_boundary'], c['alternatives']['problem_defined'], c['alternatives']['held_as'], c['suspended']['items'],
                    c.get('problem_operations'), a['safety_limit'], a['exit']))
                print('   observe:', repr(a['observe']['raw'])[:300], 'bind', a['observe']['bindings'])
                print('   stderr:', repr(a['stderr'][-300:]))
                print('   notes:', a.get('notes'))
