"""A flat map of one region with nearly the same scale everywhere.

Web Mercator has one right scale, at one latitude: Japan drawn with it is 10% too large in the north and 7% too small in
the south. ``Local`` is the ellipsoidal stereographic projection centred on the region: it keeps the shape of small
things, as Mercator does, and its scale strays by the square of the distance to the centre (0.4% for Japan).

``Straight`` reads a mosaic of Mercator tiles on disk as if it were already drawn on that map. Nothing is written: each
part is worked out when it is read, always from the same steps, so a sample has one value whoever asks for it.
"""
from __future__ import annotations

import math

import numpy as np

from .mosaic import Reads

A = 6378137.0
E2 = 6.69437999014e-3  # WGS 84
E = math.sqrt(E2)
STEP = 32  # samples between two points whose place on the tiles is worked out exactly


class Local:
    """East and north metres from ``lat``, ``lon``, multiplied by ``k``. Works on numbers and on arrays."""

    def __init__(self, lat, lon, k=1.0):
        self.lat, self.lon, self.k = float(lat), float(lon), float(k)
        phi = math.radians(self.lat)
        chi = float(_conformal(phi))
        self.sin, self.cos = math.sin(chi), math.cos(chi)
        self.radius = A*math.cos(phi)/math.sqrt(1-E2*math.sin(phi)**2)/math.cos(chi)

    def forward(self, lat, lon):
        chi, away = _conformal(np.radians(lat)), np.radians(np.asarray(lon)-self.lon)
        s, c, ca = np.sin(chi), np.cos(chi), np.cos(away)
        size = 2*self.radius*self.k/(1+self.sin*s+self.cos*c*ca)
        return size*c*np.sin(away), size*(self.cos*s-self.sin*c*ca)

    def point(self, lat, lon):
        """``forward`` of one point, without the cost of arrays: a country has millions of them."""
        phi, away = math.radians(lat), math.radians(lon-self.lon)
        es = E*math.sin(phi)
        t = math.tan(math.pi/4+phi/2)*((1-es)/(1+es))**(E/2)
        s, c = (t*t-1)/(t*t+1), 2*t/(t*t+1)
        ca = math.cos(away)
        size = 2*self.radius*self.k/(1+self.sin*s+self.cos*c*ca)
        return size*c*math.sin(away), size*(self.cos*s-self.sin*c*ca)

    def inverse(self, east, north):
        """Latitudes and longitudes. The longitudes go on past 180 instead of jumping to the other side."""
        x, y = np.asarray(east, np.float64), np.asarray(north, np.float64)
        rho = np.hypot(x, y)
        angle = 2*np.arctan2(rho, 2*self.radius*self.k)
        s, c = np.sin(angle), np.cos(angle)
        safe = np.where(rho == 0, 1, rho)
        chi = np.arcsin(np.clip(c*self.sin+np.where(rho == 0, 0, y*s*self.cos/safe), -1, 1))
        lon = self.lon+np.degrees(np.arctan2(x*s, safe*self.cos*c-y*self.sin*s))
        phi, t = chi, np.tan(np.pi/4+chi/2)
        for _ in range(6):
            es = E*np.sin(phi)
            phi = 2*np.arctan(t*((1+es)/(1-es))**(E/2))-np.pi/2
        return np.degrees(phi), lon

    def scale(self, lat, lon):
        """Metres on this map for each real metre there."""
        phi = np.radians(lat)
        chi = _conformal(phi)
        across = np.cos(np.radians(np.asarray(lon)-self.lon))
        size = 2*self.radius*self.k/(1+self.sin*np.sin(chi)+self.cos*np.cos(chi)*across)
        return size*np.cos(chi)*np.sqrt(1-E2*np.sin(phi)**2)/(A*np.cos(phi))

    def text(self):
        return f"+proj=stere +lat_0={self.lat:.9g} +lon_0={self.lon:.9g} +k_0={self.k:.9g} +ellps=WGS84 +units=m"


def _conformal(phi):
    es = E*np.sin(phi)
    return 2*np.arctan(np.tan(np.pi/4+phi/2)*((1-es)/(1+es))**(E/2))-np.pi/2


def border(south, west, north, east, count=65):
    """Points around a box of degrees."""
    a, b = np.linspace(south, north, count), np.linspace(west, east, count)
    return (np.concatenate([a, a, np.full(count, south), np.full(count, north)]),
            np.concatenate([np.full(count, west), np.full(count, east), b, b]))


