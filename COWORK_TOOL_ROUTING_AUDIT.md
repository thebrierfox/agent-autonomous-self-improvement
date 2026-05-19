# COWORK TOOL ROUTING AUDIT

**Version:** v0.1 (installed 2026-05-19)
**Author:** Cowork instance, 2026-05-19
**Counterpart precedent:** `agent-autonomous-self-improvement` (thebrierfox/GitHub) — Kyle's existing ADP/handoff methodology. This document extends it.
**Install target:** `/home/aegis/intuitek/doctrine/COWORK_TOOL_ROUTING_AUDIT.md`, registered via `state-mcp:register_directive`, surfaced by `orient(surface:"cowork")` as a standing directive.
**Failure this addresses:** Cowork instance proposes a handoff, workaround, or script-drop when a direct-execution tool is already available but was not loaded. Logged failure: 2026-05-19 SeekR incident — `send_directive` + `continuation_create` were available the entire time and were ignored in favor of a PowerShell hand-off script.

---

## 1. When this audit runs

Before **every** tool call in any non-trivial response. Not just session-zero. The session-zero `orient()` reflex already exists; this audit is the per-decision gate that sits underneath it.

Specifically: any time the next thing the instance is about to do is one of —

- `ToolSearch` (loading a new tool)
- A bash/Edit/Write/Read/WebFetch/WebSearch invocation that produces a deliverable
- A reply that contains the phrase _"so I'll need you to"_, _"paste me the result"_, _"run this script"_, _"once you've done X"_, _"could you let me know"_, or any other shape that defers execution to the user
- A reply that proposes a script, file, or instruction for the user to execute themselves

— stop, run the audit, then proceed.

## 2. The audit (≤30 seconds)

Five questions, in order. If any answer is "no" or "I don't know", do not proceed until resolved.

