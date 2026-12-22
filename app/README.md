# Assistant guide

Use the [local launch instructions](../README.md#run-locally-on-windows) from the project root. All inputs are fictional. Use the interface for review only.

## Phase 5B queries

Use an explicit series cue such as “Show the monthly L01 rejection rate from August through November”. For two endpoints ask “Compare the L01 rejection rate in August vs November”. Check the dates and line after any follow-up. Unavailable months and incomplete coverage need clarification.

Try “When are A00131 and the related handover due?” Compare the action and milestone IDs under sources. Some two-part questions are resolved separately offline. Rephrase an unresolved part as a single request. A named line and category make the scope of corrective work clearer. See the [demonstration](../DEMONSTRATION.md).

## Phase 5A reliability checks

For scripts and secure local provider verification, see the [evaluation guide](../evaluation/phase5a/README.md). A new question can reuse compatible filters from a prior successful answer. Check the structured scope under the sources panel. Start a fresh topic or reset if the intended population changes.

- Ask for the highest defect rate last month, compare it with the lowest line, move back one month and ask which categories contributed to the difference. The selected pair stays fixed. For clarity the contribution view expresses the first line minus the second. Its signed components can offset one another.
- A previous quarter means the last fully completed calendar quarter, July through September 2026. Project, deviation and action status remain fixed on 30 November. Explicit quarter codes and arbitrary date ranges may require clarification.
- Ask “Show both the defect rate and the rejection rate on L03 in October, side by side.” Use “both” or “side by side” to make the paired scope explicit. Counts of defects and rejected units are distinct.
- For a due date, give a record ID or the project and a milestone name. Compare A00127 and M0013. A draft statement does not supersede the register. Uncertain owners and conflicting deadlines require human review.
- A review recap includes up to six supported turns from this chat. Reset before switching review topics to exclude prior evidence. No meeting uploads are joined to the chat or written to the register.

## Question scope

| Try asking | What to check |
|---|---|
| Which packaging line had the highest defect rate last month? | October 2026. L02 has 4,797 defective units out of 291,064 produced, about 1.65%. |
| Show unplanned downtime by line in November | Minutes at batch grain. Select one supported production period per question. |
| How many projects finished on time? | Two completed projects. Asking for a percentage uses completed projects as the denominator. |
| Which engineering actions are overdue? | Four project actions. Ask separately for the 22 overdue corrective actions tied to deviations. |
| Which deviations are under investigation? | The 17 records with status Investigating. The broader unresolved set also includes Open. |
| What did the team decide for PR010? | In Knowledge assistant, inspect the cited meeting passage and the document around it. |

The reference date is always 30 November 2026. Ask for a month, one ISO production date or last week. Split complex requests if the scope is uncertain. Check the displayed filters and IDs before using a result. Document matches are excerpts and may be incomplete. For counts, use Engineering intelligence.

## Notes and exports

Paste fictional notes, load the example or upload UTF-8 .txt or .md files up to 64,000 bytes. Use one idea per line and explicit headings. For example, `Action: Check the log; Owner: Engineer B; Due: 2026-12-03`. Use an ISO date when available. Relative dates are preserved for review. Missing owners, deadlines and decisions are marked Unspecified. Inspect held lines in the original notes.

Review up to 60 tasks at once. Correct fields against their source and mark each reviewed before downloading. Editing a task resets its review. Spreadsheet formula prefixes are escaped. Review means transcription was checked. The CSV never updates SQLite. Download before closing the session.

## Conversation controls

Use the question box for follow-ups. Choosing an example starts a fresh topic while keeping previous messages visible. The most recent successful turn supplies context. A rejected or ambiguous question supplies no new filters. Earlier turns remain in the expandable history, with their sources. Each session holds up to 16 questions of 450 characters before a reset. Reset clears chat, the draft brief and the live toggle. It does not reset request counts, erase meeting work or change the weekly report.

- Ask “Which line had the highest defect rate last month?” then “Why should we investigate L02?” October has 4,797 defective units in 291,064 produced on L02. The other lines have 11,662 in 887,636. The 0.334 percentage point gap uses unrounded rates.
- Ask “Which engineering actions are overdue?” then “And corrective ones?” The answers are four and 22 respectively. These are separate registers at one cutoff.
- Ask “Show PR010” then “What did the team decide?” Inspect DOC-M04, Decision, line 13. Use the Knowledge assistant to inspect the whole document.
- Compare two lines in a period or two calendar months for one scope. If several metrics, time periods or record IDs are plausible, rephrase with one metric and a clear scope. Avoid inferring causes from changes.

## Optional OpenAI setup on Windows

The app works offline without a key. With a key, question routing still requires an explicit toggle. Use only a newly provisioned, private API credential with an appropriate project budget. Do not put keys in project files, chat, shell history or screenshots. The [.env.example](../.env.example) file documents settings and is never loaded automatically.

In the extracted root after installing the dependencies, run the following in a private PowerShell window. The prompt masks the key. Streamlit receives it through the current process environment. Stop the app with Ctrl+C and close the shell when finished.

```powershell
$secureKey = Read-Host "OpenAI API key" -AsSecureString
try {
    $env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", $secureKey).Password
    $env:OPENAI_MODEL = "gpt-4.1-mini"
    $env:PEI_LIVE_LIMIT = "3"
    .\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
} finally {
    Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
    $secureKey.Dispose()
}
```

Choose a model available to your API project that supports Chat Completions and strict JSON schemas. The configured default is an example, with no availability guarantee. The request cap is shared by the following features. Each attempted request counts, including timeouts and refusals. The default is three, zero disables calls and the maximum is ten per session. A new session resets it. Requests have a 15-second socket timeout and no retries. An API request can incur charges.

| Control | What leaves the app | What the model can do |
|---|---|---|
| Enable OpenAI in the conversation, then send | Current question and previous approved topic label only | Choose an approved function, view, grouping and register, or abstain. Maximum 180 completion tokens. |
| Draft a review brief with OpenAI | Verified synthetic statements, period and permitted review topics | Select one optional detail and a review focus; the review question is rendered locally. Maximum 220 completion tokens. |
| Knowledge assistant live selection | Search question and up to five synthetic excerpts with source details | Select up to three passage IDs. Maximum 220 completion tokens. |

Meeting uploads, pasted notes, complete prior message history, report files and the database are excluded from these requests. Live planning can include bounded locally resolved wording carrying inherited scope. A question typed into a live input is sent as question text. Never paste other material there. The application cannot reliably detect sensitive data.

### Local live smoke test

1. Set a limit of three and launch. Confirm that the toggle is off and the request count starts at zero. Ask for the October L02 defect rate offline.
2. Enable live routing. Ask “Where did we lose the most runtime in November?” Inspect the mode label, resolved scope and source rows. An accepted downtime plan must agree with the highest November downtime by line in the offline answer. An offline fallback is not evidence of provider success.
3. For an accepted answer, request a review brief once. Check that the figures and IDs match the records. An invalid draft should display a failure message without replacing the evidence.
4. Ask a supported follow-up or request document selection. Verify the count stops at three. Reset chat and confirm the count is retained. Turn the feature off or remove the key to resume offline use.

For simulated tests without API charges, install both requirement files and run `python -m pytest -q tests/test_conversation.py` with the project interpreter. See [test results](../TEST_RESULTS.md) for what was actually executed.

### Phase 4B live evaluation protocol

Historical Phase 4B status: no authorised key in the execution environment and no provider calls. Historical Phase 5C.1 genuine outcomes are recorded in the [owner acceptance notes](../evaluation/phase5c1/OWNER_ACCEPTANCE.md); final owner post-patch results are summarised in [validation status](../docs/portfolio/VALIDATION_STATUS.md). If running a later check, use the private PowerShell setup above with a three-request limit. Keep the observations in a new local file under `build/`, separate from the offline results. Do not copy secrets, full prompts containing personal data or HTTP headers into the record.

| Call | Approved synthetic exercise | Check independently |
|---|---|---|
| 1 | With live routing enabled, ask “Where did we lose the most runtime in November?” | Look for a live intent label. For total downtime the expected leader is L02 at 1,946 minutes. Check the November rows in `data/exports/monthly_line_metrics.csv`. |
| 2 | For a valid answer, request the optional review brief once. | Confirm any selected figure and line against the original evidence. Check that the question makes no claim of cause or authorisation. If routing failed, mark this dependent step skipped. |
| 3 | In Knowledge assistant, ask “Which date does the PR007 handover entry give?” and explicitly request live selection. | Verify DOC-P03 line 13, M0073 and 15 December 2026. A00131 has a different deadline. |

Record the date, model, trial ID, mode label, counter before and after, expected evidence, observed values and citation, and one outcome per attempted call. Distinguish a correct provider-backed result, wrong selection, refusal, invalid draft, timeout and offline fallback. An offline answer can be correct even when the API fails. Only an actual accepted provider response counts as live execution. A fresh Streamlit session resets the cap. Stop after the allocated calls and remove the process key. A few trials are a smoke test only.
