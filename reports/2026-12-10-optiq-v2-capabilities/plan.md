# optiq capability classes on opencode v2, 2026-12-10

Run as the owner-approved "optiq on v2" item, decided 2026-12-10. [The Qwen4 capability plan](../2026-12-10-qwen4-capabilities/plan.md)
left an optiq run on the new harness to the owner, because it replaces optiq's shipped evidence.
This directory records that run after the fact: the queue and launcher were armed from outside the repo.

- **What ran.** 12 cheap-ops passes on `qwen3.6-35b-a3b-optiq` (pinned `70a3aa3`), 2026-12-10 23:27 to 2026-12-11 01:17,
  harness `a8089340aba3`. 156 records, 0 timeouts, no pass quarantined.
- **Files.** [optiq-cap.queue](optiq-cap.queue) and [optiq-cap-launcher](optiq-cap-launcher) are copies of what ran.
  The launcher is `../2026-12-10-qwen4-capabilities/qwen4-cap-launcher` with only the name, paths, model list and weight pin
  changed. Its header comments, and the queue's first line, still say Qwen4.
- **Statistic.** Whatever `mise run bench-capabilities` computes; no rule of its own.
- **Release.** The new evidence changes optiq's shipped block in `manifest/models.json`, which nav-pilot fetches from main.
  The PR stays a draft until a second model has reviewed it and the owner has decided.
