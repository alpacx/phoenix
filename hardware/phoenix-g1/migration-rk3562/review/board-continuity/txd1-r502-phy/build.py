from check_c1643_banco import *
p=ROOT/'mdc-ac1-phy'/NAME
assert sha(p)=='c363176e4582b93a21476be79beed268ed4756adc3be6fec7438a9c8adb017a0'
q=ROOT/'txd1-r502-phy'/NAME
q.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(p.parent/nm,q.parent/nm)
b=load(p)
B=pcb.B_Cu
F=pcb.F_Cu
def trace(net,path,key,layer=B,w=.2):
    for i,(a,z) in enumerate(zip(path,path[1:])):
        t=pcb.PCB_TRACK(b)
        t.SetStart(vec(a)); t.SetEnd(vec(z))
        t.SetLayer(layer); t.SetWidth(round(w*1e6))
        t.SetNet(b.FindNet(net))
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdc-reset-184/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,label,net="ETH_TXCLK"):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdc-reset-184/'+label))))
    b.Add(t)
src=p;dst=q
for t in list(b.GetTracks()):
 if uid(t).startswith("34504188"):t.SetPosition(vec((67.05,30.08)))
 if xy(t.GetStart())==(69.530435,27.773913) and xy(t.GetEnd())==(66.2,31.2):b.Delete(t)
trace("+3V3_PHY",[(69.530435,27.773913),(67.55,30.45),(66.2,31.2)],"rail17",pcb.In2_Cu)
via((66.35,30.106),"tx17","PHY_TXD1")
trace("PHY_TXD1",[(65.4,30.4),(65.79,30.4),(66.35,30.106)],"front17",F)
trace("PHY_TXD1",[(66.35,30.106),(65.96,30.04),(64.46,28.49),(64.46,25.72)],"north17",pcb.In2_Cu)
for t in list(b.GetTracks()):
 if t.GetNetname()=="GND":
  if xy(t.GetStart())==(64.401,24.335):t.SetStart(vec((64.25,24.34)))
  if xy(t.GetEnd())==(64.401,24.335):t.SetEnd(vec((64.25,24.34)))
  if xy(t.GetStart())==(64.556,24.732):
   if isinstance(t,pcb.PCB_VIA):t.SetPosition(vec((64.25,24.76)))
   else:t.SetStart(vec((64.25,24.76)))
  elif xy(t.GetEnd())==(64.556,24.732):t.SetEnd(vec((64.25,24.76)))
 if t.GetLayer()==pcb.In2_Cu:
  if xy(t.GetStart())==(64.32,23.714):t.SetStart(vec((63.94,23.43)))
  if xy(t.GetEnd())==(64.32,23.714):t.SetEnd(vec((63.94,23.43)))
via((64.91,24.76),"bridge17","PHY_TXD1")
trace("PHY_TXD1",[(64.46,25.72),(64.91,25.27),(64.91,24.76)],"bridge2",pcb.In2_Cu)
trace("PHY_TXD1",[(64.91,24.76),(64.91,25.18),(64.67,25.42),(57.55,25.42)],"bridge3",pcb.In3_Cu)
moves={(55.85,22.538):(55.84,22.538),(57.785,20.365):(57.785,20.17),(56.426,22.026):(56.35,21.96),
(56.505,23.198):(56.459,23.23),(56.977,22.934):(56.75,22.779),(55.607,19.876):(55.95,19.876),(57.607,21.586):(57.94,21.522),(58.437,24.971):(58.37,24.97),
(56.848,24.821):(56.73,24.821),(56.982,24.467):(56.72,24.476),
(56.867,23.717):(56.878,23.416),
(57.577,23.93):(57.605,23.773),
(57.269,22.419):(57.67,22.406),
(55.731,21.084):(56.085,21.084),
(56.068,22.947):(56.11,22.51),
(56.18,22.835):(57.109,22.508),
(56.162,23.357):(56.26,22.93),
(56.409,23.246):(56.972,22.913)}
for t in list(b.GetTracks()):
 a,z=xy(t.GetStart()),xy(t.GetEnd())
 if isinstance(t,pcb.PCB_VIA):
  if a in moves:t.SetPosition(vec(moves[a]))
  continue
 if a in moves:t.SetStart(vec(moves[a]))
 if z in moves:t.SetEnd(vec(moves[z]))
 if a in [(56.18,22.835),(56.409,23.246),(54.411,22.947),(54.157,23.357)]:
  turn={(56.18,22.835):(57.56,22.835),(56.409,23.246):(57.425,23.246),(54.411,22.947):(55.46,22.947),(54.157,23.357):(55.68,23.357)}[a]
  t.SetEnd(vec(turn))
  trace(t.GetNetname(),[turn,moves.get(z,z)],str(a),pcb.In3_Cu)
