import math
import json

import numpy as np
import pytest

from ymirland.city import derive, length, road, speed

ZOOM=14
ORIGIN=256*2**(ZOOM-1)
UNIT=156543.03392/2**ZOOM


def point(x,z):
    return dict(lon=x/ORIGIN*180,lat=math.degrees(math.atan(math.sinh(-z/ORIGIN*math.pi))))


def way(i,points,**tags):
    return dict(type="way",id=i,tags=tags,geometry=[point(*p) for p in points])


def sample(*items, spacing=0):
    meta=dict(zoom=ZOOM,pixel_origin=[ORIGIN,ORIGIN],requested_bbox_4326=[-.01,0,.01,.01],
              credits=["","","Mapzen Terrain Tiles via AWS"])
    return derive(dict(elements=list(items)),meta,np.arange(80,dtype=float).reshape(8,10)-42,spacing)


def test_frame_and_clipping():
    street=way(1,[(-1,.5),(3.5,.5),(11,.5)],highway="residential",lanes="2",bridge="yes",layer="1")
    tree=dict(type="node",id=2,tags=dict(natural="tree",species="Quercus"),**point(3.5,2.5))
    city=sample(street,tree)
    assert city["frame"]["width_m"]==pytest.approx(10*UNIT,abs=.001)
    assert city["frame"]["depth_m"]==pytest.approx(8*UNIT,abs=.001)
    assert city["frame"]["datum_m"]==-42
    road=city["roads"][0]
    assert road["width"]==6.5 and road["bridge"] and road["layer"]==1
    assert road["xyz"]==pytest.approx([0,0,.5*UNIT,3.5*UNIT,3,.5*UNIT,10*UNIT,9,.5*UNIT],abs=.001)
    assert city["vegetation"]["instances"][0]["y"]==23
    assert json.dumps(city)==json.dumps(sample(tree,street))
    assert length("30 ft")==9.144


def test_parts_and_courtyard():
    shell=way(1,[(1,1),(9,1),(9,7),(1,7),(1,1)],building="yes")
    part=way(2,[(2,2),(3,2),(3,3),(2,3),(2,2)],**{"building:part":"yes","building:levels":"4",
            "min_height":"3 m","roof:height":"1.5"})
    buildings=sample(shell,part)["buildings"]
    assert not buildings[0]["render"] and buildings[1]["parent"]==buildings[0]["id"]
    assert buildings[1]["height"]==13.5 and buildings[1]["min_height"]==3
    members=[dict(type="way",role=role,ref=i,geometry=[point(*p) for p in path])
             for i,role,path in [(1,"outer",[(1,1),(9,1),(9,7)]),(3,"outer",[(1,1),(1,7),(9,7)]),
                                  (4,"inner",[(2,2),(4,2),(4,4),(2,4),(2,2)])]]
    relation=dict(type="relation",id=5,tags={"building":"school","height":"24"},members=members)
    city=sample(shell,relation)
    assert len(city["buildings"])==1
    obj=city["buildings"][0]
    assert obj["height"]==24 and obj["height_source"]=="height"
    assert [r["hole"] for r in obj["rings"]]==[False,True]
    assert obj["base_y"]==5.5
    vertices=np.array(obj["roof_xz"]).reshape(-1,3,2)
    area=sum(abs(np.linalg.det(t[1:]-t[0]))/2 for t in vertices)
    assert area==pytest.approx((8*6-2*2)*UNIT**2,rel=1e-4)


def test_water_land_and_bad_geometry():
    area=[(0,0),(3,0),(3,5),(0,5),(0,0)]
    city=sample(way(1,area,landuse="forest"),way(2,area,natural="water"),
                way(3,area[:2],waterway="stream"),way(4,area[:3],building="yes"))
    assert city["skipped"]==1 and len(city["water"])==2 and len(city["landuse"])==1
    assert not city["buildings"] and city["attribution"][0]["license"]=="ODbL-1.0"
    texts=[c["text"] for c in city["attribution"]]
    assert len(set(texts))==len(texts) and sum("OpenStreetMap" in t for t in texts)==1


