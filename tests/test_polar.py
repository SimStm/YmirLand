import numpy as np
import pytest

from ymirland.graph import validate_graph
from ymirland.polar import advect, evolve, fracture, polar


def test_calving_budget():
    z = np.zeros((41,41),np.float32)
    z[:,:16] = .85
    node = dict(amount=80,sea=40,iterations=24,freeze=0,snowline=50)
    glacier,floes,labels = evolve(node,z,None,13)
    assert glacier.sum()>0 and floes.sum()>0
    assert not glacier[:,16:].any() and not labels[:,:16].any()
    assert glacier.sum()+floes.sum()==pytest.approx(.35*80*.00035*24*41*16,rel=1e-5)
    assert not any(x.any() for x in evolve(dict(node,freeze=50),z,np.zeros_like(z),13))


@pytest.mark.parametrize("direction",[0,90,165,270,350])
def test_closed_coast_and_rigid_floes(direction):
    water = np.ones((53,53),bool)
    water[:,33] = False
    sheet = np.zeros(water.shape,np.float32)
    sheet[14:23,6:14] = 1
    sheet[18:30,20:24] = 2
    sheet[31:36,16:23] = 3
    before,count = fracture(sheet,7,np.random.default_rng(54))
    after,labels = advect(sheet,water,7,direction,30,np.random.default_rng(54))
    assert count>=3 and not after[:,33:].any()
    assert not np.array_equal(before,labels)
    for label in range(1,count+1):
        old = np.argwhere(before==label)
        new = np.argwhere(labels==label)
        np.testing.assert_array_equal(old-old[0],new-new[0])
        np.testing.assert_array_equal(sheet[before==label],after[labels==label])
    assert after.sum()==sheet.sum()


def test_current_and_stationary_state():
    water = np.ones((81,81),bool)
    sheet = np.zeros(water.shape,np.float32)
    sheet[40,40] = 1
    for angle,axis,sign in [(0,1,1),(90,0,1),(180,1,-1),(270,0,-1)]:
        moved,_ = advect(sheet,water,12,angle,20,np.random.default_rng(1))
        assert (np.argwhere(moved)[0,axis]-40)*sign>=9
    still,_ = advect(sheet,water,12,0,0,np.random.default_rng(1))
    np.testing.assert_array_equal(still,sheet)


def test_large_grid_and_repeatability():
    z = np.tile(np.linspace(-500,1000,513,dtype=np.float32),(513,1))
    node = dict(op="floesYL",amount=72,sea=45,bearing=360)
    mask = polar(node,z,None,42)
    np.testing.assert_array_equal(mask,polar(node,z,None,42))
    assert mask.max()==1 and not mask[z>=175].any()
    surface = polar(dict(node,op="glacierYL"),z,None,42)
    assert np.all(surface>=z) and surface.min()>=175
    rgb = polar(dict(node,op="polarYL"),z,None,42)
    assert rgb.shape==(513,513,3) and rgb.min()>=0 and rgb.max()<=1


@pytest.mark.parametrize("key,value",[("bearing",361),("drift",-1),("fragment",101),("freeze",False)])
def test_invalid_controls(key,value):
    nodes = [dict(op="mountain",amount=33),dict(op="polarYL",a=0,amount=50)]
    assert validate_graph(dict(nodes=nodes,output=1))
    nodes[1][key] = value
    assert not validate_graph(dict(nodes=nodes,output=1))