for t in list(b.GetTracks()):
 if t.GetNetname()=="I2C0_SDA" and xy(t.GetEnd())==(58.37,24.97) and xy(t.GetStart())==(57.605,23.773):
  t.SetEnd(vec((57.83,23.98)))
  trace("I2C0_SDA",[(57.83,23.98),(58.37,24.97)],"sdaearly",pcb.In3_Cu)
trace("PHY_TXD1",[(57.55,25.42),(57.46,25.33),(57.458,24.47)],"early",pcb.In3_Cu)
via((57.458,24.47),"earlyvia","PHY_TXD1")
trace("PHY_TXD1",[(57.458,24.47),(57.27,24.23),(57.00,23.946),(55.61,23.946)],"earlyfront",F)
for t in list(b.GetTracks()):
 if t.GetNetname()=="ETH_MDC":
  for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
   if site in [(55.59,24.49),(54.16,24.49)]:setter(vec((53.72 if site[0]==54.16 else site[0],24.694)))
trace("PHY_TXD1",[(55.61,23.946),(55.61,24.294),(54.02,24.294)],"throat",F)
y=b.FindFootprintByReference("Y2001")
y.Move(vec((0.030,0)))
for t in list(b.GetTracks()):
 if t.GetNetname()=="ETH_MDC":
  for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
   if site[0]==55.59:setter(vec((55.605,site[1])))
offsets={(54.5,25.6):(54.62,25.59),(54.55,25.65):(54.63,25.60),(54.6,25.65):(54.64,25.64),(54.596,27.066):(54.775,27.032),(54.629,27.315):(54.629,27.315),(54.4,25.55):(54.60,25.57),(54.45,25.6):(54.61,25.58),(54.59,25.56):(54.58,25.55),(54.155,25.643):(54.155,25.643),(54.991,26.384):(54.991,26.384),(54.513,26.754):(54.545,26.76),(54.25,24.809):(54.54,24.809),(54.25,25.769):(54.54,25.769),(54.25,25.5):(54.585,25.55),(54.3,25.55):(54.59,25.56),(55.045,26.22):(55.066,26.52),(52.16,24.68):(52.16,24.694),(53.47,24.24):(53.446,25.15),(53.39,25.37):(53.446,25.81),(54.05,26.04):(53.84,26.46),(52.89,26.04):(52.89,26.46),(54.04,25.58):(54.13,26.045),(53.75,25.97):(53.52,26.57),(52.5,25.8):(52.5,26.25),(53.7,27.0):(53.7,27.45),(53.19,24.79):(53.19,24.694),(53.49,24.79):(53.49,24.694),(52.85,24.49):(52.85,24.694),(52.43,24.49):(52.43,24.694),(53.948,24.463):(53.95,25.17),(54.155,24.644):(54.155,25.35)}
for t in list(b.GetTracks()):
 a,z=xy(t.GetStart()),xy(t.GetEnd())
 if isinstance(t,pcb.PCB_VIA):
  if a in offsets:t.SetPosition(vec(offsets[a]))
  continue
 if a in offsets:t.SetStart(vec(offsets[a]))
 if z in offsets:t.SetEnd(vec(offsets[z]))
 if a==(54.513,26.754):t.SetStart(vec((54.77,26.86)))
 if z==(54.513,26.754):t.SetEnd(vec((54.77,26.86)))
 if a==(54.25,25.5) and z==(54.05,26.04):t.SetStart(vec((54.585,25.55)))
 if a==(54.25,24.809) and z==(53.39,25.37):
  t.SetEnd(vec((53.97,24.965)))
  trace("GND",[(53.97,24.965),(53.94,25.39),(53.446,25.81)],"gret",B,.25)
b.FindFootprintByReference("C2006").Move(vec((.29,0)))
b.FindFootprintByReference("C2006").Move(vec((0,.125)))
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  if site==(53.322,23.605): (t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec((53.32,23.605)))
  if site==(52.063,23.273):setter(vec((51.84,23.58)))
  if site==(52.886,23.544):setter(vec((52.90,23.39)))
  if site in [(53.19,24.694),(53.49,24.694)]:setter(vec((site[0],24.788)))
  if site==(53.446,25.15):(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec((53.35,25.24)))
  if site==(53.446,25.81):(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec((53.445,25.89)))
  if site==(53.94,25.39):setter(vec((53.958,25.51)))
  if site==(53.84,26.46):setter(vec((53.84,26.55)))
  if site==(52.89,26.46):setter(vec((52.89,26.55)))
  if site==(53.52,26.57):setter(vec((53.52,26.72)))
  if site==(54.13,26.045):setter(vec((54.111,26.065)))
  if site==(54.585,25.55):setter(vec((54.615,25.68)))
  if site==(53.0,26.25) and t.GetNetname()=="+3V3_IO":setter(vec((53.0,26.39)))
  if site in [(54.59,25.56),(54.6,25.57),(54.615,25.68)]:setter(vec((site[0],site[1]+.119)))
  if site==(49.99,24.16):setter(vec((49.99,24.24)))
  if site==(52.818,24.167):setter(vec((52.36,24.45)))
