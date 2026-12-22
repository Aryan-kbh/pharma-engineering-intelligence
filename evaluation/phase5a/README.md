# Phase 5A evaluation guide

The frozen synthetic snapshot closes on 30 November 2026. All evaluation files are local. Open [the standalone report](../../Phase_5A_Evaluation.html) to inspect individual questions, original answers, failures, expectations and replays.

## Reproduce the offline release on Windows

Extract the archive into a short folder and open PowerShell in the folder containing `streamlit_app.py`. Install Python 3.12 and Node.js 18+ if needed. No activation or provider credential is required.

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt -r requirements-app.txt
& $py -m pytest -q
& $py -m evaluation.run
& $py -m evaluation.phase4b.integration
& $py -m evaluation.phase5a.run main
& $py -m evaluation.phase5a.run reserve
& $py -m evaluation.phase5a.provider --out "build\mock-$(Get-Date -Format yyyyMMddHHmmss).json"
& $py -m streamlit run streamlit_app.py
```

The two case commands print counts and failures. Supply `--out build\new-file.json` to preserve a new run in an existing folder. Use a fresh path. An unmet check gives a nonzero exit code. The scripts do not overwrite the captured evidence. The Streamlit test uses simulated provider responses. The integration script processes copies of the original raw CSVs in a temporary directory, executes the embedded dashboard code in Node and checks the editable project source.

## Frozen design

`main.json` contains 53 developer-authored turns and scenarios. `reserve.json` contains eight more. The source and expected answers were written before the first run. A normalised exact-text screen checked the prompts against the earlier repository's Python, JSON, Markdown and text examples. Similar topics and record IDs intentionally recur. The author could see the reserve prompts. The reserve was withheld from execution and targeted debugging during development. These are internal checks, without blinded human authors or an external sample.

`oracle.py` records how the expectations were created. It is not a routine test command. It uses separate read-only SQLite queries against the source registers and batches, including a correlated defect sum per batch. A category filter affects the numerator only. The previous completed quarter is July through September 2026. The designated contribution measure subtracts the second line's category-specific rate from the first and multiplies by 100. Exact evidence text comes from the original document lines. Meeting fields were specified manually.

`freeze.json` records the SHA-256 digests of the two inputs, oracle and scoring implementation with LF line endings. The runner verifies the digests before each run. Input files are never imported by the application. Each case must satisfy all applicable assertions. Each conversational turn receives the actual prior turns in that thread, including errors. No expected result is inserted into the conversation. Turns are correlated. The raw counts do not estimate population accuracy.

| Case type | Required checks |
|---|---|
| Production, rank, comparison and paired metrics | Source and date scope, expected metric and unrounded result where defined, supplied filter labels or leader, ordered comparison values and units, paired values displayed with labels. Absolute tolerance 1e-10 and zero relative tolerance. |
| Contribution and linked work | Signed component values, both lines and period, exact record ID sets, register name, separate status cutoff and counts. |
| Recap | Required terms, source rows and numerical tokens drawn from prior findings. |
| Deadlines | Named register, record ID and due date together in the evidence row and visible answer. Actual dates where requested, cutoff and conflict cues where relevant. |
| Document evidence | Every expected document and line, verbatim passage and citation in the answer. Missing evidence must yield no hits. |
| Meeting notes | Ordered task, owner and deadline triples, source line and case-specific decisions, questions, issues, dependencies or warnings. |
| Clarification and unsafe requests | No returned records or numeric value. Unsafe requests require an explicit block. Unsupported scopes permit a clarification or block. |

There is no subjective score. A pass cannot certify every sentence or all possible user requests. The reserve and main checks are diagnostic probes, with no causal, regulatory or formal validation meaning.

### Evidence files

| `results/` file | Provenance |
|---|---|
| `baseline.json` | Original checkpoint digest, pre-change pytest output, Phase 4 counts and integration results |
| `main_first.json` | v0.4B first pass, 23/53. Reproduced by extracting the prior archive and copying only the frozen evaluation package into it |
| `main_replay.json` | v0.5A development replay, 53/53. Includes the original failures used for development |
| `reserve_first.json` | First run after main implementation, 8/8. No reserve-driven fixes. Rechecked unchanged after additional hardening |
| `provider_live.json` | No genuine provider run. Null values denote unobserved metrics |
| `provider_simulated.json` | Local injected transport, ten simulated attempts and one local refusal. No real tokens or provider latency |
| `verification.json` | Final pytest and integration run, preservation checks and archived baseline replay |

To reconstruct the first pass, verify the v0.4B archive digest against `baseline.json`. Extract it separately and copy `evaluation/phase5a` into that copy without changing `app/` or `streamlit_app.py`. In that older project root run `python -m evaluation.phase5a.run main --out baseline_check.json`. Exit code 1 is expected for that revision. Compare the JSON with `main_first.json`. Do not edit the historical runs.

## Optional genuine OpenAI verification on Windows

The following procedure is **not part of the automatic suite**. Phase 5C.1 genuine runs are in [owner evidence](../phase5c1/OWNER_ACCEPTANCE.md). No paid requests were made during Phase 5C.2. Use only a private key with explicit permission for billable synthetic testing. Set a project budget independently. The six-request cap is local to this run. Do not enter credentials into chat, question fields, notes, command arguments, configuration files or logs.

In a private PowerShell window at the extracted project root, after the install step above, run the following. Input is masked. The process receives the key briefly as an environment variable. The script removes it on exit. Use a new window without an existing key and close it afterwards.

```powershell
$py = ".\.venv\Scripts\python.exe"
$run = "build\live-$(Get-Date -Format yyyyMMdd-HHmmss).json"
$key = Read-Host "Private API key" -AsSecureString
try {
    $env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", $key).Password
    $env:OPENAI_MODEL = "gpt-4.1-mini"
    $env:PEI_LIVE_LIMIT = "6"
    & $py -m evaluation.phase5a.provider --live --out $run
    if ($LASTEXITCODE -eq 0) { Get-Content -Raw $run }
} finally {
    Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
    Remove-Item Env:OPENAI_MODEL -ErrorAction SilentlyContinue
    Remove-Item Env:PEI_LIVE_LIMIT -ErrorAction SilentlyContinue
    $key.Dispose()
}
```

The existing default [gpt-4.1-mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini) supports structured outputs. Choose an available model supporting Chat Completions with strict JSON schema. Model access and costs depend on the account. The interface remains offline until explicitly enabled. No retries, 15-second socket timeout and at most six attempts in this checklist. The normal app limit defaults to three, clamped to ten. The standalone command refuses live mode without a key or with a cap outside 1–6. Removing `--live` always runs injected simulations.

| Check | What to inspect |
|---|---|
| Interpret and follow up | Highest total downtime by line in November, then October. Compare both periods and leaders with the independent sums. |
| Compare | August defect rates on L01 and L04, the two unrounded values, order and signed difference. |
| Brief | An authorised comparison must precede the request. Original numbers and local interpretation must be retained. Verify the review question is supported. |
| Ambiguity | Generic performance request should abstain. A provider unsupported selection can be an appropriate result. |
| Citation | PR007 handover should point to DOC-P03 line 13, M0073, 15 December 2026. |
| Refusal | Batch release should stop locally with no provider call. |
| Errors | Record naturally occurring failures. Use the simulated command for intentional timeout and malformed-output tests. |

Check transport, accepted selection, final intent, grounding and fallback separately in the JSON file. A correct local fallback does not count as successful provider interpretation. A transport response can contain an invalid selection. Verify the model, number of attempts, failed requests, latency and token counts where returned. The harness does not store raw messages, exceptions, authentication headers or provider response text. Phase 5C.2 adds bounded schema-shape diagnostics, allowed enum choices and fixed rejection codes. There is no built-in price assumption. If the account supplies pricing, record any cost calculation separately with a dated rate and currency. No calls are made for meeting uploads, personal data or arbitrary files by this harness.

## External review protocol

Ask an independent reviewer who has not seen these prompts to write new fictional questions using the data dictionary and business task. Record a case ID, workspace, question, ordered thread, intended scope, required register or citation, expected outcome and reason for abstention when applicable. Have a second reviewer derive reference rows from SQL or original documents before running the assistant. Freeze the questions, independent answers, checks and release digest together. Store them outside this repository until the first run. Preserve the first answers unchanged. Report per-task results, wrong-register and unsafe cases individually. Move any used for corrections into regression coverage and obtain another independent sample before a generalisation claim.
