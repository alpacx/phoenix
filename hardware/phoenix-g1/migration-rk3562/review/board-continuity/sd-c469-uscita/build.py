from check_c1643_banco import *
p=ROOT/'debug-ae20'/NAME
assert sha(p)=='e247db7e46d786d1e75e1f2dc73cb9115fabe4abe831e72dc67899b1f9a3fdef'
q=ROOT/"sd-c469-uscita"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sd-c469-uscita/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sd-c469-uscita/'+label))))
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
# U4 north edge. Put C469 beneath the regulator with a direct return to the thermal pad.
retire('0b342c3 b68af7a','GND')
place('C425',(59.444,3.68),180,F)
place('C469',(60.665,6.195),-90,B)
# Keep the C425 drill-to-SMD gap and the return distance of the supply feed.
feed=(60.374,2.728)
barrelmove('e370d73',feed,'+3V3_SYS')
old['c9b8786'].SetEnd(vec((60.38,2.77)))
old['d498a2a'].SetEnd(vec(feed))
site=(60.7,4.835)
via(site,'+3V3_SD','sd-v')
trace('+3V3_SD',[(60.7,5.152),site],'sd',F)
trace('+3V3_SD',[site,(60.665,5.715)],'cap',B,.32)
trace('GND',[(60.665,6.675),(60.665,7.665),(61,8)],'g',B,.5)
trace('GND',[(60.665,6.675),(60,7.34),(60,8)],'g2',B,.5)
retire('ad1521b aaa65a9 a155a5b','+3V3_SYS')
trace('+3V3_SYS',[(60.02,4.4),(60.285,4.135),(60.66,3.76),(60.66,3.55)],'rear',B,.3)
# Source flanks
retire('d79b8bd f471463 15580e6 62eef43 e1971fb','+1V8_SYS')
retire('f655ffa 89ceeec c8941ea','+3V3_SYS')
# Flare away from U4.58 in opposite directions between the two adjacent toes.
def flank(s):
    return [(round(60.7+s*dx,6),y) for dx,y in [(.35,5.59),(.35,5.303),(.355,5.256),(.362,5.218),(.374,5.18),(.389,5.143),(.409,5.11),(.431,5.077),(.452,5.047),(.474,5.01),(.491,4.97),(.503,4.918),(.506,4.87)]]
trace('+1V8_SYS',flank(-1)+[(60.16,4.82),(60.114,4.789)],'sense',F,.127)
trace('+1V8_SYS',[(60.114,4.789),(59.98,4.72)],'sense2',F,.2)
trace('+3V3_SYS',flank(1)[:-2],'sys',F,.127)
trace('+3V3_SYS',flank(1)[-3:]+[(61.206,4.66)],'syswide',F,.15)
trace('+3V3_SYS',[(61.206,4.66),(61.206,4.50)],'sysneck',F,.2)
trace('+3V3_SYS',[(61.206,4.5),(61.206,4.0)],'sys2',F,.3)
# Move the IO via eastwards and route together with U4.53 and U4.54.
io=(61.713,4.873)
barrelmove('9259d16',io,'+3V3_IO')
retire('dd9a29e ac8af74 f02f048','+3V3_IO')
trace('+3V3_IO',[(61.75,5.59),(61.75,5.03),io],'io',F,.127)
for key in ('11b150c','a1866bf','b1b9a12'):old[key].SetStart(vec(io))
retire('35c109d b933325 8373d9d 51eebd0 644bb98','+3V3_SYS')
trace('+3V3_SYS',[(62.1,5.59),(62.1,5.283),(62.116,5.20),(62.134,5.13),(62.157,5.09),(62.183,5.025),(62.202,4.947),(62.216,4.856),(62.225,4.557),(62.16,4.501)],'vin5',F,.127)
trace('+3V3_SYS',[(62.16,4.501),(61.575,4)],'vin5b',F,.20)
retire('3bae3e8 f64d8a9 581ac03 9b1d260 1110c47 fdc00ec 84ec569','PMIC_SW5')
trace('PMIC_SW5',[(62.45,5.59),(62.457,5.268),(62.467,5.209),(62.488,5.151),(62.518,5.10),(62.558,5.05),(62.605,4.984),(62.601,4.54),(62.59,4.33)],'sw5',F,.127)
trace('PMIC_SW5',[(62.59,4.33),(62.59,4.15)],'sw5neck',F,.3)
trace('PMIC_SW5',[(62.59,4.15),(62.59,3.84),(62.4,3.4)],'sw5b',F,.5)
# Keep both inner layers clear of the drill and the antipad.
retire('039883e c4bcd99 5f1275f d58d5f1 18372f1','EXP_GPIO1')
trace('EXP_GPIO1',[(58.6,6.25),(59.765,5.085),(59.765,4.389),(60.504,3.65),(61.3,3.65)],'gp1',I2)
retire('acdf0bc','EXP_GPIO0')
trace('EXP_GPIO0',[(58.9,6.6),(60.195,5.305),(60.195,4.585),(60.68,4.1),(61.4,4.1)],'gp0',I2)
retire('93337e6 3c5ba57 2649fb9 14ddf4f da984b2 38cd122 e3c191f','EXP_SPI_CS0_N')
trace('EXP_SPI_CS0_N',[(58,7.05),(59.75,5.3),(59.75,4.41),(60.61,3.55),(61.3,3.55)],'cs',I3)
retire('cc91379 1617017 f704e52 b0a8bae 348336f','EXP_SPI_CLK')
trace('EXP_SPI_CLK',[(58.35,7.35),(60.188,5.512),(60.188,4.606),(60.79,4.004),(61.496,4.004),(61.7,3.8)],'clk',I3)
# Pad fillet at U4.58. The entire connection uses a separate 0.20 mm track.
# The additional copper covers the inner shoulders of the round contact.
outline=pcb.SHAPE_POLY_SET()
outline.NewOutline()
profile=[(5.40,.072),(5.295,.073),(5.25,.074),(5.221,.077),(5.195,.083),(5.159,.094),(5.136,.096)]
for y,r in profile:outline.Append(vec((60.7-r,y)))
for y,r in reversed(profile):outline.Append(vec((60.7+r,y)))
fillet=pcb.PCB_SHAPE(b)
fillet.SetShape(pcb.SHAPE_T_POLY)
fillet.SetPolyShape(outline)
fillet.SetFilled(True)
fillet.SetWidth(0)
fillet.SetLayer(F)
fillet.SetNet(b.FindNet('+3V3_SD'))
fillet.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sd-c469-uscita/fillet'))))
b.Add(fillet)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
