"""Metric surface normals and terrain horizon visibility, evaluated before preview decimation."""
import numpy as np


def normals(field, pixel):
    south,east=np.gradient(field,pixel)
    inv=1/np.sqrt(1+east*east+south*south)
    return np.stack((-east*inv,south*inv,inv),axis=-1)


def visibility(field,pixel):
    # Measure the highest obstruction in eight azimuths, relative to the local tangent.
    # A plane, even a steep one, should not shadow itself.
    n=len(field)
    south,east=np.gradient(field,pixel)
    blocked=np.zeros_like(field)
    for x,y in ((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)):
        length=(x*x+y*y)**.5
        horizon=(east*x+south*y)/length
        tangent=np.arctan(horizon)
        for step in (1,2,4,8,16,32,64,128,256):
            if step>max(2,(n-1)//8) or step>=n:
                break
            dx,dy=x*step,y*step
            src=np.s_[max(0,-dy):n-max(0,dy),max(0,-dx):n-max(0,dx)]
            dst=np.s_[max(0,dy):n-max(0,-dy),max(0,dx):n-max(0,-dx)]
            rise=(field[dst]-field[src])/(pixel*step*length)
            np.maximum(horizon[src],rise,out=horizon[src])
        blocked+=np.sin(np.minimum(np.arctan(horizon)-tangent,np.pi/2))**2
    return np.clip(1-blocked/8,0,1)


def preview(field,width):
    from PIL import Image
    from .terrain import encode
    pixel=width/(len(field)-1)
    # Plane geometry is rotated to X east, Y up and Z south before shading.
    normal=normals(field,pixel)
    normal[:,:,1]*=-1
    obj=np.rint((normal[:,:,[0,2,1]]+1)*127.5).astype(np.uint8)
    del normal
    return {"object_normal":encode(Image.fromarray(obj)),
            "sky":encode(Image.fromarray(np.rint(visibility(field,pixel)*255).astype(np.uint8)))}
