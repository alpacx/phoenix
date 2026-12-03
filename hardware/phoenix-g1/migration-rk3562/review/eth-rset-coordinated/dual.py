import json,sys,pcbnew as p
from all_front import front_reach
cases=[(),('e93c9c92',),('a227a760','2ce8bea9','b7938c83'),('e93c9c92','a227a760','2ce8bea9','b7938c83')]
cases += [('b6007f8d','2ce8bea9','b7938c83','a227a760','2446eb45'),('b6007f8d','2ce8bea9','b7938c83','a227a760','2446eb45','e93c9c92')]
out=[]
for case in [cases[int(sys.argv[2])]]:
 b=p.LoadBoard(sys.argv[1]);pad=b.FindFootprintByReference('U5').FindPadByNumber(sys.argv[3])
 gone=[t for t in b.GetTracks() if t.m_Uuid.AsString().startswith(case)]
 for t in gone:b.Remove(t)
 out.append(dict(released=case,results=[front_reach(b,pad,(57.5,30.5,65.,36.),.0125,g) for g in (0,.35)]))
print(json.dumps(out),flush=True)
