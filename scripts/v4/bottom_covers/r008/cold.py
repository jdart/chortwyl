"""Replay the exact cover recipe using only declared inputs in an empty workspace."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys,time
R=Path(__file__).resolve().parents[4];name='cover-chamfer-r003-cold-01';file='cad/v4/recipes/cover-chamfer-r003/recipe.json';recipe=json.loads((R/file).read_text());D=R/'cad/v4/replays'/name;W=D/'workspace';B=R/'cad/v4/build'/name;assert not D.exists() and not B.exists();W.mkdir(parents=True);start=time.monotonic()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prints={f:sha(f) for f in (R/'print').rglob('*') if f.is_file()}
for row in recipe['files']+[dict(path=file,sha256=sha(R/file))]:
    src=R/row['path'];assert sha(src)==row['sha256'];dst=W/row['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
with (D/'build.log').open('w') as log:subprocess.run([sys.executable,'-X','utf8',str(W/'scripts/v4/runner/r002/run.py'),'--recipe',file,'--run-id',name],cwd=W,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),check=True)
assert all(sha(f)==value for f,value in prints.items());output=W/'cad/v4/build'/name;assert (output/'success.json').is_file();shutil.copytree(output,B)
(B/'cold-verification.json').write_text(json.dumps(dict(recipe=file,sha256=sha(R/file),declared_files=len(recipe['files']),elapsed_seconds=time.monotonic()-start,empty_declared_input_workspace=True,production_print_files_unchanged=True),indent=2));print('COLD COVER CHAMFER VERIFIED',flush=True)
