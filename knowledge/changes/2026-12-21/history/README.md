# Project history and build queue

Changed saves preserve the previous project document. Restore first edits in memory. Queue entries freeze build settings and source documents. Reports include elapsed time and either the failure stage and message or a node profile. Check tests/test_history.py and scripts/docs_screenshots.mjs --interaction for restore, undo, frozen inputs and middle cancellation. Project metadata and graph extensions survive JSON round trips. No automatic retention limit or background service.
