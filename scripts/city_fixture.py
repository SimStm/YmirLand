"""Offline provider substitutes for the desktop map and Unity smoke checks."""
import io
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ymirland import geography
from ymirland.cli import main


def vectors():
    def point(x,z):
        return dict(lon=-43.18+(x-.5)*.030,lat=-22.9485+(.5-z)*.028)
    items=[]
    def way(path,tags):
        items.append(dict(type="way",id=len(items)+1,tags=tags,geometry=[point(x,z) for x,z in path]))
    def rect(x,z,w,d,tags):
        way([(x,z),(x+w,z),(x+w,z+d),(x,z+d),(x,z)],tags)
    rect(.11,.11,.34,.34,dict(leisure="park"))
    way([(.03,.20),(.24,.31),(.30,.41),(.28,.61),(.31,.73),(.40,.82),(.45,.99)],dict(waterway="river"))
    for a in (.08,.47,.91):
        way([(a,.03),(a,.95)],dict(highway="primary",width="24"))
        way([(.03,a),(.97,a)],dict(highway="residential",width="17"))
    for j in range(8):
        for i in range(8):
            x,z=.12+i*.10,.12+j*.10
            if (i<4 and j<4) or i==2:
                items.append(dict(type="node",id=1000+j*8+i,tags=dict(natural="tree"),**point(x,z)))
            else:
                rect(x,z,.05,.043,{"building":"apartments","building:levels":str(2+(i+j)%8)})
    return dict(elements=items)


def offline(ctx,url,**kwargs):
    if "overpass" in url:
        return json.dumps(vectors()).encode()
    tile=io.BytesIO()
    Image.new("RGB",(256,256),(128,8,0) if "terrarium" in url else (34,49,60)).save(tile,format="PNG")
    return tile.getvalue()


if __name__=="__main__":
    geography.fetch=offline
    sys.exit(main())
