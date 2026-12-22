# Portable terrain library and background layer generation

YL-105 and YL-106 add a versioned collection in the app home, graph and terrain restoration in a single edit, JSON import and download and a cancellable layer helper for compositing. Library mutations check the revision and use the app lock plus atomic replacement. Avoid simultaneous writes from independent CLI processes.

Run `python -m pytest tests/test_library.py` and `node scripts/docs_screenshots.mjs --library` after building web. Two isolated homes and real CLI children cover portability, failed merges, cancellation, stale tickets, failure recovery and packaged graphs. The downloaded Jotunheim preset reproduced all 513 square height samples from the uncropped Houdini package. No native Houdini or second physical machine validation.