trace("PHY_TXD1",[(54.02,24.294),(53.6,24.294),(53.36,24.256)],"east",F)
via((53.36,24.256),"eastvia","PHY_TXD1")
trace("PHY_TXD1",[(53.36,24.256),(52.65,23.94),(52.31,23.54)],"in2east",pcb.In2_Cu)
for t in list(b.GetTracks()):
 if t.GetNetname()=="WIFI_D1" and (xy(t.GetStart())==(50.872,23.434) and isinstance(t,pcb.PCB_VIA) or t.GetLayer()==pcb.In2_Cu and 50.8<xy(t.GetStart())[0]<52.4):b.Remove(t)
for t in list(b.GetTracks()):
 if xy(t.GetStart())==(52.52,24.47) and xy(t.GetEnd())==(52.52,27.35):
  b.Remove(t)
  trace("+5V_MAIN",[(52.52,24.47),(52.52,24.68),(52.417,25.13),(52.417,25.52),(52.52,25.98),(52.52,27.35)],"dog",pcb.In3_Cu,1)
 if xy(t.GetStart())==(51.7,27.55) and xy(t.GetEnd())==(51.7,24.6):
  b.Remove(t)
  trace("EXP_SPI_MOSI",[(51.7,27.55),(51.7,26.1),(51.594,25.52),(51.594,24.86),(51.7,24.6)],"mos",pcb.In3_Cu)
