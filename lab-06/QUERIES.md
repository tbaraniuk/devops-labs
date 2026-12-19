# Lab 6 queries

Run at https://grizik.tech/obs/vmui/ against the stack the lab-05 pipeline deployed from `lab-06-pr`
(run 50402150758, the same digest in integration and prod).
Every query is summed over `copy`, because each copy counts in its own memory.

Traffic I sent: 09:24–09:34 UTC on 19 December, from my laptop through the public URLs. Each
environment got about 465 `/cats`, 233 `/visits`, 233 `/whoami` and 23 requests to a path that does
not exist. Prod alone also got 46 `/boom`, one every fifth round, so the two environments differ in
exactly one thing. The two copies split the load evenly (0.84 / 0.83 req/s in integration,
0.87 / 0.87 in prod).

## 1. Error rate by environment

```promql
sum by (env) (rate(app_errors_total{student="tbaraniuk"}[5m]))
  / sum by (env) (rate(app_requests_total{student="tbaraniuk"}[5m]))
```

Answer, at 2026-12-19 09:34:18 UTC:

```
integration  (no series)
prod         0.0461
```

Reading: prod is 4.6% errors, which is the 46 `/boom` against about 1000 requests. Integration
returns no series at all, and that is an absence, not a zero: `app_errors_total{route}` is created on
the first 5xx a process serves, and no integration copy served one, so there is no numerator to
divide.
The 23 requests to a missing path in each environment came back `404` and did not move the error
counter, so the catch-all handler is not turning guessed URLs into errors.

## 2. p95 latency by environment

```promql
histogram_quantile(0.95,
  sum by (le, env) (rate(app_request_seconds_bucket{student="tbaraniuk"}[5m])))
```

Answer, at 2026-12-19 09:34:18 UTC:

```
integration  0.0235 s
prod         0.0236 s
```

Reading: well above the smallest bucket (0.001). About 76% of requests finish under 1 ms, and almost
everything else lands between 10 ms and 25 ms, so the 95th request falls inside the 0.01–0.025
bucket and `histogram_quantile` interpolates linearly inside it. The 0.1 ms difference between
environments is that interpolation, not a real difference: both have the same shape, the same
buckets and the same traffic. By route the slow end is `/visits` alone (p95 0.047 s integration,
0.064 s prod), because it writes to the environment's store on every call; `/cats`, `/whoami`, `/boom` and `unmatched` all
sit under 1 ms. The mean is 0.0051 s in both, which is why the average hides that one route in
four is about fifty times slower than the rest.

## 3. My own question

Which status codes does each environment actually serve?

```promql
sum by (env, status) (rate(app_requests_total{student="tbaraniuk"}[5m]))
```

Answer, at 2026-12-19 09:34:18 UTC:

```
integration  200  1.623 req/s
integration  404  0.043 req/s
prod         200  1.617 req/s
prod         404  0.040 req/s
prod         500  0.080 req/s
```

Reading: the two environments agree on `200` and `404` and differ only in `500`, which only prod
serves. That is the same fact as query 1 seen from the other side, and it is the useful one when the
error rate is absent: this query shows integration serving traffic with no 5xx, where query 1 shows
nothing. It also shows `404` as its own status, counted as a request and not as an error.
