"""The app with an OpenStreetMap (Overpass and API) that never answers, to see (and photograph) the switch to the next source."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ymirland import geography
from ymirland.cli import main

fetch = geography.fetch


def busy(ctx, url, **kwargs):
    if "overpass" in url or "/api/0.6/" in url:
        raise OSError("HTTP 504")
    return fetch(ctx, url, **kwargs)


if __name__ == "__main__":
    geography.fetch = busy
    sys.exit(main())