@pytest.mark.parametrize("axis,side",[(0,1),(0,9),(1,1),(1,7)])
def test_entry_faces_surface_street(axis,side):
    house=way(1,[(3,3),(7,3),(7,5),(3,5),(3,3)],building="house")
    line=[(side,0),(side,8)] if axis==0 else [(0,side),(10,side)]
    street=way(2,line,highway="residential")
    bridge=way(3,[(2.9,0),(2.9,8)],highway="primary",bridge="yes")
    obj=sample(house,street,bridge)["buildings"][0]
    assert obj["entrance_road"]=="osm:way/2"
    ring=np.array(obj["rings"][0]["xz"]).reshape(-1,2)
    i=obj["entrance_edge"]
    expected=(min if side==1 else max)(ring[:,axis])
    assert ring[i,axis]==ring[i-1,axis]==expected
    alone=sample(house,bridge)["buildings"][0]
    assert alone["entrance_road"]==""


def test_forest_spacing():
    box=[(0,0),(10,0),(10,8),(0,8),(0,0)]
    wood=way(1,box,natural="wood")
    assert not sample(wood)["vegetation"]["instances"]
    assert not sample(way(2,box,leisure="park"),spacing=8)["vegetation"]["instances"]
    plants=sample(wood,spacing=8)["vegetation"]
    assert plants==sample(wood,way(3,box,landuse="forest"),spacing=8)["vegetation"]
    assert plants["generated"]>40
    a=plants["instances"][0]
    tree=dict(type="node",id=9,tags=dict(natural="tree"),**point(a["x"]/UNIT,a["z"]/UNIT))
    street=way(4,[(5,0),(5,8)],highway="residential",width="10")
    river=way(5,[(0,4),(10,4)],waterway="river")
    house=way(6,[(0,0),(3,0),(3,3),(0,3),(0,0)],building="yes")
    result=sample(wood,street,river,house,tree,spacing=8)["vegetation"]
    assert 0<result["generated"]<plants["generated"]
    assert result["instances"][0]["height"]==7
    for p in result["instances"][1:]:
        assert p["id"]!=a["id"] and 6<=p["height"]<=12
        assert abs(p["x"]-5*UNIT)>=8 and abs(p["z"]-4*UNIT)>=5
        assert max(p["x"],p["z"])>3*UNIT


def test_forest_holes_and_budget():
    from ymirland.city import populate
    forest=dict(kind="forest",rings=[dict(xz=[0,0,600,0,600,600,0,600]),
                                  dict(xz=[100,100,500,100,500,500,100,500])])
    points,limited=populate([forest],[],[],[],[],lambda x,z:42,8)
    assert limited and len(points)==500
    assert all(p["y"]==42 and max(abs(p["x"]-300),abs(p["z"]-300))>=202 for p in points)


