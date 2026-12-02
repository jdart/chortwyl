"""Isolated five-stage-per-half build from retained native surface inputs."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,os,re,shutil,subprocess,sys,time
R=Path(__file__).resolve().parents[4]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);ap.add_argument('--inspect',action='store_true');a=ap.parse_args();assert re.fullmatch('[A-Za-z0-9_-]+',a.run_id)
    file='cad/v4/recipes/mcu-external-case-r003/recipe.json';recipe=json.loads((R/file).read_text())
    for row in recipe['files']:assert sha(R/row['path'])==row['sha256']
    if a.inspect:print(json.dumps(dict(recipe=file,files=len(recipe['files']),source_boundary=recipe['source_boundary']),indent=2));return
    start=time.monotonic();D=R/'cad/v4/replays'/a.run_id;W=D/'workspace';B=R/'cad/v4/build'/a.run_id;assert not B.exists() and not D.exists();W.mkdir(parents=True)
    for row in recipe['files']+[dict(path=file)]:
        src=R/row['path'];dst=W/row['path'];assert dst.resolve().is_relative_to(W.resolve());dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    snapshots={f:sha(f) for f in (R/'print').rglob('*') if f.is_file()}
    def build(side):
        run=a.run_id+'-'+side.lower()
        with (D/(side.lower()+'.log')).open('w') as log:
            subprocess.run([sys.executable,'-X','utf8',str(W/'scripts/v4/runner/r002/run.py'),'--recipe',file,'--run-id',run,'--target',('mcu-right' if side=='Right' else 'ramp-left')],cwd=W,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),check=True)
        target=W/'cad/v4/build'/run;success=json.loads((target/'success.json').read_text());assert success['stages']==['direct-'+side.lower(),'fdm-'+side.lower(),'wall-'+side.lower(),'ramp-'+side.lower()]+(['mcu-right'] if side=='Right' else [])
        return side,target,success
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(build,['Left','Right']))
    pending=B.with_name('.pending-'+a.run_id);assert not pending.exists();pending.mkdir();reports={}
    for side,target,success in results:
        for stage in success['stages']:shutil.copytree(target/stage,pending/stage)
        reports[side]=json.loads((target/('mcu-right' if side=='Right' else 'ramp-left')/'validation.json').read_text())
    for f,digest in snapshots.items():assert sha(f)==digest
    receipt=dict(recipe=dict(path=file,sha256=sha(R/file)),native_targets_empty_directory_built=True,stages_per_half={'Left':4,'Right':5},
        elapsed_seconds=time.monotonic()-start,results=reports,print_files_unchanged=True,runner=dict(path=Path(__file__).relative_to(R).as_posix(),sha256=sha(Path(__file__))))
    (pending/'success.json').write_text(json.dumps(receipt,indent=2));pending.rename(B);(D/'verification.json').write_text(json.dumps(receipt,indent=2));print('EXTERIOR MCU CASES VERIFIED',receipt['elapsed_seconds'],flush=True)
if __name__=='__main__':main()

