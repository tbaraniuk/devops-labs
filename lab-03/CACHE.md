# Cache measurements

| Run                | Duration | `setup-deps` | Dependency cache | URL |
| ------------------ | -------- | ------------ | ---------------- | --- |
| Cold (empty cache) | 47 s     | 10 s         | `Cache not found for input keys: pip-Linux-lab-03-748c0e9c…` | https://github.com/tbaraniuk/devops-labs/actions/runs/49624695167 |
| Warm (cache hit)   | 51 s     | 9 s          | `Cache hit for: pip-Linux-lab-03-748c0e9c…`, 9 MB restored   | https://github.com/tbaraniuk/devops-labs/actions/runs/49625928448 |

**Saving:** about 1 s on installing dependencies (10 s → 9 s). The whole run was 4 s *slower*
when warm (47 s → 51 s), which is runner noise, not an effect of the cache.

## What the cache did, and why the saving is small

Both runs used the same key, because `lab-03/requirements*.txt` did not change between them.
The first run missed and saved the cache; the second hit it and restored `~/.cache/pip`, so the
dependency cache works. The saving is small because the app has only a few light dependencies
that install in seconds, so there is little for a cache to skip. The rest of the run is work no
cache touches: starting the runner, checkout, `setup-python`, logging in and running the tests.
Run-to-run variation between runners (a few seconds) is larger than the saving itself, so a
single pair of runs cannot show a reliable speed-up. A larger saving would need heavier
dependencies or a system-package layer.

## Key

`pip-${{ runner.os }}-<lab>-${{ hashFiles('<lab>/requirements*.txt') }}`, with the restore-key
`pip-${{ runner.os }}-<lab>-`. The hash covers only this lab's requirements files, so changing
another lab does not discard this cache.
