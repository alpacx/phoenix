from check_c1643_banco import *
p=ROOT/'sd-c469-uscita'/NAME
assert sha(p)=='a0e88779331a4febafc5902842986f03174f233441191b001cab75ede1f709ef'
q=ROOT/"pmu-u431-c465"/NAME
q.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(p.parent/nm,q.parent/nm)
b=load(p)
B,F,I2,I3=pcb.B_Cu,pcb.F_Cu,pcb.In2_Cu,pcb.In3_Cu
def trace(net,path,key,layer=B,w=.2):
    for i,(a,z) in enumerate(zip(path,path[1:])):
        t=pcb.PCB_TRACK(b)
        t.SetStart(vec(a)); t.SetEnd(vec(z))
        t.SetLayer(layer); t.SetWidth(round(w*1e6))
        t.SetNet(b.FindNet(net))
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/pmu-u431-c465/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/pmu-u431-c465/'+label))))
    b.Add(t)
def place(ref,pos,ang,side=B):
    f=b.FindFootprintByReference(ref)
    assert not f.IsLocked()
    if f.GetLayer()!=side:f.Flip(f.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(ang)
    f.SetPosition(vec(pos))
    return f
old={uid(t)[:7]:t for t in b.GetTracks()}
def retire(keys,net):
    for k in keys.split():
        assert old[k].GetNetname()==net
        b.Delete(old.pop(k))
def barrelmove(k,site,net):
    v=old[k]
    assert isinstance(v,pcb.PCB_VIA) and v.GetNetname()==net
    v.SetPosition(vec(site))
    return v
I4=pcb.In4_Cu
# Close LDO6 at U4.31 with its output capacitor at the source.
pmu='+3V3_PMU'
sysrail='+3V3_SYS'
ddr='+1V1_LPDDR4'
audio='VCCIO_ACODEC'
L=(61.252,13.172)
P=(61.910,13.350)
R=(62.525,13.127)
A=(60.597,13.315)
D=(59.953,13.195)
X=(59.844,16.513)
retire('a17f5af 86fb341',pmu)
trace(pmu,[(5.4,37.2),(6.02,37.2)],'test',F,.25)
retire('192c435','GND')
retire('2af2c85',sysrail)
place('C482',(61.115,11.83),90,B)
place('C465',(62.19,11.83),90,B)
trace('GND',[(60.04,11.595),(61.115,11.35),(62.19,11.35)],'rear-returns',B,.4)
trace('GND',[(61.115,11.35),(61,11.335),(61,10)],'rear-ep',B,.4)
trace('GND',[(62.19,11.35),(62.19,11.19),(61,10)],'rear-ep-diag',B,.4)
trace(sysrail,[(61.115,12.31),L],'vin',B,.3)
trace(pmu,[(62.19,12.31),(61.899,12.601),(61.899,12.85)],'cap',B,.4)
trace(pmu,[(61.899,12.85),P],'cap-end',B,.25)
# South side of U4.
via(P,pmu,'source')
trace(pmu,[(61.75,12.848),(61.75,12.975),(61.806,13.052),P],'src',F)
retire('076dd4f fc0ed38 dca1d59',sysrail)
barrelmove('51fcd7f',L,sysrail)
barrelmove('34c64f1',R,sysrail)
launch=[(.35,5.59),(.35,5.303),(.355,5.256),(.362,5.218),(.374,5.18),(.389,5.143),(.409,5.11),(.431,5.077),(.452,5.047),(.474,5.01)]
flank=[(round(61.75-dx,6),18-y) for dx,y in launch]
trace(sysrail,flank,'u430',F,.127)
trace(sysrail,[flank[-1],L],'u430-end',F,.15)
trace(sysrail,[(62.45,13.05),R],'u433',F,.25)
barrelmove('f80f785',A,audio)
retire('6653193 e584f77 195ecdd 0987554',audio)
trace(audio,[(60.04,12.555),(60.44,12.586),A],'audio-cap',B,.3)
for ident in ('34c64f1','f80f785','c7b5a7d','51fcd7f'):
    old[ident].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
retire('33992f5 f3fb31e 65232a0',audio)
trace(audio,[(60.7,12.85),(60.7,13.03),A],'audio',F)
barrelmove('c7b5a7d',D,ddr)
old['9b347b8'].SetStart(vec(D))
old['b38df1d'].SetEnd(vec(D))
retire('377e456',sysrail)
trace(sysrail,[(59.3,12.789),(59.400475,12.945),(59.434,13.027),(59.455,13.084)],'u424',F,.127)
old['0807d2a'].SetStart(vec((59.455,13.084)))
old['0807d2a'].SetEnd(vec((59.45,13.39)))
old['09b8348'].SetStart(vec((59.45,13.39)))
# Preserve 0.60 mm of copper across the two SYS vias and clear the LDO return on In4.
# Leave the south end of the IO rail and all of the high-current tapers in place.
old['9391184'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
for k,u,w in (('baaad04',(62.18,11.28),(62.97,11.63)),
              ('76ec1fd',(62.97,11.63),(63.25,12.139)),
              ('e358173',(63.25,12.139),(63.445,12.775)),
              ('2780193',(63.466,13.35),(63.397,13.69)),
              ('e6ed80b',(63.397,13.69),(63.08,14.04)),
              ('765fde6',(63.08,14.04),(62.8,14.4))):
    old[k].SetStart(vec(u));old[k].SetEnd(vec(w))
trace('+3V3_IO',[(63.445,12.775),(63.466,13.35)],'io-turn',I2,.85)
old['92496bd'].SetStart(vec((63.7,13.8)))
trace('+3V3_IO',[(63.466,13.35),(63.7,13.8)],'io-arm',I2,.25)
retire('0a51b4f 2e040c8 d7ff79e 2730be5',sysrail)
trace(sysrail,[(60.8,14.1),(61.252,13.648),(61.252,13.294)],'west',I4,.6)
trace(sysrail,[L,(61.262,12.952),(61.424,12.72),(61.72,12.61),(62.1,12.61),(62.35,12.73),(62.49,12.865),R],'main',I2,.6)
old['85b3f84'].SetEnd(vec((62.65,13.127)))
# Keep the centres on the 0.45 mm annuli. The endcaps of both 0.60 mm traces contain the drills.
trace(sysrail,[(61.252,13.294),L],'west-end',I4,.45)
trace(sysrail,[(62.65,13.127),R],'east-end',I4,.45)
# Keep the reserved In3 corridor clear and turn east inside U25 on the back.
via(X,pmu,'crossing')
trace(pmu,[P,(62.106,13.80),(62.106,14.251),X],'trunk',I3,.4)
trace(pmu,[X,(60.13,16.94),(60.39,17.2)],'turn',B,.30)
trace(pmu,[(60.39,17.2),(65.5,17.2)],'east',B,.4)
retire('01449a0','GND')
trace('GND',[(59.4,15.4),(59.1,15.7),(59.1,16.9),(59.4,17.2)],'wifi-gnd',B,.3)
via((58.50,15.70),'GND','stitch')
trace('GND',[(59.1,15.7),(58.50,15.7)],'stitch-link',B,.3)
# Pad fillet at U4.31. The entire connection uses a separate 0.20 mm track.
# The additional copper covers the inner shoulders of the round contact.
outline=pcb.SHAPE_POLY_SET()
outline.NewOutline()
profile=[(5.40,.072),(5.295,.073),(5.25,.074),(5.221,.077),(5.195,.083),(5.159,.094),(5.136,.096)]
for y,r in profile:outline.Append(vec((61.75-r,18-y)))
for y,r in reversed(profile):outline.Append(vec((61.75+r,18-y)))
fillet=pcb.PCB_SHAPE(b)
fillet.SetShape(pcb.SHAPE_T_POLY)
fillet.SetPolyShape(outline)
fillet.SetFilled(True)
fillet.SetWidth(0)
fillet.SetLayer(F)
fillet.SetNet(b.FindNet('+3V3_PMU'))
fillet.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/pmu-u431-c465/fillet'))))
b.Add(fillet)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