def test_leaf_classes_rows_and_mixed_woods():
    from ymirland.city import leaf_class
    assert leaf_class({"genus": "Pinus"}) == "needleleaved"
    assert leaf_class({"species": "Picea abies"}) == "needleleaved"
    assert leaf_class({"species": "Syagrus romanzoffiana"}) == "palm"
    assert leaf_class({"genus": "Quercus"}) == "broadleaved"
    assert leaf_class({"leaf_type": "needleleaved"}) == "needleleaved"
    assert leaf_class({}) == "unknown" and leaf_class({}, "broadleaved") == "broadleaved"
    row = way(7, [(1, 1), (9, 1)], natural="tree_row", genus="Tilia")
    pine = dict(type="node", id=8, tags=dict(natural="tree", genus="Pinus"), **point(5, 6))
    city = sample(row, pine)
    plants = city["vegetation"]["instances"]
    lined = [p for p in plants if p["id"].startswith("osm:way/7")]
    assert len(lined) == int(8 * UNIT // 8) + 1 and all(p["leaf"] == "broadleaved" for p in lined)
    gaps = [b["x"] - a["x"] for a, b in zip(lined, lined[1:])]
    assert gaps and all(abs(g - 8) < .01 for g in gaps)
    assert next(p for p in plants if p["id"] == "osm:node/8")["leaf"] == "needleleaved"
    assert city["vegetation"]["leaves"] == {"broadleaved": len(lined), "needleleaved": 1}
    box = [(0, 0), (10, 0), (10, 8), (0, 8), (0, 0)]
    mixed = sample(way(1, box, natural="wood", leaf_type="mixed"), spacing=8)["vegetation"]
    assert set(mixed["leaves"]) == {"broadleaved", "needleleaved"}
    assert all(10 <= p["height"] <= 18 for p in mixed["instances"] if p["leaf"] == "needleleaved")
    conifers = sample(way(1, box, natural="wood", leaf_type="needleleaved"), spacing=8)["vegetation"]
    assert set(conifers["leaves"]) == {"needleleaved"}
    assert city["landuse"] == [] and sample(way(1, box, natural="wood", leaf_type="mixed"))["landuse"][0]["leaf_type"] == "mixed"


def test_roof_frame_for_near_rectangles():
    from ymirland.city import roof_frame
    import shapely as sh
    notch = sh.Polygon([(0, 0), (12, 0), (12, 8), (7, 8), (7, 7.2), (5, 7.2), (5, 8), (0, 8)])
    frame = roof_frame(notch, "gabled")
    assert frame and sorted(zip(frame[::2], frame[1::2])) == [(0, 0), (0, 8), (12, 0), (12, 8)]
    ell = sh.Polygon([(0, 0), (12, 0), (12, 4), (4, 4), (4, 10), (0, 10)])
    assert roof_frame(ell, "gabled") is None
    assert roof_frame(notch, "flat") is None
    assert roof_frame(sh.Polygon([(0, 0), (12, 0), (12, 2), (0, 2)]), "hipped") is None
    yard = sh.Polygon([(0, 0), (12, 0), (12, 8), (0, 8)], [[(4, 3), (8, 3), (8, 5), (4, 5)]])
    assert roof_frame(yard, "gabled") is None
    # Through derive: a notched gabled house gets the frame in metres; one crossing the frame edge keeps it flat.
    house = way(1, [(1, 1), (3, 1), (3, 2.6), (2.2, 2.6), (2.2, 2.5), (1.8, 2.5), (1.8, 2.6), (1, 2.6), (1, 1)],
                building="house", **{"roof:shape": "gabled"})
    city = sample(house)
    b = city["buildings"][0]
    xs, zs = b["roof_frame"][::2], b["roof_frame"][1::2]
    assert max(xs) - min(xs) == pytest.approx(2 * UNIT, abs=.01) and max(zs) - min(zs) == pytest.approx(1.6 * UNIT, abs=.01)
    tilted = way(2, [(9, 3), (10.6, 4), (9.6, 5.6), (8, 4.6), (9, 3)], building="yes", **{"roof:shape": "hipped"})
    assert "roof_frame" not in sample(tilted)["buildings"][0]


def test_orthogonal_footprints_split_into_roof_rectangles():
    from ymirland.city import roof_frames
    import shapely as sh
    import shapely.affinity
    tee = sh.Polygon([(0, 0), (15, 0), (15, 5), (10, 5), (10, 12), (5, 12), (5, 5), (0, 5)])
    for angle in (0, 30, 77, 135):
        shape = sh.affinity.rotate(tee, angle)
        frames = roof_frames(shape, "hipped")
        assert len(frames) == 3
        union = sh.union_all([sh.Polygon(list(zip(f[::2], f[1::2]))) for f in frames])
        assert union.symmetric_difference(shape).area < .1
    ell = sh.Polygon([(0, 0), (12, 0), (12, 4), (4, 4), (4, 10), (0, 10)])
    assert len(roof_frames(ell, "gabled")) == 2
    assert roof_frames(ell, "flat") == []
    assert roof_frames(sh.Polygon([(0, 0), (10, 0), (5, 8)]), "gabled") == []  # not orthogonal
    thin = sh.Polygon([(0, 0), (12, 0), (12, 2), (2, 2), (2, 10), (0, 10)])
    assert roof_frames(thin, "gabled") == []  # wings under 3 m
    comb = sh.Polygon([(0, 0), (30, 0), (30, 8)] + [p for k in range(5, -1, -1) for p in
                       ((5*k+4, 8), (5*k+4, 4), (5*k, 4), (5*k, 8))][:-1] + [(0, 8)])
    assert roof_frames(comb, "gabled") == []  # more than four pieces
    house = way(1, [(1, 1), (3, 1), (3, 1.8), (1.8, 1.8), (1.8, 2.6), (1, 2.6), (1, 1)], building="house",
                **{"roof:shape": "gabled"})
    b = sample(house)["buildings"][0]
    assert "roof_frame" not in b and len(b["roof_frames"]) == 2 and all(len(f["xz"]) == 8 for f in b["roof_frames"])


def test_roof_wings_run_into_the_main_roof():
    from ymirland.city import valleys, roof_frames, HIP
    import shapely as sh
    main, wing = [0, 0, 10, 30], [10, 11, 25, 19]   # main ridge along z, wing joins its long side
    assert valleys([main, wing], "gabled")[1] == [5, 11, 25, 19]   # gabled: to the main ridge
    assert valleys([main, wing], "hipped")[1] == [0, 11, 25, 19]   # long hipped wing: across, hip under the far slope
    short = [10, 11, 13.5, 15]
    grown = valleys([main, short], "hipped")[1]
    ridge_end = grown[0] + HIP*(grown[2]-grown[0])
    assert abs(ridge_end-5) < 1e-6   # short hipped wing: its ridge ends on the main ridge
    assert valleys([main, wing], "skillion") == [main, wing]
    across = [0, 0, 30, 10]   # main ridge along x, across the joint: wing left alone
    assert valleys([across, [30, 2, 40, 8]], "gabled")[1] == [30, 2, 40, 8]
    tee = sh.Polygon([(0, 0), (30, 0), (30, 10), (19, 10), (19, 25), (11, 25), (11, 10), (0, 10)])
    frames = roof_frames(tee, "hipped")
    pieces = [sh.Polygon(list(zip(f[::2], f[1::2]))) for f in frames]
    assert sum(p.area for p in pieces) > tee.area + 1   # the wing now overlaps the main piece
    assert sh.union_all(pieces).symmetric_difference(tee).area < .1   # and never leaves the footprint



def test_untagged_heights_follow_the_footprint():
    from ymirland.city import building
    assert building({"building": "yes"}, 80)["height"] == 3 and building({"building": "yes"}, 80)["height_source"] == "footprint"
    assert building({"building": "yes"}, 900)["height"] == 9
    assert building({"building": "yes"}, 5000)["height"] == 12
    assert building({"building": "house"}, 900)["height"] == 6          # houses stop at two floors
    assert building({"building": "apartments"}, 80)["height"] == 12     # typed uses keep their defaults
    assert building({"building": "yes", "building:levels": "5"}, 80)["height"] == 15
    assert building({"building": "yes"})["height"] == 9                 # no footprint: old default


def test_untagged_small_roofs_keep_a_frame():
    ring=[(1, 1), (4, 1), (4, 3), (1, 3), (1, 1)]
    plain=sample(way(1,ring,building="yes"))["buildings"][0]
    flat=sample(way(1,ring,building="yes",**{"roof:shape":"flat"}))["buildings"][0]
    assert plain["roof_shape"]=="flat" and plain["roof_source"]=="none" and flat["roof_source"]=="tag"
    assert not flat.get("roof_frame")
    area=(3*UNIT)*(2*UNIT)
    assert bool(plain.get("roof_frame")) == (area<=250)


def test_default_road_widths():
    width=lambda kind: road({"highway":kind})["width"]
    assert width("via_ferrata")<=width("path")<width("steps")<width("track")<width("service")
    assert width("residential")<width("tertiary")<width("secondary")<width("primary")<width("trunk")<width("motorway")
    assert road({"highway":"steps","width":"4"})["width"]==4


def test_guessed_widths_respect_buildings():
    f=lambda x0,z0,x1,z1:[(x0,z0),(x1,z0),(x1,z1),(x0,z1),(x0,z0)]
    m=lambda *p:[(x/UNIT,z/UNIT) for x,z in p]
    wall=way(1,m(*f(20,10,30,17.5)),building="yes")
    get=lambda points,**t:next(r for r in sample(wall,way(2,m(*points),highway="residential",**t))["roads"])
    along=[(5,20),(60,20)]   # 2.5 m from the wall, guessed 6 m wide
    fitted=get(along)
    assert (fitted["width"],fitted["width_source"])==(4,"buildings")
    assert get([(5,19),(60,19)])["width"]==pytest.approx(3.9)   # the map is too tight: not below 65 %
    assert get(along,width="6")["width"]==6 and get(along,bridge="yes")["width"]==6
    assert get([(25,40),(25,18)])["width"]==6   # ends at the door
    assert get([(5,25),(60,25)])["width_source"]=="class"


def test_road_traffic_attributes():
    get=lambda **t: road({"highway":"secondary",**{k.replace("__",":"):v for k,v in t.items()}})
    two=get(lanes="4",maxspeed="50",name="Rua A",ref="SP-1")
    assert (two["oneway"],two["lanes"],two["lanes_forward"],two["lanes_backward"],two["maxspeed_kmh"])==(0,4,2,2,50)
    assert two["name"]=="Rua A" and two["ref"]=="SP-1"
    odd=get(lanes="3")  # which side has two is not known
    assert (odd["lanes"],odd["lanes_forward"],odd["lanes_backward"])==(3,0,0)
    split=get(lanes="3",lanes__forward="2")
    assert (split["lanes_forward"],split["lanes_backward"])==(2,1)
    back=get(oneway="-1",lanes="2")
    assert (back["oneway"],back["lanes_forward"],back["lanes_backward"])==(-1,0,2)
    assert get(junction="roundabout")["oneway"]==1 and get(junction="roundabout")["roundabout"]
    assert road({"highway":"motorway"})["oneway"]==1 and road({"highway":"motorway","oneway":"no"})["oneway"]==0
    assert get()["lanes"]==0 and get()["maxspeed_kmh"]==0
    assert get(lanes="2;3")["lanes"]==0
    assert speed("30 mph")==48.3 and speed("BR:urban")==0 and speed("none")==0


def test_stations_platforms_and_unbuilt_roads_are_not_roads():
    ring=[(1, 1), (4, 1), (4, 3), (1, 3), (1, 1)]; line=[(1, 5), (6, 5)]
    city=sample(way(1,ring,highway="bus_stop",building="yes"),way(2,line,highway="platform"),way(3,line,highway="corridor"),
                way(4,line,highway="construction"),way(5,ring,highway="services"),way(6,line,highway="residential"),
                way(7,line,highway="footway"),way(8,line,highway="platform",waterway="canal"))
    assert [r["id"] for r in city["roads"]]==["osm:way/6","osm:way/7"]
    assert [b["id"] for b in city["buildings"]]==["osm:way/1"]   # a tube station that is a building stays one
    assert [w["id"] for w in city["water"]]==["osm:way/8"]


def test_road_points():
    node=lambda i,x,**t: dict(type="node",id=i,tags=t,**point(x,2.5))
    city=sample(node(1,2,highway="traffic_signals",direction="forward"),node(2,3,highway="crossing",crossing="traffic_signals"),
                node(3,4,highway="crossing"),node(4,40,highway="stop"),node(5,5,highway="street_lamp"))
    assert [(p["id"],p["kind"],p["signals"],p["direction"]) for p in city["road_points"]]==[
        ("osm:node/1","traffic_signals",True,"forward"),("osm:node/2","crossing",True,""),("osm:node/3","crossing",False,"")]
    assert city["road_points"][0]["x"]==pytest.approx(2*UNIT,abs=.001)


def test_roof_colours_from_an_aerial_photo():
    from PIL import Image
    from ymirland.city import roof_photos
    ring=lambda *p,hole=False: dict(hole=hole,xz=[float(c) for c in p])
    roof=dict(render=True,roof_color="",rings=[ring(10,10,30,10,30,30,10,30),ring(16,16,16,24,24,24,24,16,hole=True)])
    tagged=dict(roof,roof_color="red")
    shed=dict(render=True,roof_color="",rings=[ring(50,50,51,50,51,51,50,51)])
    photo=Image.new("RGB",(200,200),(0,255,0))
    photo.paste((180,90,60),(20,20,60,60))     # the roof, 2 pixels per metre
    photo.paste((0,0,0),(32,32,48,48))         # its courtyard
    roof_photos([roof,tagged,shed],photo,100,100)
    assert roof["roof_photo"]=="#b45a3c"
    assert "roof_photo" not in tagged and "roof_photo" not in shed


def test_roof_colours_ignore_shade_and_trees():
    from PIL import Image
    from ymirland.city import roof_photos
    square=lambda x: dict(render=True,roof_color="",rings=[dict(hole=False,xz=[x,10.,x+20,10.,x+20,30.,x,30.])])
    half,dark,covered=square(10.),square(40.),square(70.)
    photo=Image.new("RGB",(200,200),(150,150,150))
    photo.paste((180,90,60),(20,20,60,60))
    photo.paste((25,26,30),(20,20,48,60))      # a tower's shadow over 70% of the roof
    photo.paste((25,26,30),(80,20,120,60))     # another roof wholly in it
    photo.paste((70,95,50),(140,20,180,60))    # and one under a tree
    roof_photos([half,dark,covered],photo,100,100)
    assert half["roof_photo"]=="#b45a3c"
    assert "roof_photo" not in dark and "roof_photo" not in covered
