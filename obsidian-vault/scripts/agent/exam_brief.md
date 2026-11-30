# CCAR-F exam brief (what the study agent already knows)


## Exam facts (Exam Guide v1.0, July 2026, as summarised by aicertguides)
- Claude Certified Architect - Foundations, code CCAR-F.
- 60 questions in 120 minutes (2 minutes each). Multiple choice plus multiple response: the stem says how many answers to select.
- Criterion-referenced scaled score 100-1000, pass mark 720 (this is not 72%). Score report: pass/fail, scaled score and % correct per domain; domain percentages are informational and do not decide pass/fail.
- 4 scenarios drawn from a bank of 6; each scenario is tied to 2-3 domains.
- Pearson VUE (online proctored or test centre). $125. Valid 12 months. Retake waits 14 / 30 / 90 days, max 4 attempts per rolling 12 months.

## Domain weights (about how many of 60 questions)
| Domain | Weight | ~Questions |
|---|---|---|
| D1 Agentic Architecture and Orchestration | 27% | 16 |
| D3 Claude Code Configuration and Workflows | 20% | 12 |
| D4 Prompt Engineering and Structured Output | 20% | 12 |
| D2 Tool Design and MCP Integration | 18% | 11 |
| D5 Context Management and Reliability | 15% | 9 |

## The six scenarios (domains in brackets, from the official guide)
Customer Support Resolution Agent (D1, D2, D5: tools get_customer, lookup_order, process_refund, escalate_to_human; 80%+ first-contact resolution); Code Generation with Claude Code (D3, D5); Multi-Agent Research System (D1, D2, D5); Developer Productivity with Claude (D2, D3, D1); Claude Code for Continuous Integration (D3, D4: minimise false positives); Structured Data Extraction (D4, D5). Expect questions framed as "in this system, what should the architect do?".

## Question style (known vs inferred)
- Scenario-based, one best answer (or "select TWO/THREE"). Distractors are plausible: you choose between a good answer and the best one.
- They test architectural judgement, not trivia: deterministic enforcement vs prompt guidance, the simplest design that works, the root cause rather than a symptom fix.
- The exact real wording is not published; treat everything about style as an informed guess.

## Heuristics the answers follow
- Loop control uses stop_reason ("tool_use" continues, "end_turn" stops). Never parse natural language or rely on an iteration cap as the primary stop.
- Hard requirements (identity checks before refunds, compliance rules) are enforced by hooks / code / prerequisite gates, not by prompt wording. Prompts are probabilistic.
- Hub-and-spoke: the coordinator owns all communication; subagents have isolated context, so everything they need is passed explicitly in their prompt. Parallel subagents = multiple Task calls in one response. The coordinator's allowedTools must include Task.
- Decompose by the problem: fixed pipelines (prompt chaining) for predictable work, dynamic adaptive decomposition for open-ended work.
- Session handling: resume a named session when context is still valid; fork_session to explore divergent approaches; start fresh with a structured summary when tool results are stale.
- Tool descriptions are the primary lever for tool selection; split vague or overlapping tools, rename, or consolidate. Too many tools (about 18 vs 4-5) degrades selection; scope tools per subagent role. tool_choice: auto / any / forced tool.
- Tool errors are structured (errorCategory, isRetryable, human-readable message); distinguish access failures from valid empty results. Subagents handle transient errors locally and propagate only what they cannot resolve, with partial results.
- MCP: project-level .mcp.json (shared, ${ENV_VAR} expansion for secrets) vs user-level ~/.claude.json (personal). MCP resources expose content catalogs; prefer an existing community server over a custom one for standard integrations.
- Built-ins: Grep searches file contents, Glob matches file names, Read/Write for whole files, Edit for targeted changes (fall back to Read+Write if the anchor is not unique).
- Claude Code config: CLAUDE.md hierarchy (user, project, directory); @import and .claude/rules/ with YAML path globs for conditionally-loaded conventions; skills (SKILL.md with context: fork, allowed-tools) vs slash commands (.claude/commands, shared via the repo); plan mode for large/ambiguous/multi-file work, direct execution for clear small changes; the Explore subagent isolates verbose discovery.
- CI/CD: claude -p (print mode) for non-interactive runs, --output-format json with --json-schema for machine-parsable output; the session that wrote the code is a poor reviewer of it, so use an independent instance; include prior findings to avoid duplicate comments.
- Prompting: explicit categorical criteria beat "be conservative"; few-shot examples for ambiguous cases and consistent format; tool_use with a JSON schema gives schema-valid structure but not semantically correct values; make fields nullable/optional to stop fabrication; "other"+detail enums.
- Validation-retry: send the document, the failed extraction and the specific error; retries cannot fix information that is absent from the source. Message Batches API: 50% cheaper, up to 24 h, no latency SLA, no multi-turn tool use inside a request, custom_id for correlation; use sync for blocking workflows, batch for overnight/latency-tolerant work.
- Multi-pass review: per-file local passes plus a cross-file integration pass; independent instances; self-review is weaker than independent review.
- Context: summarising loses transactional facts, so keep a persistent "case facts" block outside the summary; put key findings at the start or end (lost-in-the-middle); trim verbose tool output to relevant fields; use scratchpad files and /compact for long exploration.
- Escalation: escalate on an explicit customer request for a human, policy gaps, or inability to progress; do not escalate on sentiment alone or on self-reported confidence; ask for an identifier when several matches exist instead of guessing.
- Human review: calibrate with stratified sampling and accuracy by document type/field; aggregate accuracy hides weak segments. Provenance: keep claim-source mappings through summarisation; show conflicting values with attribution instead of silently picking one; include publication dates.

