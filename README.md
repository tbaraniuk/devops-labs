# devops-labs: catshop from a laptop to two environments

My repository for the KSE CI/CD course. Each lab lives in its own folder and arrives through its own
pull request. The course's own instructions are kept unchanged below, under
[The course handout](#the-course-handout).

## What runs today

```
push / Run workflow ──> build ──> resolve ──> edge ──> integration ──> prod
                       (GHCR)   (one digest)  (front door)   (apply + /ready)   (human approval, apply + /ready)
```

- **Workflow:** `.github/workflows/lab-05.yml` (`lab 5`). It builds `lab-05/app` once and pushes it
  to `ghcr.io/tbaraniuk/catshop:sha-<commit>`. `resolve` turns that tag into a digest, and every
  deploy job gets the `@sha256:` reference, never the tag, so integration and prod run the same bytes.
  A pull request only builds and plans; `prod` does not run on pull requests at all.
- **Terraform:** three roots, three states. `lab-05/edge` owns the only published port
  (`127.0.0.1:<port>`) and the `edge-net` network. `lab-05/envs/integration` and `lab-05/envs/prod`
  both call `lab-05/modules/stack`: a network, Postgres with its volume, two app copies from one
  `count`, and an nginx proxy.
- **State:** the course's `http` backend on grizik.tech, one locked state per root
  (`lab-05-edge`, `lab-05-integration`, `lab-05-prod`). `backend.tf` holds no address and no
  credential; both come from `terraform init -backend-config` inside the run.
- **Credentials:** none are stored. Each job trades its GitHub OIDC token for a one-hour SSH
  certificate and a state token (`catshop-cert`, `catshop-state`). `DB_PASSWORD` and `APP_SECRET`
  are environment secrets and `CAT_GREETING` is an environment variable, with different values in
  `integration` and `prod`.
- **Gate:** the `prod` environment needs a required reviewer (me), with admin bypass off. It is
  deployable from `main` only. While lab 6 was being graded, the branch `lab-06-pr` was temporarily
  allowed as well; it is removed before merging.
- **Observability:** the app exposes `/metrics` (request counter, error counter, latency histogram)
  and writes JSON logs with a request id (`lab-06/LOGGING.md`). The course VictoriaMetrics scrapes
  `/<env>/metrics/<copy>` over loopback; the front door answers 403 to anything that came through
  Caddy. Queries and their answers are in `lab-06/QUERIES.md`.

## Where to look

| URL | what it is |
|---|---|
| https://grizik.tech/tbaraniuk/integration/ | integration (`/health`, `/ready`, `/version`, `/whoami`, `/cats`, `/visits`) |
| https://grizik.tech/tbaraniuk/prod/ | prod, same endpoints, same digest in `/version`, different hash in `/ready` |
| https://grizik.tech/obs/vmui/ | the course metrics; mine are `{student="tbaraniuk"}` |

## How to deploy

**Actions → lab 5 → Run workflow** on `main`, then approve `prod` when it asks. Tick `clear_space`
only if something else (the lab 4 stack) still holds the port. A pull request that touches
`lab-05/` runs the same workflow as a plan.

## The labs

| folder | what it is | pull request |
|---|---|---|
| `lab-01/` | Dockerfile and compose stack | #1 |
| `lab-02/` | tests, build, publish to GHCR | #2 |
| `lab-03/` | reusable workflow, composite action, caches | #5 |
| `lab-04/` | the stack in Terraform with remote state | #6 |
| `lab-05/` | two environments from one image, edge, promotion | #10 |
| `lab-06/` | metrics, JSON logs, scrape routes, queries | #11 |

Labs 3 to 6 are still open pull requests, so a branch shows only the labs merged into it.

---

# The course handout

# catshop-labs — your repository for the whole course

One repository. One folder per lab. Every lab lands here, so by December this repo *is* your
portfolio: a commit history that shows an application going from a laptop to production.

A folder appears when its lab is announced. Each one arrives with the application and its fixtures
already in it — what is **missing** from a lab folder is the work, and that is what you write.

| Folder | What it is | Due | Points |
|---|---|---|---|
| `lab-01/` | containers and the image | **Thu 12 Nov** | 10 |
| `lab-02/` | test, build, publish | **Wed 25 Nov** | 10 |
| `lab-03/` | a pipeline that does not repeat itself | **Wed 2 Dec** | 10 |
| `lab-04/` | infrastructure as code, on the course server | **Fri 12 Dec** | 10 |
| `lab-05/` | two environments, one artifact | **Wed 16 Dec** | 10 |
| `lab-06/` | make it say how it is doing | **Fri 18 Dec** | 10 |
| `lab-06/` **· the milestone** | the six labs, read as one thing | **Fri 18 Dec** | **40** |
| | | | **100** |

All deadlines 23:59 Kyiv. Titles and dates can both move while the course is running; this
table is the one that is right, and each lab's own `ASSIGNMENT.md` repeats it.

**There is no separate final.** Lab 6 is the milestone project: 10 points as a lab, and 40 more for
what the other five already built — one pipeline that goes from a commit to two running
environments, the answers you wrote in six pull requests, and the setup judged as a whole. It asks
for no new work. `lab-06/ASSIGNMENT.md` section 3 is the whole rubric, and it is worth reading in
week one rather than in the last week, because almost everything it scores is something you either
did or did not do along the way.

**Bonuses are on top.** Every lab carries them, none of them can cost you marks, and across six labs
they are the cheapest points available.

**Labs overlap.** An earlier one is still open when the next appears — that is slack for a bad week,
not extra work. The content is serial, so putting one off blocks the next.

---

## Setting your repository up — once

**1 · Make your own copy.** Click **Use this template → Create a new repository** on
[catshop-labs](https://github.com/kse-ci-cd-basics-course/catshop-labs). Name it whatever you like.
Keep it public, or add me as a collaborator if you make it private.

**2 · Send me the URL.** Once, at the start. Every lab after this is a pull request in that same repo.

**3 · Add this repository as `upstream`**, so you can pull each new lab folder when it opens:

```bash
git remote add upstream https://github.com/kse-ci-cd-basics-course/catshop-labs.git
git pull upstream main --allow-unrelated-histories    # first time only
git pull upstream main                                # every lab after that
```

---

## How a lab is passed

**1 · A lab opens at the lecture.** The folder appears, and its `ASSIGNMENT.md` tells you the
sections, what each one is checked on, and what has to go in the pull request.

**2 · Work on a branch named after the lab.**

```bash
git switch -c lab-01
```

**3 · Push. The pipeline grades you.** Every lab has its own workflow, which runs only when that
lab's folder changes. You get one named check per section:

```
✓ section · dockerfile          17 checks
✓ section · hardening           15 checks
✓ section · compose             18 checks
– section · wiremock (bonus)    never fails the build
```

Click any check to see the table: every check that passed, every one that failed, and why. **That
table is the whole rubric — there is nothing hidden behind it.** Push early and push often; the
pipeline is how you find out where you stand, and it costs you nothing to run.

**4 · Open a pull request when you are ready** — from your `lab-01` branch into **`main` of your own
repository**. Not into the course repository; check the base before you click. The template asks you
for three things, and each is worth marks:

- the **alternatives** you considered, and the price of the one you chose
- the **measurements** the assignment asked for — build times, image sizes, the error text
- your **AI-tool disclosure**: which tool, what you asked, how you changed the output

**Keep each answer to one or two lines.** These are read as evidence, not as an essay — the numbers
and the one-line reason are what earn the marks, and padding does not. A pull request with an empty
template section is sent back automatically, before anyone reads it.

**5 · Hand it in.** Open a submission issue in
[catshop-submissions](https://github.com/kse-ci-cd-basics-course/catshop-submissions/issues/new/choose)
with the pull request URL. **Opening that issue is what submits the lab, and its timestamp is your
submission time** — I do not watch your repository, so a pull request nobody told me about is not a
submission.

**6 · I review the diff**, not a grade in a spreadsheet. Reply to the comments. One resubmission is
allowed within a week of the review.

**7 · Merge it.** The folder is then frozen. A later lab never edits an earlier lab's folder, which
is why its checks keep passing for the rest of the course.

---

## How it is marked

| | Decided by |
|---|---|
| **Correctness** | the required sections are green |
| **Engineering quality and reasoning** | the pull request: alternatives, price, readable configuration, no secrets where they do not belong |
| **Automation and reproducibility** | it works from code, on a clean machine, not from steps you performed by hand |

Half the mark is the automated checks. A **red required section** costs correctness marks; a **bonus
section** runs with `continue-on-error`, so it can only ever add.

Two things score zero regardless of how green the checks are:

- **a committed `.env`** — the checks read your git *history*, not just your working tree. A secret
  that was ever committed is a leaked secret. Remove it and rotate the value.
- **configuration you cannot explain.** Copying from documentation, a blog post or a classmate is
  fine and is part of the real job — *when you name the source in the pull request and can explain
  every line*. Submitting configuration whose behaviour you cannot explain is not.

After the deadline, the maximum for that lab is 80% of its points.

---

## Where to look things up

**[catshop-examples](https://github.com/kse-ci-cd-basics-course/catshop-examples)** has the same
application built one step at a time: a Dockerfile, then the build cache measured across eight
scenarios, then multi-stage, then Compose, then Postgres, then a stubbed partner API, then closed
networks. Each step has its own README with the commands and the expected output.

**Read it, run it, diff the steps against each other.** The folder layout differs from yours and the
measurements come from a different machine, but every mechanism you need is demonstrated there with
its output shown.

```bash
diff -ru -x README.md -x .env 2-compose-postgres-no-volume 3-compose-postgres-volume
```

That diff is persistence, entire: one mount and one `volumes:` key.

---

## Before you push

```bash
cp lab-01/.env.example lab-01/.env     # never commit .env
git check-ignore lab-01/.env           # must print the path. If it prints nothing, stop
```