trace("WIFI_D1",[(52.172,23.197),(52.809,23.60),(52.81,24.69),(53.35,25.24)],"backd1",B)
trace("PHY_TXD1",[(52.31,23.54),(51.24,23.54),(50.60,23.55),(50.22,23.664),(49.89,23.749),(49.30,24.17)],"west4",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  change={(48.51,25.16):(48.85,25.67),(48.99,25.16):(48.99,25.31),(48.844,24.09):(48.73,24.01),(48.385,24.561):(48.44,24.537),(47.88,25.79):(48.23,26.10),(46.78,25.79):(46.89,25.977),(47,26.35):(47,26.523),(47.26,25.42):(47.26,25.227),(46.82,25.42):(46.82,25.227),(47.1,24.9):(47.116,24.837),(47.53,26.5):(47.575,26.5),(47.28,24.254):(47.28,24.254),(46.22,26.24):(46.22,26.32),(45.22,26.42):(45.22,26.59),(46.4,25.48):(46.4,25.235),(45.55,25.78):(45.55,25.59)}
  if not isinstance(t,pcb.PCB_VIA) and t.GetNetname()=="EXP_I2C_SDA" and t.GetLayer()==pcb.In2_Cu and 46.39<xy(t.GetStart())[0]<47.3 and 25<xy(t.GetStart())[1]<25.6:t.SetWidth(76200)
  if site in change:(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec(change[site]))
trace("PHY_TXD1",[(49.30,24.17),(48.89,24.66),(48.57,25.015),(48.39,25.04),(48.23,25.46),(47.96,25.616),(47.72,25.61),(47.36,25.566),(47.01,25.566),(46.73,25.579),(46.41,25.643),(45.52,26.024),(44.89,26.23),(44.31,26.485)],"wake",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  change={(43.67,26.37):(42.625,26.77),(43.65,27.48):(42.565,27.51),(43,27.8):(42.51,27.74)}
  if site in change and t.GetNetname()=="EXP_I2C_SDA":setter(vec(change[site]))
 if t.GetNetname()=="EXP_I2C_SDA" and xy(t.GetStart())==(42.625,26.77):
  t.SetEnd(vec((43.7,26.236)))
  trace("EXP_I2C_SDA",[(43.7,26.236),(44.32,26.07)],"sdabow",pcb.In2_Cu,.1)
 if t.GetNetname()=="EXP_I2C_SDA" and xy(t.GetStart())==(41.56,28.72) and t.GetLayer()==pcb.In2_Cu:t.SetWidth(100000)
trace("PHY_TXD1",[(44.31,26.485),(44.155,26.49),(43.96,26.535),(43.683,26.76),(43.683,27.53),(43.34,27.793),(42.84,27.916),(42.47,28.37)],"sda_pass",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  change={(42.6,29.6):(42.75,29.90),(42.74,29.78):(42.74,30.05),(42.27,29.01):(42.38,29.36),(41.97,29.36):(41.98,29.685),(40.53,29.36):(40.57,29.685)}
  if site in change:(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec(change[site]))
trace("PHY_TXD1",[(42.47,28.37),(42.134,28.81),(41.922,29.157),(41.61,29.264),(40.76,29.264)],"westpass",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  change={(39,28.04):(39.04,28.30),(38.12,28.04):(38.01,28.33),(37.66,27.91):(37.68,28.12),(38.55,28.55):(38.62,28.77),(37.52,28.55):(37.48,28.71),(38.55,26.966667):(38.55,26.836),(38.225,27.083333):(38.225,26.923)}
  if site in change:setter(vec(change[site]))
trace("PHY_TXD1",[(40.76,29.264),(40.65,29.21),(39.22,27.875),(38.06,27.855),(37.99,27.815)],"ddrpass",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  change={(36.82,28.8):(36.751,28.963),(37.48,28.71):(37.4,28.73),(36.57,27.3):(36.49,27.41),(37.245,27.39):(37.02,27.46),(37.245,26.8):(37.04,26.8),(37.68,28.12):(37.55,28.16),(37.9,27.2):(38.128,27.18),(38.225,26.923):(38.51,26.865)}
  if site in change:(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec(change[site]))
trace("PHY_TXD1",[(37.99,27.815),(37.74,27.74),(37.51,27.42),(37.46,26.8),(37.47,25.65)],"nordpass",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  change={(36.06,24.67):(36.06,24.79),(35.38,24.03):(35.38,23.83),(36.66,24.03):(36.64,23.837),(35.64,25.49):(34.96,25.48)}
  if site in change:(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec(change[site]))
for t in list(b.GetTracks()):
 if t.GetNetname()=="VDD_NPU_COM" and xy(t.GetEnd())==(34.95,25.02) and xy(t.GetStart())[0]==36.7:
  t.SetEnd(vec((35.91,25.247)))
  trace("VDD_NPU_COM",[(35.91,25.247),(34.95,25.02)],"comwest")
for t in list(b.GetTracks()):
 if t.GetNetname()=="ETH_TXD2" and xy(t.GetStart())==(37.84,23.844) and xy(t.GetEnd())==(34.94,23.22):
  t.SetEnd(vec((36.69,23.404)))
  trace("ETH_TXD2",[(36.69,23.404),(34.94,23.22)],"tx2north",pcb.In2_Cu)
trace("PHY_TXD1",[(37.47,25.65),(37.47,25.46),(36.27,24.25),(35.79,24.25),(35.47,24.63),(35.45,25.02)],"giro",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for site,setter in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  if site==(35.6,27.97):setter(vec((35.6,27.985)))
  if t.GetNetname()=="+1V1_LPDDR4" and site[0] in (36.7,37,37.3) and 27.4<site[1]<28:setter(vec((site[0]+(.19 if site[0]==37 else 0),site[1]+.15)))
  if site==(35.8,26.2):(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec((36.48,27.04)))
  if site==(35.9,27.1):(t.SetPosition if isinstance(t,pcb.PCB_VIA) else setter)(vec((35.87,27.18)))
 if uid(t).startswith("3d6737f6"):t.SetWidth(450000);t.SetDrill(200000);t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
 if uid(t).startswith("214a710d"):t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
 if uid(t).startswith("3c4b9278"):b.Delete(t);continue
 if uid(t).startswith("74b93b54"):t.SetStart(vec((36.03,26.756)))
trace("GND",[(36.5,26.5),(36.25,26.576),(36.03,26.756)],"gndbend",F,.3)
trace("RESET_N",[(36.48,27.04),(36.55,26.83),(36.21,26.65),(35.35,26.65),(34.9,26.2)],"rstest",pcb.In3_Cu)
trace("PHY_TXD1",[(35.45,25.02),(35.45,26.10),(35.8,26.2)],"finish",pcb.In2_Cu)
via((35.8,26.2),"r502end","PHY_TXD1")
trace("PHY_TXD1",[(35.8,26.2),(35.45,26.1),(35.1,26.1)],"finishF",F)
pcb.ZONE_FILLER(b).Fill(b.Zones());assert pcb.SaveBoard(str(dst),b);b=load(dst)
