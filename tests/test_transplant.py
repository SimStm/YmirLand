import numpy as np
from ymirland.filters import apply, to_srgb, to_linear


def test_local_relief_not_absolute_height():
    y,x=np.indices((101,101),dtype=np.float32)
    base=200-x
    donor=1700+2*y+x+np.maximum(0,15-np.hypot(x-30,y-40))
    node={"op":"transferYL","sourceX":30,"sourceY":40,"destX":70,"destY":65,"radius":20,"amount":100}
    result=apply(node,base,donor,None,None,101)
    assert abs(result[65,70]-base[65,70]-15)<.001
    outside=np.hypot(x-70,y-65)>=20
    np.testing.assert_array_equal(result[outside],base[outside])
    np.testing.assert_array_equal(apply(node,base,donor,np.zeros_like(base),None,101),base)


def test_linear_palette():
    values=np.arange(256,dtype=np.float32)/255
    np.testing.assert_array_equal(np.rint(to_srgb(to_linear(values))*255),np.arange(256))
    rgb=apply({"op":"swatchYL","colors":["#000000","#ffffff"],"amount":50},
              np.array([[0,.5,1]],np.float32),None,None,None,1)
    np.testing.assert_allclose(rgb[0,1],.735357,atol=.00001)
