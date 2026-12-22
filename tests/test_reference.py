"""Numerical checks independent of the visual fixtures."""
import numpy as np
import pytest
from ymirland.filters import apply

Y, X = np.indices((129,129),dtype=np.float32)
FIELD = X + Y + 30*np.sin(X*.31)


def run(op, amount, a=FIELD, b=None, mask=None, extra=None, **props):
    return apply(dict(op=op, amount=amount, **props), a,b,mask,extra,len(a))


def test_spline_and_grade():
    knots = [[0,.5],[.5,.5],[1,.5]]
    line = run("pathYL",80,points=knots)
    knots[1][1]=.25
    bent = run("pathYL",80,points=knots)
    assert bent[32,64]>.9 and bent[64,64]==0 and line[64,64]>.9
    road = run("roadYL",50,mask=line)
    assert np.std(np.diff(road[64])) < np.std(np.diff(FIELD[64]))*.1
    np.testing.assert_array_equal(road[line==0],FIELD[line==0])


def test_brush_and_translation():
    high=run("brushYL",90)
    low=run("brushYL",10)
    assert np.count_nonzero(high-FIELD) < np.count_nonzero(run("brushYL",90,brushWidth=90)-FIELD)
    assert np.any(high>FIELD) and np.all(low<=FIELD)
    np.testing.assert_allclose(high+low,2*FIELD,atol=.0001)
    np.testing.assert_array_equal(run("moveYL",75)[:,32:],FIELD[:,:-32])
    np.testing.assert_array_equal(run("rotateYL",25),np.rot90(FIELD))
    assert len(np.unique(run("terraces",8)))==11


def test_transport_and_snow():
    sand=run("sandYL",90)
    assert sand.sum()==pytest.approx(FIELD.sum(),rel=1e-6)
    assert (sand*X).sum()>(FIELD*X).sum()
    snow=run("snowYL",50,X)
    assert np.all(snow[:,:65]==X[:,:65]) and snow[0,-1]>128
    assert np.min(run("waterYL",50,X))==64


def test_composite():
    np.testing.assert_allclose(run("combineYL",100,X,Y,extra=FIELD),FIELD)
    np.testing.assert_allclose(run("combineYL",0,X,Y,extra=FIELD),(X+Y)/2)
    mask=(X>64).astype(np.float32)
    red=np.zeros((*mask.shape,3),np.float32)
    red[:,:,0]=1
    blue=red[:,:,::-1]
    out=run("blendYL",100,red,blue,mask)
    np.testing.assert_array_equal(out[:,:65],red[:,:65])
    np.testing.assert_array_equal(out[:,65:],blue[:,65:])
    np.testing.assert_allclose(run("paletteYL",50,X,red),red)
    np.testing.assert_allclose(run("gradeYL",50,out),out)


@pytest.mark.parametrize("strength,operator",[(0,np.logical_and),(50,np.logical_or),(100,np.logical_xor)])
def test_logic(strength,operator):
    a=X>50
    b=Y>30
    np.testing.assert_array_equal(run("logicYL",strength,a,b),operator(a,b))
