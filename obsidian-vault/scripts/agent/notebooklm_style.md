
- Scenario-based: a short situation, then "which should you do / which is correct / which phase / which design". Four options, one best answer.
- They test judgement more than trivia: classify a statement, choose the design that belongs in production, spot the missing requirement or the wrong layer.
- Hard variants give two options that both work and ask which one belongs in production.
- About one question in six is multiple-response: the stem says "Which TWO ..." and there are five options. You choose between a good answer and the best one, not between right and obviously wrong.
- Wrong options often contain absolutes (never, always, only, permanently, cannot), an invented platform restriction, or a claim that a setting guarantees something it does not.
- Build the wrong options from these patterns:
  * a fix that treats the symptom (retry until it parses, use a bigger model, lower max_tokens to fix rate limits)
  * a natural-language instruction offered where enforcement in code, hooks or validation is needed
  * tight-loop retries instead of bounded concurrency with jittered backoff
  * a plausible but invented parameter or value
  * over-engineering (an autonomous agent where a fixed workflow is enough)
  * skipping a layer or running a process backwards
  * blaming the model for something caused by a missing instruction or missing record-keeping
- Heuristics the answers follow: stop_reason drives the agent loop; enforce hard constraints in hooks or code, not prompt wording; subagents have isolated context passed explicitly; simplest design that meets the need; tool descriptions drive tool selection; validate structured output and know that retries cannot fix missing source data.
- Never copy these patterns word for word; write original scenarios from the lesson's own content.
