# Cache measurements

| Run                | Duration | URL |
| ------------------ | -------- | --- |
| Cold (empty cache) | 47 s     | https://github.com/tbaraniuk/devops-labs/actions/runs/49624695167 |
| Warm (cache hit)   | 51 s     | https://github.com/tbaraniuk/devops-labs/actions/runs/49625928448 |

**Saving:** about 1 s on installing dependencies (10 s → 9 s). The whole run was not faster
(runner noise).

The cache works (miss in the cold run, hit in the warm one), but the app has only a few light
dependencies, so there is little to save.
