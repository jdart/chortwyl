"""Cold, declared-input stage DAG runner. No cache fallback or production writes."""
import argparse, hashlib, importlib.util, json, os, platform, re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def safe(p):
    q=(ROOT/p).resolve()
    if not q.is_relative_to(ROOT): raise ValueError('Path outside repository: '+p)
    return q
def dump(p,v): p.write_text(json.dumps(v,indent=2)+'\n')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--recipe',required=True);ap.add_argument('--run-id')
    ap.add_argument('--target');ap.add_argument('--inspect',action='store_true')
    args=ap.parse_args();recipe_path=safe(args.recipe);recipe=json.loads(recipe_path.read_text())
    for row in recipe['files']:
        p=safe(row['path'])
        if not p.is_file() or digest(p)!=row['sha256']: raise ValueError('Missing/changed input: '+row['path'])
    declared={r['path'] for r in recipe['files']}
    if Path(__file__).resolve().relative_to(ROOT).as_posix() not in declared:raise ValueError('Runner code undeclared')
    stages=recipe['stages'];by={s['id']:s for s in stages}
    if len(by)!=len(stages):raise ValueError('Duplicate stage ID')
    for s in stages:
        if not re.fullmatch('[a-zA-Z0-9_-]+',s['id']):raise ValueError('Unsafe stage ID')
        if s['code'] not in declared or s['parameters'] not in declared:raise ValueError('Undeclared code/parameters')
        if any(d not in by for d in s['depends']):raise ValueError('Missing stage dependency')
    order=[];visiting=set();visited=set()
    def visit(n):
        if n in visiting:raise ValueError('Dependency cycle')
        if n in visited:return
        visiting.add(n)
        for d in by[n]['depends']:visit(d)
        visiting.remove(n);visited.add(n);order.append(n)
    for n in by:visit(n) # Reject cycles even outside a requested target.
    if args.target:
        if args.target not in by:raise ValueError('Unknown target')
        order=[];visited.clear();visit(args.target)
    if args.inspect:
        print(json.dumps({'revision':recipe['revision'],'stages':order,'files':recipe['files']},indent=2));return
    if not args.run_id or not re.fullmatch('[a-zA-Z0-9_-]+',args.run_id):raise ValueError('New safe run ID required')
    run=ROOT/'cad/v4/build'/args.run_id
    if run.exists():raise FileExistsError('Run already exists')
    import FreeCAD as App, Part
    env={'FreeCAD':App.Version(),'OCCT':Part.OCC_VERSION,'Python':platform.python_version()}
    if env!=recipe['environment']:raise ValueError('Environment mismatch')
    run.mkdir(parents=True,exist_ok=False)
    reports={};outputs={}
    try:
        for sid in order:
            stage=by[sid];pending=run/('.pending-'+sid);pending.mkdir()
            dependencies={d:outputs[d] for d in stage['depends']}
            identity={'recipe_sha256':digest(recipe_path),'stage':stage,
                      'files':recipe['files'],'parents':{d:reports[d]['identity_sha256'] for d in stage['depends']},'environment':env}
            spec=importlib.util.spec_from_file_location('stage_'+sid,safe(stage['code']))
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            params=json.loads(safe(stage['parameters']).read_text())
            # Stage code is frozen and audited. This is not a Python filesystem sandbox.
            context={'root':ROOT,'out':pending,'params':params,'dependencies':dependencies,'declared':declared}
            print('BUILD',sid,flush=True)
            evidence=module.build(context)
            if not evidence.get('native_reopened_checks_passed'):raise ValueError('Stage did not certify reopen checks')
            for row in recipe['files']:
                if digest(safe(row['path']))!=row['sha256']:raise ValueError('Source changed during build')
            report={'stage':sid,'identity':identity,'identity_sha256':hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest(),
                    'evidence':evidence,'outputs':{p.name:digest(p) for p in pending.iterdir() if p.is_file()}}
            dump(pending/'stage-report.json',report)
            destination=run/sid;pending.rename(destination);outputs[sid]=destination;reports[sid]=report
        dump(run/'success.json',{'revision':recipe['revision'],'stages':order,'environment':env,'recipe_sha256':digest(recipe_path)})
        print('PASS',run.relative_to(ROOT).as_posix(),flush=True)
    except Exception as error:
        dump(run/'failure.json',{'error':str(error),'completed_stages':list(outputs),'failed_stage':sid})
        raise

if __name__=='__main__':main()
