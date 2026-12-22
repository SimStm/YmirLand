"""Terrain filters working in metres, masks in [0,1] and linear array axes Y,X."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .terrain import unit, drainage, relax, transform


def stroke(node, size):
    canvas = Image.new("L",(size,size))
    points = node.get("points") or [[.04,.7],[.26,.45],[.53,.52],[.77,.22],[.97,.31]]
    if node["op"] in ("pathYL","roadYL") and len(points)>2:
        # Interpolate polyline control points with a clamped Catmull-Rom spline.
        knots=np.asarray([points[0],*points,points[-1]],np.float32)
        a,b,c,d=(knots[i:i+len(points)-1,None,:] for i in range(4))
        u=np.linspace(0,1,12,dtype=np.float32)[None,:,None]
        curve=.5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3)
        points=curve.reshape(-1,2)
    pixels = [(round(x*(size-1)),round(y*(size-1))) for x,y in points]
    radius = node.get("brushWidth",40) if node["op"]=="brushYL" else node["amount"]
    width = max(1,round(size*(.004+radius*.001)))
    draw = ImageDraw.Draw(canvas)
    draw.line(pixels,255,width=width,joint="curve")
    r = width//2
    for x,y in pixels:
        draw.ellipse((x-r,y-r,x+r,y+r),255)
    return np.asarray(canvas.filter(ImageFilter.GaussianBlur(width*.23)),np.float32)/255


def to_linear(rgb):
    return np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)


def to_srgb(rgb):
    return np.where(rgb<=.0031308,rgb*12.92,1.055*np.maximum(rgb,0)**(1/2.4)-.055)


def transplant(node,base,donor,mask):
    # Subtract a fitted plane at the outer rim to avoid importing absolute altitude.
    size=len(base)
    sx,sy,dx,dy = [round(node.get(k,v)*(size-1)/100) for k,v in
                   (("sourceX",50),("sourceY",50),("destX",68),("destY",50))]
    radius = max(2,node.get("radius",24)*(size-1)/100)
    y,x=np.ogrid[:size,:size]
    distance=np.hypot(x-sx,y-sy)/radius
    rim=(distance>=.85)&(distance<=1)
    if not rim.any():
        return base.copy()
    yy,xx=np.nonzero(rim)
    slope=np.linalg.lstsq(np.stack([xx-sx,yy-sy,np.ones_like(xx)],axis=1),donor[rim],rcond=None)[0]
    w=np.clip((1-distance)/max(.02,node.get("feather",45)/100),0,1)
    w=w*w*(3-2*w)
    # Taper at raster boundaries too, so an off-centre source has no hard crop seam.
    border=np.minimum(np.minimum(x,size-1-x),np.minimum(y,size-1-y))
    w*=np.clip(border/max(1,radius*.1),0,1)
    delta=(donor-(slope[0]*(x-sx)+slope[1]*(y-sy)+slope[2]))*w
    shifted=np.roll(delta,(dy-sy,dx-sx),axis=(0,1))
    shifted[(x-dx+sx<0)|(x-dx+sx>=size)|(y-dy+sy<0)|(y-dy+sy>=size)]=0
    if mask is not None:
        shifted*=mask
    return (base+shifted*(node["amount"]/100)).astype(np.float32)


def apply(node, a, b, mask, extra, size):
    op = node["op"]
    t = node["amount"]/100
    if op in ("pathYL","maskPaint"):
        return stroke(node,size)
    if op=="logicYL":
        x,y = a>=.5,b>=.5
        return (x & y if t<.33 else x | y if t<.67 else x ^ y).astype(np.float32)
    if op=="gradeYL":
        return np.clip((a-.5)*(.4+t*1.2)+.5,0,1)
    if op=="combineYL":
        return (a+b)*(1-t)*.5+extra*t
    if op=="transferYL":
        return transplant(node,a,b,mask)
    if op=="swatchYL":
        colors=node.get("colors",["#102f48","#327465","#a99c66","#e9f4ff"])
        palette=to_linear(np.array([list(bytes.fromhex(c[1:])) for c in colors],np.float32)/255)
        pos=unit(a)**(.5+t)*(len(colors)-1)
        i=np.minimum(pos.astype(np.int32),len(colors)-2)
        return to_srgb(palette[i]+(palette[i+1]-palette[i])*(pos-i)[...,None]).astype(np.float32)
    if op=="stackYL":
        result = a
        for _ in range(node.get("loops",1)):
            for layer in node.get("layers",[]):
                if not layer.get("disabled"):
                    result = transform(layer["op"],result,None,None,layer["amount"])
        return a + (result-a)*(t if mask is None else mask*t)
    if op in ("portalYL","receiveYL"):
        return a
    if op not in {"roadYL","brushYL","rocksYL","moveYL","strataYL","contourYL","wetYL","wearYL","paletteYL",
                  "aoYL","biomeYL","riverYL","debrisYL","sandYL","repeatYL","slopeRock","lutYL"}:
        return transform(op,a,b,mask,node["amount"])
    z = unit(a)
    span = np.ptp(a)
    if op=="roadYL":
        path = stroke(node,size) if mask is None else mask
        # Regress grade along a track, weighting the centre line most.
        y,x = np.indices(a.shape,dtype=np.float32)/size
        keep=path>.5
        if not keep.any():
            return a
        grade = np.linalg.lstsq(np.stack([x[keep],y[keep],np.ones_like(a[keep])],1),a[keep],rcond=None)[0]
        return a+(grade[0]*x+grade[1]*y+grade[2]-a)*path
    if op=="brushYL":
        result = a+stroke(node,size)*span*(t-.5)
    elif op=="rocksYL":
        y,x = np.indices(a.shape,dtype=np.float32)/size
        q = 5+int(36*t)
        ridge = np.minimum(abs(np.sin((x+z*.09)*q)),abs(np.sin((y+x*.15)*q)))
        result = a+np.minimum(.5,ridge)*span*.12
    elif op=="moveYL":
        off = int((t-.5)*size)
        result = a[:,np.clip(np.arange(size)-off,0,size-1)]
    elif op=="strataYL":
        return .5+.5*np.sin(z*(5+90*t)*np.pi)
    elif op=="contourYL":
        d = np.abs((z*(3+24*t)+.5)%1-.5)
        return transform("colorYL",a,None,None,50)*np.clip(d[...,None]*14,.12,1)
    elif op=="wetYL":
        base = transform("colorYL",a,None,None,50)
        depth=np.clip((t-z)*3,0,1)[...,None]
        return np.where((z<t)[...,None],np.array([.13,.66,.7],np.float32)*(1-depth)+depth*np.array([.02,.09,.23],np.float32),base)
    elif op=="paletteYL":
        # Order a deterministic sample by luminance before mapping height to colour.
        samples = b.reshape(-1,3)[::max(1,b.size//12288)]
        order = samples[np.argsort(samples @ np.array([.2126,.7152,.0722]))]
        palette = order[:len(order)//32*32].reshape(32,-1,3).mean(axis=1)
        return palette[(z**(.5+t)*31).astype(int)]
    elif op=="lutYL":
        palettes = [[[9,44,68],[24,107,95],[202,198,130],[249,238,201]],
                    [[54,26,31],[168,68,43],[221,139,79],[255,231,175]],
                    [[15,29,54],[62,108,152],[170,214,220],[255,255,255]]]
        colors = np.array(palettes[min(2,int(t*3))],np.float32)/255
        return np.stack([np.interp(z,[0,.27,.62,1],c) for c in colors.T],axis=2).astype(np.float32)
    elif op=="riverYL":
        flow=unit(drainage(a))
        result = a - span*.12*np.maximum(0,flow-(1-t)*.6)
    elif op=="sandYL":
        result=a.copy()
        for _ in range(1+int(t*20)):
            flux=np.maximum(0,result[:,:-1]-result[:,1:]*.96-a.min()*.04)*.18
            result[:,:-1]-=flux
            result[:,1:]+=flux
    elif op=="repeatYL":
        result=relax(a.copy(),int(t*20))
    elif op=="aoYL":
        blur=transform("smoothYL",a,None,None,node["amount"])
        return np.clip(1-(blur-a)*8/max(1,span),0,1)
    else:
        slope=transform("slopeYL",a,None,None,0)
        if op=="biomeYL":
            return np.clip(1-abs(z-t)*4,0,1)*(1-slope)
        if op=="debrisYL":
            return unit(np.maximum(0,relax(a.copy(),1+int(t*10))-a))
        base=transform("colorYL",a,None,None,50)
        factor=(slope if op=="slopeRock" else unit(drainage(a)))[...,None]
        return base+(np.array([.46,.39,.33],np.float32)-base)*factor*t
    return result if mask is None else a+(result-a)*mask