def fit(south, west, north, east):
    """``(map, west edge, north edge, side)`` in metres: the square around the box, with its scale error shared between
    the middle (a little small) and the far corners (a little large). And the largest error, in percent."""
    lats, lons = border(south, west, north, east)
    middle = Local((south+north)/2, (west+east)/2)
    most = float(middle.scale(lats, lons).max())
    drawn = Local(middle.lat, middle.lon, 2/(1+most))
    x, y = drawn.forward(lats, lons)
    side = float(max(np.ptp(x), np.ptp(y)))
    return (drawn, float(x.min()+x.max()-side)/2, float(y.min()+y.max()+side)/2, side, round(100*(1-drawn.k), 2))


def pixels(lat, lon, zoom):
    """Place on the Web Mercator picture of the world at ``zoom``, in pixels of 256 a tile."""
    whole = 256*2**zoom
    return (lon+180)/360*whole, (1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)*whole/2


def frame(drawn, west, north, side_m, side, zoom, piece):
    """The tiles that the square needs, starting at a multiple of ``piece``, so that a piece never lies across the
    180th meridian."""
    edge = np.linspace(0, side_m, 129)
    x = np.concatenate([west+edge, west+edge, np.full(129, west), np.full(129, west+side_m)])
    y = np.concatenate([np.full(129, north), np.full(129, north-side_m), north-edge, north-edge])
    lat, lon = drawn.inverse(x, y)
    if not (lat.min() > -85 and lat.max() < 85) or lon.max()-lon.min() > 180:
        raise ValueError("This area comes too close to a pole.")
    px, py = pixels(lat, lon, zoom)
    left, top = (math.floor((v.min()-3)/256/piece)*piece for v in (px, py))
    top = max(0, top)
    width = math.ceil((px.max()+3)/256)-left
    height = min(2**zoom, math.ceil((py.max()+3)/256))-top
    return {"zoom": zoom, "left": left, "top": top, "width": width, "height": height, "x": 0, "y": 0, "side": side}


class Straight(Reads):
    """``source`` (rows, columns[, colours]), a mosaic of Mercator tiles, seen as the square of a ``Local`` map."""

    def __init__(self, source, drawn, west, north, side_m, side, frame, detail=1):
        self.source, self.detail = source, detail
        self.side = side*detail
        self.start((self.side, self.side, *source.shape[2:]), source.dtype)
        knots = np.arange(0, self.side+STEP, STEP, dtype=np.float64)
        unit = side_m/self.side
        self.x, self.y = np.empty((2, len(knots), len(knots)))
        for start in range(0, len(knots), 64):
            lat, lon = drawn.inverse(west+(knots+.5)*unit, (north-(knots[start:start+64]+.5)*unit)[:, None])
            x, y = pixels(lat, lon, frame["zoom"])
            self.x[start:start+64] = (x-frame["left"]*256)*detail-.5
            self.y[start:start+64] = (y-frame["top"]*256)*detail-.5

    def block(self, r0, r1, c0, c1):
        """Samples of up to a few thousand a side. Sums and products only, from fixed points: the same sample comes out
        the same in every block."""
        return self.some(np.arange(r0, r1), np.arange(c0, c1))

    def some(self, rows, cols):
        j, i = rows//STEP, cols//STEP
        v, u = (rows % STEP/STEP)[:, None], cols % STEP/STEP

        def place(grid):
            part = grid[j[0]:j[-1]+2, i[0]:i[-1]+2]
            a, b = j-j[0], i-i[0]
            along = part[:, b]*(1-u)+part[:, b+1]*u
            return along[a]*(1-v)+along[a+1]*v
        x = place(self.x).clip(0, self.source.shape[1]-1.001)
        y = place(self.y).clip(0, self.source.shape[0]-1.001)
        x0, y0 = x.astype(np.int64), y.astype(np.int64)
        left, top = int(x0.min()), int(y0.min())
        window = np.array(self.source[top:int(y0.max())+2, left:int(x0.max())+2])
        wide = window.shape[1]
        fx, fy = (x-x0).astype(np.float32), (y-y0).astype(np.float32)
        at = (y0-top)*wide+(x0-left)
        flat = window.reshape(-1, *window.shape[2:])
        if window.ndim == 3:
            fx, fy = fx[..., None], fy[..., None]
        upper = flat[at]*(1-fx)+flat[at+1]*fx
        lower = flat[at+wide]*(1-fx)+flat[at+wide+1]*fx
        out = upper*(1-fy)+lower*fy
        return np.rint(out).astype(np.uint8) if self.dtype == np.uint8 else out.astype(self.dtype)
