# Lab 5 promotion

One image, built once and deployed to both environments by digest.

- Digest: `sha256:23c57cfe71dad3a6de63118a51bc1b90f384992f39495b27243b9b10a53fa6b2`
- Image: `ghcr.io/tbaraniuk/catshop@sha256:23c57cfe71dad3a6de63118a51bc1b90f384992f39495b27243b9b10a53fa6b2`
- Run: https://github.com/tbaraniuk/devops-labs/actions/runs/50340806046

| environment | deployment URL | deploy job |
|---|---|---|
| integration | https://grizik.tech/tbaraniuk/integration/ | https://github.com/tbaraniuk/devops-labs/actions/runs/50340806046/job/155293172393 |
| prod | https://grizik.tech/tbaraniuk/prod/ | https://github.com/tbaraniuk/devops-labs/actions/runs/50340806046/job/155293713012 |

`/version` returns the same digest in both environments. The `/ready` configuration hashes differ
(integration `b0d5f2432de571b8`, prod `b9fca4fd83eeb399`). `prod` waited for approval for about
2m46s before it started.
