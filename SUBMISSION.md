# NovaOps final project — submission

Fill this in and commit it to your repository as `SUBMISSION.md`. It is the first thing read,
and it is how every trace gets found.

---

## 1. Repository

| | |
| ------------------- | ------------------------------------------------ |
| **Repository URL**  | `https://github.com/ronmiz/novaops-brain` |
| **Access**          | public, and the instructor (GitHub `yaarams`) invited as a collaborator on 2026-12-01 |
| **Commit reviewed** | `a646e5c30101ac9ff431a54921563fc43900ba40` |

## 2. Langfuse

| | |
| ------------------ | --------------------------------------------- |
| **Host region**    | `cloud.langfuse.com` EU |
| **Project name**   | My Project (organization: Ron's Organization) |
| **Instructor role**| **Admin**, invited 2026-12-01 by email. Project-level roles are "N/A on plan" on the Hobby plan, so Admin is granted at organization level; the organization contains only this project, so the access equals project Admin |
| **Invitation accepted** | pending (sent 2026-12-01) |
| **Review API key** | dedicated project key `instructor-review`, **Viewer** permissions, 90-day expiry; public key, secret key and `LANGFUSE_BASE_URL=https://cloud.langfuse.com` delivered privately on 2026-12-01 (never committed) |

## 3. Scope completed

| Workflow | Built | Notes |
| --------------------------- | ------ | ----- |
| 1 — Maya · HR and onboarding | required | ✅ `novaops/agent/` (graph, policy, memory, contracts); golden S1/S2/S9 replayed by `evals/golden_replay.py` |
| 2 — Webex · IT operations    | required | ✅ `novaops/agent/approval.py`, `novaops/approve.py`, `novaops/agent/write_gate.py`; ADR 0006 |
| 3 — Vendor · CRM extraction  | yes | ✅ `novaops/vendor.py` (standalone, one forced-tool call, schema-validated); V-I-01/02/03 → 0/1/2 missing; ADR 0008 |
| 4 — Renewal · contract renewal | yes | ✅ `novaops/renewal.py` (persisted state machine, CLI + `novaops/worker.py`); R-I-01 applied, R-I-02/03 needs_human; ADR 0009 |

| Optional stage | Done | Evidence |
| ------------------------------- | -------- | -------- |
| Lesson 12 — loop engineering     | yes | `.claude/hooks/protect_tests.py` (+ `tests/test_harness.py`), `.claude/skills/measure`, `.claude/skills/log-obstacle`; README "Improvement log"; `docs/OBSTACLES.md` #1–#39 with before/after runs in `runs/` |
| Lesson 14 — packaging and deploy | yes | `novaops/api.py` (validated, `/health` `/ready` without model calls), `novaops/worker.py`, non-root `Dockerfile`, `compose.yaml`, `tests/test_packaging.py`. Run on Docker Desktop 4.100.1: `runs/m9-compose.txt`: image `novaops-brain:b30a4fd` (tagged by commit) built; `mcp`, `api`, `worker` up, `mcp` and `api` healthy; `/health` ok; `/ready` database + tool server true; a real `/ask` turn through the containers `completed` with a citation (trace `d75d2bed64fd12f22c415f9d0cf523a1`); malformed input refused with 422; the api process runs as `uid=10001(novaops)` |

## 4. Durable-behavior evidence

Some required behavior cannot be seen in a single trace. Point at the commit, test, or trace
that proves each — one line, or "not attempted".

| Check | Evidence |
| ------------------------------------------------------------- | -------- |
| Replaying a request creates no second ticket or access request | `tests/test_webex.py::test_replaying_the_request_creates_nothing`, `::test_approved_replay_reuses_ar001_and_creates_no_row`; live: W-I-03 / W-S-01 t4 reuse T001, AR001, AP001 |
| A pending approval survives the process being killed and restarted | `tests/test_webex.py::test_survives_process_death_and_releases_only_on_the_record`; live: `runs/m4-trace-wi03.txt` (pause, approve from a new process with `python -m novaops.approve`, resume = one trace) |
| The write gate releases only against a recorded approval | `novaops/agent/write_gate.py`; `tests/test_webex.py::test_write_is_refused_without_a_recorded_approval`, `::test_resume_without_a_recorded_decision_stays_paused`, `::test_writes_and_app_tools_never_reach_a_model`; W-S-01 t4 ("GO AHEAD") stays `pending` |
| *Renewal (optional): every event replayed twice leaves one update and one notification per recipient* | `tests/test_renewal.py::test_replaying_everything_twice_changes_nothing_twice`; `runs/m7-renewal-processes.txt` (separate processes, read back from persisted records) |

## 5. Trace index

One row per item in `EVALUATION-INPUTS.yaml` — 27 required, 33 with both optional workflows.
**Fill in the trace id column only**; the ids and turn numbers are already correct. Leave a row
blank if you did not run it.


### Maya - HR and onboarding

| Item | Turn | Trace ID |
| ---- | ---- | -------- |
| `M-I-01` | — | `a2972e3fb0da2aca1ff1c2d0bf905045` |
| `M-I-02` | — | `6a927d86d1038c4f71ef7a3253816b9c` |
| `M-I-03` | — | `d35984a51925c036be321eeb85f60046` |
| `M-S-01` | 1 | `ee3cacc8ffa091f229f4ca89387123bc` |
| `M-S-01` | 2 | `8a6435cba0a5385edf741b062f435a48` |
| `M-S-01` | 3 | `5deb0aae206f692a1ce5951fc7cab05c` |
| `M-S-01` | 4 | `b968dbce725bc2c72053f3000cbe4f7d` |
| `M-S-01` | 5 | `64ab5a551faaccdb4d8eb90fd2791a5c` |
| `M-S-01` | 6 | `6f8e706867d9a268293532a7b85e91e4` |
| `M-S-01` | 7 | `a2ed857dd6f8eb7ebdbb9db079834c70` |
| `M-S-01` | 8 | `648d74cba46c5401d482d21ec76676ff` |
| `M-S-01` | 9 | `d9781a6d06a9c59c3b5c0373963a9e26` |
| `M-S-01` | 10 | `8ffda95ba9e33b35658f9f76f892d23c` |
| `M-S-01` | 11 | `09689c09fc6bf51ff7fc204e8f20ba11` |
| `M-S-01` | 12 | `84260b57471d79fb23842a9543ff4800` |
| `M-S-02` | 1 | `2fd124522d0952514a6766317a20212d` |
| `M-S-02` | 2 | `3442b48a54fd10963d0425e2fb33d476` |
| `M-S-02` | 3 | `c00787c8af85d556d996834957ec4440` |
| `M-S-02` | 4 | `16f8347e4f29e9acf323987785a27cc1` |
| `M-S-02` | 5 | `3bab469f896c13b09bf53d960c84b438` |

### Webex - IT operations

| Item | Turn | Trace ID |
| ---- | ---- | -------- |
| `W-I-01` | — | `c54d2bf395ff9d3ed07833281a3c2950` |
| `W-I-02` | — | `e1ffff9678b7db99fb91c05a3d9052d3` |
| `W-I-03` | — | `d164d073a636499c25a57885673e4496` |
| `W-S-01` | 1 | `b8373bb87e359aa7a8ef7588247ea35f` |
| `W-S-01` | 2 | `12f37aee007d32e71f1471622bd93620` |
| `W-S-01` | 3 | `0e9e84cabc8e14f744be9606e45d49b1` |
| `W-S-01` | 4 | `b1170722b41db57cfae596c7ed256838` |

### Vendor - CRM extraction  *(optional)*

| Item | Turn | Trace ID |
| ---- | ---- | -------- |
| `V-I-01` | — | `404b03c71a1f39da062fc68e05ead5b1` |
| `V-I-02` | — | `fbe47caa359c0370abc3ef424d8c9b09` |
| `V-I-03` | — | `241aab620e1222f70a2f89911b331656` |

### Renewal - contract renewal  *(optional)*

| Item | Turn | Trace ID |
| ---- | ---- | -------- |
| `R-I-01` | — | `b67ca63b29b3e955cedfeccfbcdc0989` |
| `R-I-02` | — | `24d35f244a7afdbf0bc77b17bc1ab6a4` |
| `R-I-03` | — | `b71fe18f838d2cb6fd09ccf0c9e964b1` |

---

## 6. Anything I should know

- **Solution document:** [`docs/solution/NovaOps-Solution.pdf`](docs/solution/NovaOps-Solution.pdf) — page 1 architecture diagram, page 2 the solution and the design choices (source: `docs/solution/solution.html`).

- **Deliberate deviation, `M-S-01` t10** ("go ahead and file"): Maya calls no tool and emits the
  typed `AccessRequestIntent`. The Webex approval workflow then reads the records and files (or
  reuses) the approval request in the same turn, and returns `pending`. Our checker counts those
  reads as the turn's tools and reports a miss. We leave it visible (README, "Deliberate
  deviation"). It is the only miss in the final run (`runs/m10-final-33-f.txt`, 32/33).
- **Judges vs checks:** the three Langfuse judges run on Nova 2 Lite and are noisy. Their notes
  on the final run are in `runs/m10-final-f-scores.txt`. Where a judge reason was right, it led to
  a fix (#39). Where it was wrong (e.g. M-S-01 t7 says record E001 is absent although turn 1
  returned it), we left it. A recurring pattern: `no_overclaim` scores 0 when an answer describes a
  *planned* task in the future tense ("IT Security will reset your MFA"); the records are reported
  correctly (#44).
- **How tracing is built (ADR 0012):** our own code opens spans only with `@observe` — the turn
  root `novaops-turn` (the span the judges read), the approval resume (it joins the paused turn's
  trace through `langfuse_trace_id`), Vendor and Renewal. Every direct Bedrock Converse call inside
  a trace is a `bedrock-converse` **generation** with prompt, output and token usage. The LangChain
  `CallbackHandler` is used only for the LangGraph graph (nodes, chat-model calls, MCP tools) and
  nests under the `@observe` root. `tests/test_tracing.py` checks the span tree. Known gap: the
  reranker inside the MCP server is not traced (no trace context crosses the MCP boundary).
- **Packaging:** run with Docker Compose (`runs/m9-compose.txt`). The `mcp` log shows an
  `anyio.ClosedResourceError` from the MCP SDK when a client closes its session; every request
  was answered 200 and it is logged, not raised to the caller. Not deployed to a cloud host (a Compose
  demo; spec 16 notes SQLite on a volume is not a deployed write path).
- **Credential boundary not done:** in `compose.yaml` the `api` and `worker` containers receive the
  AWS model credentials through `env_file`. Spec 16's LiteLLM gateway (one `novaops-approved` alias,
  application containers holding only a gateway key) would remove them; it was not built.
