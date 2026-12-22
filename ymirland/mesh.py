"""Terrain meshes in metres, east +X, elevation +Y, south +Z."""
import numpy as np

from .features import FeatureError


def parse_obj(text):
    vertices, faces = [], []
    try:
        for line in text.splitlines():
            words = line.partition("#")[0].split()
            if not words:
                continue
            if words[0]=="v":
                x,y,z = map(float,words[1:4])
                vertices.append((x,y,z))
            elif words[0]=="f":
                if not 4 <= len(words) <= 257:
                    raise ValueError
                polygon = []
                for word in words[1:]:
                    index = int(word.split("/",1)[0])
                    index = index-1 if index>0 else len(vertices)+index
                    if not 0 <= index < len(vertices):
                        raise ValueError
                    polygon.append(index)
                faces.extend((polygon[0],a,b) for a,b in zip(polygon[1:],polygon[2:]))
            if len(vertices)>100000 or len(faces)>120000:
                raise FeatureError("Reduce OBJ to 100000 vertices and 120000 triangles")
    except (ValueError,OverflowError):
        raise FeatureError("Invalid OBJ vertex or face") from None
    points = np.array(vertices,dtype=np.float64)
    if not faces or not np.isfinite(points).all() or np.abs(points).max()>1e7:
        raise FeatureError("Choose a finite OBJ mesh with faces")
    return points, np.asarray(faces)


def import_obj(node,size):
    points, faces = parse_obj(node.get("model",""))
    if node.get("up")=="Z":
        points = points[:,[0,2,1]]
        points[:,2] *= -1
    footprint = points[:,[0,2]]
    width = np.ptp(footprint,axis=0).max()
    if width<1e-9:
        raise FeatureError("OBJ has no horizontal extent")
    footprint = ((footprint-footprint.min(axis=0)-np.ptp(footprint,axis=0)/2)/width+.5)*(size-1)
    tri = footprint[faces]
    a,b,c = tri.transpose(1,0,2)
    cross = lambda p,q: p[...,0]*q[...,1]-p[...,1]*q[...,0]
    det = cross(b-a,c-a)
    lo = np.ceil(tri.min(axis=1)-1e-7).astype(int).clip(0,size-1)
    hi = np.floor(tri.max(axis=1)+1e-7).astype(int).clip(0,size-1)
    dims = hi-lo+1
    count = np.where(np.abs(det)>1e-12,dims[:,0]*dims[:,1],0)
    ends = count.cumsum()
    if ends[-1]>64000000:
        raise FeatureError("Too many overlapping OBJ faces. Reduce resolution")
    raster = np.full((size,size),-np.inf,dtype=np.float32)
    # Bounded batches of pixel candidates. Keep the highest face at each sample.
    for start in range(0,ends[-1],131072):
        k = np.arange(start,min(start+131072,ends[-1]))
        i = np.searchsorted(ends,k,side="right")
        offset = k-(ends[i]-count[i])
        x = lo[i,0]+offset%dims[i,0]
        z = lo[i,1]+offset//dims[i,0]
        d = np.stack((x,z),axis=1)-a[i]
        u = cross(d,c[i]-a[i])/det[i]
        v = cross(b[i]-a[i],d)/det[i]
        inside = (u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)
        heights = points[faces[i],1]
        height = heights[:,0]*(1-u-v)+heights[:,1]*u+heights[:,2]*v
        np.maximum.at(raster,(z[inside],x[inside]),height[inside])
    if not np.isfinite(raster).any():
        raise FeatureError("No visible OBJ surfaces. Check the up axis")
    raster[~np.isfinite(raster)] = min(0,points[:,1].min())
    return raster*node.get("metres",1.)


def deviation(field, rows, cols):
    """Absolute deviation at source samples using the same diagonal as the exported triangles."""
    def spans(axis):
        pos = np.arange(len(field))
        k = np.searchsorted(axis,pos,side="right").clip(1,len(axis)-1)
        left,right = axis[k-1],axis[k]
        return left,right,((pos-left)/(right-left)).astype(np.float32)
    x0,x1,u = spans(cols)
    y0,y1,v = (s[:,None] for s in spans(rows))
    # Both triangles share the interpolated weights on the anti-diagonal.
    corner = np.maximum(u+v-1,0)
    estimate = field[y0,x0]*np.maximum(1-u-v,0)+field[y1,x1]*corner
    estimate += field[y0,x1]*(u-corner)+field[y1,x0]*(v-corner)
    return np.abs(field-estimate)


def spatial_error(field,rows,cols,shift=None):
    vertical = deviation(field,rows,cols)
    if shift is None:
        return vertical
    return np.hypot(vertical,deviation(shift,rows,cols))


def adaptive(field,tolerance,limit=200,shift=None):
    """Refine at peaks of residual error. Connected strips avoid cracks and T-junctions."""
    rows = cols = np.array([0,len(field)-1])
    best = None
    # Re-evaluate after each cut on small tiles. On larger grids use bounded batches.
    batch = max(1,(len(field)//257)**2)
    for _ in range(2*limit):
        error = spatial_error(field,rows,cols,shift)
        peak = float(error.max())
        if best is None or peak<best[2]:
            best = rows,cols,peak
        if peak<=tolerance:
            break
        def refine(axis, residual):
            residual[axis] = 0
            indices = np.flatnonzero(residual>tolerance)
            room = min(batch,len(axis),limit-len(axis))
            return np.union1d(axis,indices[np.argsort(-residual[indices],kind="stable")[:room]])
        newrows,newcols = refine(rows,error.max(axis=1)),refine(cols,error.max(axis=0))
        if len(newrows)==len(rows) and len(newcols)==len(cols):
            break
        rows,cols = newrows,newcols
    if best[2]>tolerance:
        uniform = np.linspace(0,len(field)-1,min(limit,len(field)),dtype=int)
        baseline = float(spatial_error(field,uniform,uniform,shift).max())
        if baseline<best[2]:
            best = uniform,uniform,baseline
    return best


def write_dense_ply(stream,field,origin,pixel,shift,direction):
    """Write the full displaced grid in row order with the same UVs and faces as OBJ."""
    n = len(field)
    steps = n-1
    header = f"""ply
format binary_little_endian 1.0
comment YmirLand east up south metres
element vertex {n*n}
property float x
property float y
property float z
property float s
property float t
element face {2*steps*steps}
property list uchar int vertex_indices
end_header
"""
    stream.write(header.encode("ascii"))
    east,south = direction
    line = np.empty((n,5),dtype="<f4")
    cols = np.arange(n)
    line[:,3] = cols/steps
    for row in range(n):
        line[:,0] = origin[0]+cols*pixel+east*shift[row]
        line[:,1] = field[row]
        line[:,2] = origin[1]+row*pixel+south*shift[row]
        line[:,4] = 1-row/steps
        stream.write(line.tobytes())
    faces = np.empty((steps,2),dtype=[("count","u1"),("vertices","<i4",(3,))])
    faces["count"] = 3
    pattern = cols[:-1,None,None]+np.array([[0,n,1],[1,n,n+1]])
    for row in range(steps):
        faces["vertices"] = pattern+row*n
        stream.write(faces.tobytes())