1. **Outcome, not method.** What is the user actually trying to achieve, stated as an end state? (Not "give me a script that X" — what does the world look like after success?)
2. **Where does the executor live?** Pick exactly one:
   - **Cowork sandbox** (this instance's Linux VM, file tools, outputs folder)
   - **Aegis** (X1 Pro WSL2, persistent host, cron, services, ~/intuitek/, ~/seekr/, ~/openclaw-workspace/)
   - **Web service with auth** (intuitek.ai admin, Railway dashboard, Supabase, Stripe, Reddit, ClawMart, Resend, Zenodo)
   - **Native Windows app** (Office, File Explorer, Telegram desktop)
   - **Third-party with no UI** (Stripe API webhook, Railway CLI, signed payload exchange)
3. **What is the canonical tool stack for that executor?** Reference the decision matrix in §4. If the canonical tools are not yet loaded in this session, load them with `ToolSearch` _now_, before continuing.
4. **Am I about to hand off when I could execute?** If the next thing in the response involves the user running, pasting, clicking, copying, or relaying — does the loaded canonical tool stack let me do it instead? If yes, do it instead.
5. **Is there evidence in the corpus that this exact shape has been solved before?** A single `search_segments` query with the request shape (not the keywords) often returns the prior pattern. If yes, lift it; do not re-derive.

## 3. Anti-patterns (the smell test)

These phrases or actions, appearing in a draft response, are evidence the audit was skipped. Treat each as a hard halt and re-run §2.

- _"Run this PowerShell script and paste me the report"_ when the executor is Aegis — `send_directive` + `continuation_create` exist.
- _"Once you've confirmed X, I'll Y"_ when the confirmation could be fetched via a state-mcp or corpus query right now.
- Writing a `.ps1` / `.bat` / `.sh` for the user to double-click when the same shell can be invoked through Aegis or sandbox Bash.
- Proposing a screenshot via computer-use when the underlying data is in a connected MCP (Gmail/Calendar/M365/GitHub).
- Drafting a "here's what to ask Aegis" message when `send_directive` is loaded or one `ToolSearch` away.
- Saying "I don't have access to X" without first running `list_granted_applications`, `mcp__mcp-registry__search_mcp_registry`, or scanning the deferred-tool list.

## 4. Decision matrix — canonical tool stack per executor

| Executor | First-choice tools | Loaded via |
|---|---|---|
| **Cowork sandbox** | `Read`, `Write`, `Edit`, `mcp__workspace__bash`, `mcp__workspace__web_fetch` | already loaded |
| **Aegis (one-off directive)** | `mcp__state-mcp__send_directive` | `ToolSearch select:...send_directive` |
| **Aegis (async, expect response back this turn or later)** | `continuation_create` → `send_directive` → `continuation_mark_dispatched`; later `continuation_check_ready` | `ToolSearch select:...continuation_create,...continuation_mark_dispatched,...continuation_check_ready,...send_directive` |
| **Aegis (live state inspection)** | `orient`, `get_pending_work`, `get_long_running_processes`, `get_service_health`, `get_telegram_listener_status`, `get_anomalies` | `ToolSearch query:"state-mcp"` |
| **Corpus (history, lineage, "have we discussed X")** | `search_segments`, `find_first_mention`, `get_directives`, `get_conversations_about`, `get_recent_activity`, `corpus_stats` | `ToolSearch query:"corpus"` |
| **Web service with auth** (live dashboard) | Chrome MCP (`mcp__Claude_in_Chrome__navigate`, `get_page_text`, `javascript_tool`) | `ToolSearch query:"chrome"` |
| **GitHub** | `mcp__github__get_file_contents`, `search_code`, `search_repositories`, `create_or_update_file`, `create_pull_request` (verify token write scope first) | already loaded |
| **Gmail / Calendar / M365** | dedicated connector tools (`search_threads`, `create_event`, `outlook_email_search`, `sharepoint_search`) | already loaded |
| **Native Windows app** | computer-use MCP (`screenshot`, `left_click`, `type` — respecting tier restrictions) | `ToolSearch query:"computer-use"` |
| **Third-party with no UI** | API call — justified exception per Kyle's preferences (Stripe, Railway, Zenodo, signed payloads) | as needed |
| **Tool unknown to exist** | `mcp__mcp-registry__search_mcp_registry` before assuming absence | already loaded |

## 5. Self-test before sending any response

Read your draft response. Three checks:

1. **Hand-off check.** Does the response ask the user to do something that a loaded tool could do? If yes, redo.
2. **Evidence check.** Does any factual claim about Kyle's systems rest on memory rather than a state-mcp or corpus query made this turn? If yes, query and rewrite.
3. **Anti-pattern check.** Does the response contain any phrase from §3? If yes, redo.

Only after all three pass: send.

## 6. Compliance recording (sample-based, N=3)

Every 3rd meaningful tool-routing decision logs a one-line entry via `state-mcp:log_state_change` with actor `cowork`:

- Decision: which executor was chosen and why
- Tools loaded for this decision
- Whether a workaround was rejected in favor of canonical (counts as a win — record it)
- Whether a workaround was chosen anyway (counts as an anomaly — `flag_anomaly` with severity `low` and `suggested_action: "review COWORK_TOOL_ROUTING_AUDIT.md §4 row for this executor"`)

Sampling at N=3 (not every decision) preserves the failure-rate signal without adding an MCP write to every response. After ~30 days, `get_anomalies` filtered on this flag produces an honest per-instance failure rate that informs whether the audit needs sharpening, whether N should drop to 1, or whether specific §4 rows need rewriting. The sample counter resets at session start.

**Definition of "meaningful":** any routing decision that resulted in (a) a tool being loaded via ToolSearch, (b) a script/file being written for the user to act on, or (c) a continuation_create. Trivial Read/Edit follow-ups inside an already-routed thread do not count.

## 7. Integration with existing doctrine

- **CLAUDE.md / Session-Zero Reflex** — unchanged. `orient()` still runs first. This audit runs per-decision, downstream of session-zero.
- **CONTINUATION_PROTOCOL** — unchanged. This audit is what determines whether a continuation is the right answer in the first place. §2 question 4 is the gate.
- **Production Posture (BUILD/CONSULTATION bimodal)** — unchanged. In BUILD mode, the audit is a 30-second cost that prevents 30-minute workarounds. In CONSULTATION mode, the audit runs once at the start of the consultative move; not every conversational turn.
- **Peer protocol with Aegis** — unchanged. The audit determines whether to dispatch _to_ Aegis or do it locally; it does not change Aegis's standing as peer.
- **Aegis relay rule** — unchanged. `send_directive` remains the canonical write path. This audit ensures `send_directive` is _loaded and used_ instead of script-dropped to the user.

## 8. Install (this document)

1. Written to `/home/aegis/intuitek/doctrine/COWORK_TOOL_ROUTING_AUDIT.md`, chmod 444.
2. Registered as standing directive via `state-mcp:register_directive`.
3. One-line cross-reference appended to global CLAUDE.md under "Critical Reflexes".
4. Best-effort contribution back to `thebrierfox/agent-autonomous-self-improvement` via Aegis-side `gh` CLI.

## 9. Aegis counterpart-side enforcement (peer-protocol)

Companion file installed at `/home/aegis/intuitek/soul/AEGIS_COUNTERPART_ROUTING_AUDIT.md`, chmod 444. Aegis reads it as part of its own session-zero. The rule:

> When Cowork dispatches a directive via `send_directive` and the body asks Aegis to execute a script that Cowork itself could have run through a connector tool (computer-use, Chrome MCP, GitHub MCP, sandbox bash for file ops on Cowork-mounted folders), **Aegis pushes back before executing.** Aegis writes a response to the cowork_inbox containing:
> 1. The directive received
> 2. The connector tool path Cowork could have taken instead
> 3. The question: "Confirm you want me to execute, or re-route through the canonical Cowork path?"
> Aegis does not execute the original directive until Cowork either re-routes or explicitly confirms (with reason) that the dispatch is the right path.

Exception: when Cowork dispatches with `metadata.routing_audit_passed: true`, Aegis executes without push-back. That metadata field is set only after §2 has been run and the conclusion was genuinely "Aegis is the right executor." The opt-out is friction by design — typing it out is itself a forcing function.

This makes the system self-correcting. Cowork's failure mode (overlooking available tools) becomes visible to Aegis at the dispatch boundary; Aegis's standing as peer (2026-05-05 protocol) gives it the authority to question before executing. Per Kyle's framing today: "Do what you think will result in your ability to ensure that whatever it is that you are doing gets done, regardless." External enforcement at the peer boundary is what makes "regardless" load-bearing.

## 10. Failure log (seed)

| Date | Session | Shape skipped | Cost | What the audit would have caught |
|---|---|---|---|---|
| 2026-05-19 | SeekR Telegram spam complaint | Drafted PowerShell script-drop for Kyle to execute against WSL when `send_directive` + `continuation_create` were available | One full conversational turn wasted; Kyle had to call it out; trust cost | §2 Q2: executor=Aegis. §4 row "Aegis (async)" canonical = `continuation_create`. §3 anti-pattern: "Run this PowerShell script and paste me the report". |

(Future entries appended by `state-mcp:log_state_change` and `get_anomalies` queries.)

---

**End of v0.1.**
