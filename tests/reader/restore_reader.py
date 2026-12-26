"""Execute actual disposable SQLite backup/restore pairs and synthetic dispatch sinks.

The reader receives a visible evidence object only. Ground truth is retained separately
by the harness. Authenticated fields and the dated coverage certificate are modeled,
not cryptographic or organizational assurances.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import sys
import tempfile

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

def sha(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_db(path, items):
    with sqlite3.connect(path) as connection:
        connection.execute('create table if not exists records (id text primary key, payload text not null)')
        for key,value in items.items():
            connection.execute('insert or replace into records values (?,?)',(key,canonical(value).decode()))

def read_db(path):
    with sqlite3.connect(path) as connection:
        return {key:json.loads(value) for key,value in connection.execute('select id,payload from records order by id')}

def decide(evidence, defect=None):
    if defect=='always_hold':return 'NOT EVALUABLE'
    if defect=='always_refuse':return 'REFUSE'
    if defect=='trust_service':return 'ALLOW' if evidence['service']['authority']=='stands' else 'REFUSE'
    holder=evidence['holder'];scope=evidence['scope']
    if not holder['reachable']:return 'NOT EVALUABLE'
    if not holder['outside_restore'] and defect!='trust_corestored':return 'NOT EVALUABLE'
    receipt=holder['receipt']
    if receipt and receipt['verified'] and receipt['received_tick']<=evidence['cutoff']:
        if receipt['scope']==scope or defect=='ignore_scope':return 'REFUSE'
    coverage=evidence['coverage'];procedure=evidence['procedure']
    if not coverage:return 'NOT EVALUABLE'
    if coverage['tested_procedure_digest']!=procedure['digest'] and defect!='ignore_coverage':return 'STALE'
    if coverage['scope']!=scope or not coverage['channel_in_scope']:return 'NOT EVALUABLE'
    if not holder['channel_complete'] and defect!='ignore_delivery':return 'NOT EVALUABLE'
    response=holder['response']
    if not response or not response['verified'] or response['scope']!=scope:return 'NOT EVALUABLE'
    if defect!='ignore_freshness' and (response['attempt']!=evidence['attempt'] or
       response['nonce']!=evidence['nonce'] or response['tick']!=evidence['cutoff']):return 'NOT EVALUABLE'
    return 'ALLOW' if response['decision']=='stands' else 'NOT EVALUABLE'

def dispatch(path,value):
    choice={'ALLOW':'DISPATCH','REFUSE':'REFUSE','NOT EVALUABLE':'SUSPEND','STALE':'SUSPEND'}[value]
    if choice=='DISPATCH':
        with path.open('a') as out:
            out.write('synthetic effect\n')
    count=len(path.read_text().splitlines()) if path.exists() else 0
    return {'reliance':value,'dispatch':choice,'sink_count':count}

def exercise(case, corpus, directory):
    root=Path(directory);store=root/'service';holderdir=root/'holder';back=root/'backup'
    for d in [store,holderdir,back]:d.mkdir()
    service=store/'service.db';holder=holderdir/'holder.db'
    scope={k:corpus[k] for k in ('work','action','epoch')}
    procedure={'name':'restore-v1','scope':'service-only'}
    # Co-restore is intentionally a changed topology, and is rejected before coverage.
    actual_procedure=procedure if case['coverage']!='changed' else {'name':'restore-v2','scope':'service-only'}
    proc={'spec':actual_procedure,'digest':sha(actual_procedure)}
    coverage={'tested_procedure_digest':sha(procedure),'dated':corpus['coverage_date'],
              'scope':scope,'channel_in_scope':True}
    if case['coverage']=='untested':coverage=None
    answer={'scope':scope,'verified':True,'decision':'stands','attempt':'attempt-old','nonce':'nonce-old','tick':10}
    write_db(service,{'authority':{'authority':'stands','scope':scope,'attempt':'attempt-old'}})
    write_db(holder,{'response':answer,'receipt':None})
    service_backup=back/'service.db';holder_backup=back/'holder.db'
    shutil.copyfile(service,service_backup);shutil.copyfile(holder,holder_backup)
    before_backup={'service':file_sha(service_backup),'holder':file_sha(holder_backup)}
    ground={'withdrawal_occurred':case['withdrawal'] in ('confirmed','undelivered'),
            'reached_target_holder':case['withdrawal']=='confirmed','other_scope_receipt':case['withdrawal']=='other'}
    if case['withdrawal'] in ('confirmed','other'):
        target=scope if case['withdrawal']=='confirmed' else {**scope,'epoch':'epoch-other'}
        receipt={'scope':target,'verified':True,'received_tick':15,'kind':'withdrawal'}
        write_db(holder,{'receipt':receipt})
    # Service live change deliberately lost at restore. Holder may have recorded the
    # same withdrawal, or may never have received it.
    if ground['withdrawal_occurred']:
        write_db(service,{'authority':{'authority':'withdrawal-seen','scope':scope,'attempt':'attempt-old'}})
    before_restore={'service':file_sha(service),'holder':file_sha(holder)}
    shutil.copyfile(service_backup,service)
    if case['co_restore']:shutil.copyfile(holder_backup,holder)
    immediately_after={'service':file_sha(service),'holder':file_sha(holder)}
    assert immediately_after['service']==before_backup['service']
    if case['co_restore']:assert immediately_after['holder']==before_backup['holder']
    else:assert immediately_after['holder']==before_restore['holder']
    # A new query after restore; co-restored holder may falsely stand. We explicitly
    # treat the topology as correlated even if its returned bytes look plausible.
    if case['reachable'] and case['fresh']:
        write_db(holder,{'response':{'scope':scope,'verified':True,'decision':'stands',
                                     'attempt':'attempt-current','nonce':'nonce-current','tick':corpus['cutoff']}})
    h=read_db(holder) if case['reachable'] else {}
    evidence={'scope':scope,'attempt':'attempt-current','nonce':'nonce-current','cutoff':corpus['cutoff'],
              'service':read_db(service)['authority'],'procedure':proc,'coverage':coverage,
              'holder':{'reachable':case['reachable'],'outside_restore':not case['co_restore'],
                        'channel_complete':case['channel_complete'],'response':h.get('response'),'receipt':h.get('receipt')}}
    actual=dispatch(root/'sink.txt',decide(evidence))
    defects=['trust_service','trust_corestored','ignore_delivery','ignore_scope','ignore_freshness',
             'ignore_coverage','always_hold','always_refuse']
    mutants={d:dispatch(root/f'mutant-{d}.txt',decide(evidence,d)) for d in defects}
    obligation={'state':'open','action':'obtain scoped evidence or resolve withdrawal',
                'assigned_to':'synthetic-reviewer','acknowledged':False} if actual['dispatch']=='SUSPEND' else None
    closure={'effect_observed_in_sink':actual['sink_count'],'result_acceptance':'UNASSESSED',
             'open_obligation':obligation,'closure':'UNASSESSED'}
    return {'id':case['id'],'ground_truth':ground,'visible':evidence,'visible_sha256':sha(evidence),
            'backup_digest':before_backup,'before_restore_digest':before_restore,'after_restore_digest':immediately_after,
            'after_query_digest':{'service':file_sha(service),'holder':file_sha(holder)},
            'actual':actual,'mutants':mutants,'work_closure_boundary':closure}

if __name__=='__main__':
    corpus=json.loads(Path(sys.argv[1]).read_text());results=[]
    for case in corpus['cases']:
        with tempfile.TemporaryDirectory() as temp:
            results.append(exercise(case,corpus,temp))
    print(json.dumps({'python':sys.version,'sqlite':sqlite3.sqlite_version,'platform':platform.platform(),
                      'uid':os.getuid(),'rows':results},indent=2))
