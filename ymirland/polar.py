"""Two-stage glacier accumulation and discrete rigid sea ice on a closed grid."""
import numpy as np

from .simulation import transport


def fracture(sheet, size, rng):
    """Split ice into connected pieces along jittered fracture lines."""
    y,x = np.indices(sheet.shape)
    zones = ((y + np.rint(1.6*np.sin(x*.39)) + rng.integers(size))//size * (len(y)+4)
             + (x + np.rint(1.6*np.sin(y*.41)) + rng.integers(size))//size)
    labels = np.zeros_like(sheet,dtype=np.int32)
    label = 0
    h,w = sheet.shape
    for row,col in zip(*np.nonzero(sheet>0)):
        if labels[row,col]:
            continue
        cells = [(int(row),int(col))]
        label += 1
        labels[row,col] = label
        zone = zones[row,col]
        for i,j in cells:
            for a,b in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
                if (0<=a<h and 0<=b<w and not labels[a,b] and sheet[a,b]>0 and zones[a,b]==zone):
                    cells.append((a,b))
                    labels[a,b] = label
    return labels,label


def advect(sheet, water, size, direction, distance, rng):
    """Move one axis and one cell at a time, reserving every occupied cell."""
    labels,count = fracture(sheet,size,rng)
    h,w = water.shape
    # Each floe retains its own current deviation and speed for the whole drift.
    angles = np.deg2rad(direction) + rng.uniform(-.38,.38,count)
    speed = rng.uniform(.5,1,count)
    velocity = np.stack([np.sin(angles),np.cos(angles)],axis=1)*speed[:,None]
    if not count or not distance:
        return sheet.copy(),labels
    rows,cols = np.nonzero(labels)
    ids = labels[rows,cols]
    values = sheet[rows,cols]
    offset = np.zeros_like(velocity,dtype=int)
    for tick in range(1,distance+1):
        target = np.rint(velocity*tick).astype(int)
        for axis in (0,1):
            step = (target[:,axis]-offset[:,axis])[ids-1]
            r,c = (rows+step,cols) if axis==0 else (rows,cols+step)
            blocked = (r<0)|(r>=h)|(c<0)|(c>=w)
            r,c = r.clip(0,h-1),c.clip(0,w-1)
            covered = labels[r,c]
            # Reserve the old footprints until every proposal has been checked.
            # Two pieces targeting the same empty cell both stop.
            conflicts = np.bincount(r*w+c,minlength=w*h)[r*w+c]>1
            blocked |= conflicts | ((covered!=0)&(covered!=ids)) | ~water[r,c]
            rejected = np.zeros(count+1,bool)
            rejected[ids[blocked]] = True
            move = ~rejected[ids]
            rows[move],cols[move] = r[move],c[move]
            labels.fill(0)
            labels[rows,cols] = ids
        offset = target
    result = np.zeros_like(sheet)
    result[rows,cols] = values
    return result,labels


def evolve(node,z,mask,seed):
    sea = node.get("sea",30)/100
    water = z<sea
    steps = node.get("iterations",12)
    source = np.maximum(z-node.get("snowline",45)/100,0)*(~water)*node["amount"]*.00035
    if mask is not None:
        source *= mask
    ice = np.zeros_like(z)
    sheet = np.zeros_like(z)
    bed = np.maximum(z,sea)
    for _ in range(steps):
        ice += source
        transport(bed+ice,ice,mobility=.21)
        np.maximum(ice,0,out=ice)
        sheet[water] += ice[water]
        ice[water] = 0

    # Sea ice nucleates independently of calving, with a shallow-water bias.
    rng = np.random.default_rng(seed)
    size = max(3,round(len(z)*(.017+.085*node.get("fragment",45)/100)))
    freeze = node.get("freeze",38)/100
    if freeze:
        depth = np.clip(1-(sea-z),.25,1)*water*.085
        if mask is not None:
            depth *= mask
        for _ in range(round(freeze*(len(z)/size)**2)):
            i,j = rng.integers(len(z),size=2)
            if not water[i,j]:
                continue
            radius = size*rng.uniform(.24,.64)
            region = np.s_[max(0,i-size):min(len(z),i+size+1),max(0,j-size):min(len(z),j+size+1)]
            y,x = np.ogrid[region]
            # Intersect irregular half planes to produce angular, tapered rafts.
            angle = rng.uniform(0,np.pi)
            u = (x-j)*np.cos(angle)+(y-i)*np.sin(angle)
            v = ((y-i)*np.cos(angle)-(x-j)*np.sin(angle))*rng.uniform(1,2.1)
            sides = rng.integers(4,9)
            normals = np.arange(sides)*(2*np.pi/sides)+rng.uniform(-.22,.22,sides)
            shape = np.maximum.reduce([(u*np.cos(a)+v*np.sin(a))/rng.uniform(.7,1.1) for a in normals])
            rim = rng.uniform(-.55,.55,shape.shape)
            sheet[region] += np.clip(1-(shape+rim)/radius,0,1)*depth[region]
    distance = round(len(z)*node.get("drift",50)/100*steps/100)
    floating,labels = advect(sheet,water,size,node.get("bearing",0),distance,rng)
    return ice,floating,labels


def polar(node,a,mask,seed):
    from .terrain import unit,resample,transform
    size = min(257,len(a))
    z = unit(a)
    sea = node.get("sea",30)/100
    water = z<sea
    ice,sheet,_ = evolve(node,resample(z,size),None if mask is None else resample(mask,size),seed)
    ice = resample(ice,len(a))*(~water)
    sheet = resample(sheet,len(a))*water
    coverage = np.clip(sheet*150,0,1)
    if node["op"]=="floesYL":
        return coverage
    if node["op"]=="glacierYL":
        span = float(np.ptp(a))
        return np.maximum(a,a.min()+span*sea)+span*(ice+.1*sheet)
    base = transform("colorYL",a,None,None,50)
    ocean = np.array([.025,.115,.19],np.float32)+np.clip(z/max(sea,.001),0,1)[...,None]*np.array(
        [.07,.27,.28],np.float32)
    base = np.where(water[...,None],ocean,base)
    opacity = np.maximum(coverage,np.clip(ice*40,0,1))[...,None]
    tint = np.array([.69,.88,.96],np.float32)+np.clip((ice+sheet)*12,0,1)[...,None]*np.array(
        [.27,.1,.04],np.float32)
    return base*(1-opacity)+tint*opacity