## Out of scope (do not write questions about these)
Fine-tuning; API auth, billing and accounts; language/framework implementation detail; deploying or hosting MCP servers; Claude internals, training, RLHF, Constitutional AI; embeddings and vector DBs; computer use and vision; streaming API implementation; rate limits, quotas and pricing calculations; OAuth and key rotation; cloud-provider config; benchmarking and model comparisons; prompt caching internals; token counting.

## Extra facts from the official guide (v1.0)
- Fork-based sessions branch from a shared baseline; inform a resumed session about file changes and re-analyse only the changed files; a fresh session with a structured summary beats resuming on stale tool results.
- Separate content from metadata (URLs, document names, page numbers) in subagent output so attribution survives. Coordinator prompts state goals and quality criteria, not step-by-step procedures. Dynamically select subagents by query complexity; run iterative refinement (evaluate gaps, re-delegate, re-synthesise).
- Handoff summary for a human agent who lacks the transcript: customer details, root cause, recommended action. Multi-concern requests: split into items, investigate in parallel with shared context, then synthesise.
- Tool design: system-prompt keywords can create unintended tool associations that override good descriptions; replace generic tools with constrained ones (load_document instead of fetch_url); give synthesis a scoped verify_fact tool and route complex cases via the coordinator (least privilege). Use forced tool_choice to make a tool run first. Detailed MCP descriptions stop agents defaulting to built-ins like Grep.
- Error types: transient, validation, business (non-retryable, customer-friendly message), permission. Subagents recover locally and escalate only unresolved errors with partial results and attempts. Annotate synthesis with coverage gaps. Suppressing errors and terminating on a single failure are both anti-patterns.
- Claude Code: /memory shows loaded files; skills in .claude/skills/ use SKILL.md frontmatter (context: fork, allowed-tools, argument-hint); personal skill variants use different names in ~/.claude/skills/; skills for on-demand workflows, CLAUDE.md for always-loaded standards. Iteration: 2-3 input/output examples, test-driven iteration, interview pattern, bundle interacting fixes in one message and fix independent issues sequentially. Combine plan mode (investigate) with direct execution (implement).
- CI: re-review includes prior findings and reports only new or unresolved issues; give existing tests to test generation to avoid duplicates; document standards and fixtures in CLAUDE.md.
- Precision: report categories (bugs, security), skip minor style; temporarily disable high false-positive categories while refining; severity levels with concrete code examples; "be conservative" does not help.
- Extraction: calculated_total next to stated_total flags discrepancies; conflict_detected booleans; detected_pattern fields help analyse dismissals; "unclear" enum values; format normalisation rules. Batch: compute submission frequency from the SLA (4-hour windows guarantee a 30-hour SLA with 24-hour processing); resubmit only failed custom_ids (chunk oversized documents); refine the prompt on a sample first.
- Context: models drift toward generic patterns in long sessions; scratchpad files, subagents for exploration, manifests exported by each agent for crash recovery, /compact. Upstream agents return structured data, not verbose reasoning, when downstream budgets are tight. Field-level confidence is calibrated on labelled validation sets; route low-confidence or contradictory items to humans.
- Escalation: frustrated customer with a resolvable issue → acknowledge, offer resolution, escalate only if they repeat the request; policy silent (e.g. competitor price matching) → escalate; several matches → ask for more identifiers.
- Provenance: require claim-source mappings and publication/collection dates; separate established from contested findings; let the coordinator reconcile conflicts; render by content type (tables for financial data, prose for news, lists for technical findings).

## Boundary rules between domains
- Who runs the loop, who gets context, enforcement, session state: D1.
- How a tool is described, errors, tool_choice, MCP wiring: D2.
- CLAUDE.md, rules, skills, plan mode, CI flags: D3.
- Prompt wording, few-shot, schemas, validation, batch, review: D4.
- Context budget, escalation, error propagation, provenance, human review: D5.

## Style examples (original, for style only; never reuse them)
1. A support agent issued a refund before the customer's identity was verified in 8% of cases despite a strong system-prompt instruction. Best fix? Answer: a programmatic prerequisite (hook or gate) that blocks the refund tool until verification has succeeded. More prompt wording and few-shot examples reduce but cannot guarantee compliance.
2. A research coordinator's subagent answers keep missing facts discovered by a sibling. Root cause? Answer: subagents have isolated context, so the coordinator must pass the findings explicitly in each prompt; it is not a model-size problem.
3. A structured-extraction run returns the invented value "N/A" for missing fields. Answer: make the field nullable/optional so the model can return null instead of fabricating.
