# Run log
- Frozen: tag `test-freeze`, GitHub release 2026-12-26 09:24:59 UTC.
- Run: started 09:25:03 UTC, finished 11:09:52 UTC. One run, no crash, no code change. Output: `out/confirm_run_output.txt`.
- The slow part was downloading. To stay inside a two-hour process limit, the image files, the Cruachan meter file and a second copy of the schedule files were fetched at the same time by separate processes, using the same frozen scripts and arguments, and moved into place only when complete. The run then found the image and Cruachan files ready. No value was looked at. Zero images failed to download.
