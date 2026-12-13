"""sda-ae23-uscita"""
from check_c1643_banco import *
p=ROOT/'scl-u10-r414'/NAME
assert sha(p)=='e0b3e2c91e4af7e4802f15ce1d3763f2c91a93a5dd69c915b20294147fd89bae'
q=ROOT/'sda-ae23-uscita'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sda-ae23-uscita/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sda-ae23-uscita/'+label))))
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
        b.Delete(old[k])
def barrelmove(k,site,net):
    v=old[k]
    assert isinstance(v,pcb.PCB_VIA) and v.GetNetname()==net
    v.SetPosition(vec(site))
    return v
def pad(n):
    r,i=n.split('.')
    return xy(b.FindFootprintByReference(r).FindPadByNumber(i).GetPosition())

# La catena dati d'espansione esce già sul fronte fino al foro di J3.
# I tre cambi di strato liberati diventano di SDA, SDA e TXD1.
retire('0d0a9e9 1171e0d 1185708 1621886 1b298fc 235de5f 2d7d260 4299384 44375c6 455b071 4fd9267 6ebf287 705aa9f a34c762 a389ef7 aeb1fab b191c5b bb6f94b d9ad23b f965160 068d16f 2ff76df 35ced41 551388d 5e45ca8 6de3bff 89f2a6d 8dc0a20 eacd65c f5f7db4 e2d652e','EXP_I2C_SDA')
retire('273233d 39eb05d 8e6a4fa d8aa7f1','EXP_SPI_CLK')
retire('ae10813','EXP_I2C_SCL')
retire('5c276b3 37fac24 e454f76 67efa0a 30a744f ba30c7e f2e389a','GND')
retire('0858502 425c9ea 5297343 73c7b19 a1828cd affa997 c69c758 c96c213 f68503a 7a47cff 90397a6 cf1d384 a592308','ETH_MDC')
retire('015a651 03d6e02 0ce9a11 439d89a 70c9609 ab8e93a bc20ac0 423faba 5516983 a9d189d aadf29f cf259c6 d51df64 e368962 bbeb225','PHY_TXD1')
retire('b6683cd b6ea04e 6e4549f 3b19203 a2c8c50 fb325ef 38374f5 3e55f93 a6e3c8b','+3V3_PHY')
retire('3d653f9 4d1c7c5 33b8f71 ca523e9 987b70b 3e6db72 59802dc 889b26b f1ad89c','+3V3_IO')
retire('337b907 6a65715 ed5e416','VDD_CPU')
retire('172e116 63b0864 cece760','CPU_FB_SENSE')
retire('55e808e c00bb41 1861efb 95ccd15','WIFI_CLK')
retire('0997d91 694337a f4f2ba8 d18d3fa','WIFI_LPO')
retire('07bd770 0d66d01 6064412 c37caed','WIFI_LPO_SRC')
place('C2004',(53.735, 27.975),180)
place('R2003',(57.98, 22.5),0,F)
barrelmove('4f4bd44',(54.472, 28.728),'+3V3_PHY').Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
barrelmove('ab7ad60',(56.843, 23.007),'WIFI_LPO')
barrelmove('7ea3dc2',(57.47, 24.531),'PHY_TXD1')
via((47.75, 25.075),'I2C0_SDA','fuga')
via((53.36, 24.256),'I2C0_SDA','salita')
via((50.79, 24.12),'PHY_TXD1','tx-fronte')
via((55.268, 28.82),'ETH_MDC','mdc-fronte')
trace('PHY_TXD1',[(57.47, 24.531), (57.46, 25.33)],'tx-phy',I3,0.2)
trace('EXP_I2C_SDA',[(43.47, 25.565), (43.02, 25.756), (42.896, 25.756), (42.744, 25.916), (42.744, 26.104), (42.584, 26.256), (42.396, 26.256), (42.244, 26.416), (42.244, 26.604), (41.98, 26.856), (41.748, 26.884), (41.456, 27.176), (41.46, 27.876), (41.612, 28.077), (41.625, 28.288), (41.56, 28.72)],'ae15',F,0.0762)
trace('EXP_SPI_CLK',[(44.0, 25.5), (43.75, 25.79), (43.75, 26.115), (43.615, 26.25), (43.385, 26.25), (43.25, 26.385), (43.25, 27.077), (43.138, 27.18)],'ae16',F,0.0762)
trace('EXP_I2C_SCL',[(44.055, 26.0), (44.21, 27.02)],'af16',F,0.0762)
trace('GND',[(43.602, 26.598), (43.678, 27.205)],'ag15',F,0.2)
trace('GND',[(42.5, 25.5), (42.7, 25.32), (43.0, 25.31), (43.0, 25.0)],'ae14',F,0.35)
trace('I2C0_SDA',[(47.5, 25.5), (47.75, 25.075)],'ae23',F,0.2)
trace('I2C0_SDA',[(47.75, 25.075), (48.31, 25.235), (48.94, 25.22), (50.57, 23.59), (52.5, 23.59), (52.86, 24.035), (53.36, 24.256)],'ponte',I2,0.2)
trace('I2C0_SDA',[(53.36, 24.256), (53.6, 24.294), (55.61, 24.294), (55.61, 23.89), (56.023, 23.558), (56.967, 23.55), (57.605, 23.773)],'y-alto',F,0.2)
trace('PHY_TXD1',[(47.96, 25.616), (48.38, 25.645), (49.255, 25.615), (50.775, 24.105), (50.79, 24.12)],'tx-interno',I2,0.2)
trace('PHY_TXD1',[(50.79, 24.12), (51.28, 24.68), (52.16, 24.694), (52.85, 24.694), (53.19, 24.788), (53.49, 24.788), (53.72, 24.694), (55.77, 24.694), (56.006, 24.48), (56.507, 23.966), (56.91, 23.966), (57.226, 24.163), (57.47, 24.531)],'y-basso',F,0.2)
trace('ETH_MDC',[(48.17, 26.04), (48.768, 27.168), (50.768, 29.152), (50.976, 29.22), (51.264, 29.508), (51.264, 30.152), (51.624, 30.508), (53.486, 30.507), (55.1, 28.893), (55.268, 28.82)],'mdc-sud',I2,0.2)
trace('ETH_MDC',[(55.268, 28.82), (55.74, 29.032), (56.072, 29.028), (56.408, 28.692), (56.404, 28.08), (55.605, 27.28)],'mdc-phy',F,0.2)
trace('+3V3_PHY',[(54.629, 27.315), (54.464, 27.931), (54.472, 28.728)],'phy-uscita',I2,0.2)
trace('+3V3_PHY',[(54.472, 28.728), (54.665001, 30.625)],'phy-ramo',B,0.2)
trace('+3V3_IO',[(54.1, 27.85), (54.215, 27.975)],'c2004-in',B,0.4)
trace('+3V3_IO',[(54.215, 27.975), (53.85, 28.6)],'c2004-out',B,0.2)
trace('GND',[(53.255, 27.975), (52.968, 28.219), (52.55, 28.8)],'c2004-gnd',B,0.3)
trace('VDD_CPU',[(56.286, 23.722), (57.242, 23.399), (58.363, 22.561)],'cpu-lettura',I2,0.2)
trace('CPU_FB_SENSE',[(59.4, 22.8), (59.17, 22.8), (58.552, 23.346), (58.382, 23.534)],'cpu-fb',F,0.2)
trace('WIFI_CLK',[(55.68, 23.357), (56.849, 23.47), (57.091, 23.465), (57.39, 23.242), (57.61, 23.246), (59.625, 23.246)],'clock',I3,0.2)
trace('WIFI_LPO_SRC',[(56.1, 23.1), (56.452, 22.644), (56.64, 22.46), (57.254, 22.46), (57.47, 22.5)],'lpo-source',F,0.2)
trace('WIFI_LPO',[(56.843, 23.007), (57.28, 23.128), (57.864, 23.128), (58.49, 22.5)],'lpo-front',F,0.2)
trace('WIFI_LPO',[(56.504, 23.5), (56.843, 23.007)],'lpo-back',B,0.2)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
