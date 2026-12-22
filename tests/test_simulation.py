"""Synthetic measurements for water, tracer, debris, vegetation and ice."""
import numpy as np
import pytest

from ymirland.graph import validate_graph
from ymirland.simulation import hydro, transport, slide, habitat, simulate


def test_mass_resume():
    bed = np.tile(np.linspace(8, 0, 33), (33, 1))
    rain = np.zeros_like(bed)
    rain[:, 0] = .15
    initial = bed.copy()
    full = hydro(bed, rain, 24, .5, 0)
    first = hydro(bed, rain, 9, .5, 0)
    resumed = hydro(bed, rain, 15, .5, 0, state=first)
    for a,b in zip(full[:4],resumed[:4]):
        np.testing.assert_array_equal(a,b)
    ground, water, sediment, discharge, _ = full
    assert water.sum()==pytest.approx(24*rain.sum())
    assert (ground+sediment).sum()==pytest.approx(initial.sum(),abs=1e-8)
    assert sediment.min()>=-1e-12 and sediment.max()>0
    assert water.min()>=-1e-12 and discharge[:,6].max()>0
    np.testing.assert_array_equal(bed,initial)


def test_basin():
    bed=np.zeros((31,31))
    bed[[5,25],:]=20
    bed[:,[5,25]]=20
    rain=np.zeros_like(bed)
    rain[15,15]=.03
    _,water,*_=hydro(bed,rain,48,0,0)
    assert water[15,15]<.2
    assert water[:5].sum()+water[25:].sum()+water[:,:5].sum()+water[:,25:].sum()==0
    assert water.sum()==pytest.approx(1.44)


def test_pigment():
    bed=np.tile(np.arange(21.,0.,-1), (21,1))
    water=np.ones_like(bed)
    color=np.zeros((*bed.shape,3))
    color[10,3,0]=1
    for _ in range(12):
        transport(bed+water,water,color)
    assert color.sum()==pytest.approx(1)
    assert color[:,:,1:].sum()==0 and color[:,5:,0].sum()>.5


def test_debris_deposited_at_cliff():
    cliff=np.zeros((41,41))
    cliff[:,:20]=100
    eroded=slide(cliff,.85,30,None)
    assert eroded.sum()==pytest.approx(cliff.sum())
    assert eroded[20,20]>5 and eroded[20,19]<95
    np.testing.assert_array_equal(slide(cliff,.85,30,np.zeros_like(cliff)),cliff)


def test_competition():
    z=np.full((80,80),.45,np.float32)
    z[:10]=0
    z[10:,60:]=.85
    trees,grass=habitat(z,.6,12,.2,35,None)
    assert trees.max()>0 and grass.max()>0
    assert (trees+grass).max()<=1.000001
    for a,b in zip((trees,grass),habitat(z,.6,12,.2,35,None)):
        assert a[:10].max()==0 and a[14:,59:61].max()==0
        np.testing.assert_array_equal(a,b)
    assert not np.array_equal(trees,habitat(z,.6,12,.2,28,None)[0])


def test_ice_and_snow():
    z=np.tile(np.linspace(0,1,65), (65,1))
    node={"op":"iceYL","amount":80}
    assert simulate(node,z,None,None,42).min()>=0
    assert np.any(simulate(node,z,None,None,42)<z)
    depth=simulate({"op":"snowDepthYL","amount":50},z,None,None,42)
    assert depth[:,:33].max()==0 and depth[:,-1].min()>0


@pytest.mark.parametrize("field,value",[("rain",101),("iterations",0),("iterations",49),
                                        ("evaporation",-1),("brushWidth",False)])
def test_invalid_controls(field,value):
    assert not validate_graph({"nodes":[{"op":"hydroYL","amount":20,field:value}],"output":0})
