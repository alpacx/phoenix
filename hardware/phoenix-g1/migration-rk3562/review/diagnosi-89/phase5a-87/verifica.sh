#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
unset ONLY_U2 PYTHONOPTIMIZE
python3 - results/phase5a-87 <<'PY'
import os,sys,hashlib,subprocess,tempfile,shutil,json
from pathlib import Path
src=Path(sys.argv[1]).resolve()
res=src.parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
kp='/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3'
f=res/'phase4g-87/finale/phy-joint.kicad_pcb'
checkpoint=Path('hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-auto-89-7cf1e0c7.json')
accepted=checkpoint.parent/json.loads(checkpoint.read_text())['board']
def check():
 assert digest(accepted)=='7cf1e0c7716d24986377555542fb01fb8774e7c554a7d93fa5a6b53baa58f8b1'
 assert digest(f)=='299fccec6d208f3b4a0e7339193461673186e5ac9b3116d88c738166448c2018'
 assert digest(res/'phase4i-87/minimo/phy-joint.kicad_pcb')=='b12df69c0ce3c02b30c3a0b73c56c0d908bec0927ac42ce8592765aed18bcd20'
 for old in [res/'phase4g-87',res/'phase4h-87',res/'phase4i-87',res/'phase4j-87',res/'phase4k-87',res/'phase4l-87']:
  for line in (old/'SHA256SUMS').read_text().splitlines():
   sha,rel=line.split('  ',1)
   assert digest(old/rel)==sha,rel
check()
with tempfile.TemporaryDirectory(prefix='check-5a-',dir=res)as tmp:
 tmp=Path(tmp)
 shutil.copytree(src/'tools',tmp/'tools')
 os.environ['PYTHONPATH']=os.pathsep.join(str(d/'tools')for d in [tmp]+[res/n for n in ('phase4l-87','phase4k-87','phase4j-87','phase4i-87','phase4h-87','phase4g-87','phase4f-87','phase4e-88','phase4d-89','phase4c-89','phase4-89','phase4b-89')])
 os.environ['MPLCONFIGDIR']=os.environ['XDG_CACHE_HOME']=str(tmp/'mpl')
 names=set()
 def run(name,*args,cad=False):
  print(name,*args,flush=True)
  result=subprocess.run([kp if cad else sys.executable,'-B',str(tmp/'tools'/f'{name}.py'),*args],capture_output=True,text=True)
  if result.returncode:
   print(result.stdout[-700:],result.stderr[-960:]);raise SystemExit(f'Errore {name}')
  for file in sorted(tmp.glob('*.json')):
   if file.name not in names:
    assert json.loads(file.read_text())==json.loads((src/file.name).read_text()),file.name
    names.add(file.name)
 run('verifica5a',cad=True)
 distance=subprocess.run([kp,'-B',str(tmp/'tools/distanze5a.py')],capture_output=True,check=True)
 assert distance.stdout==(src/'distanze-nm.txt').read_bytes()
 run('paralleli5a',cad=True)
 run('pin5a',cad=True)
 run('finestra5a')
 run('passaggi5a')
 run('strati5a')
 run('mappa5a')
 assert (tmp/'confronto.png').stat().st_size>10000
 assert names=={p.name for p in src.glob('*.json')}
 for file in (src/'studio-hdi').iterdir():assert digest(file)==digest(tmp/'studio-hdi'/file.name),file
 check()
 print('5A verificata.',len(names),'file JSON coincidenti, PCB identico byte per byte, 4L e adottato invariati.')
PY
