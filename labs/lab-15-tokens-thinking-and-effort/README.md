# Lab 15 · Tokens, thinking and effort

**Domain 5 · Model Selection and Optimization · Skill: LLM Fundamentals (5.2%)** · In class · about 15 minutes

Five short experiments on real calls: count tokens before you send, watch `max_tokens` cut a reply, run one question at two effort levels, send the same prompt three times, and compare zero-shot with few-shot on Kestrel's own ticket labels.

## The exam question

Kestrel's triage service classifies tickets with Claude Haiku 5.5. QA reports that the same ticket was labelled `refund` on one run and `replacement` on the next. The team's house rule is that defective items go to `replacement`. What is the best response?

- **A.** Treat it as normal variation: add examples of the house rule, restrict output to the label set, and measure the rate over repeated runs.
- **B.** Report it as a model regression, and pin the previous Haiku snapshot in config until Anthropic confirms a fix for the labelling.
- **C.** Set `temperature` to 0 on every triage request, so sampling is switched off and the same ticket always gets the same label.
- **D.** Raise `max_tokens` and turn on extended thinking, so the model has room to reason through the house rule before it labels.

**Answer: A.** Sampling makes output vary between runs, so you measure a rate, and you teach a local convention with examples. Constraining output to the label set keeps the format fixed.

Why B fails: Treats expected behaviour as a defect. Why C fails: On API 2026-10-21, `temperature` returns a 400 on every model. Why D fails: A one-word label is not short of room, and no amount of thinking reveals a house rule nobody stated.

## What you will see

| | |
|---|---|
| Tempting design | Guess token counts from words, trust one run, and expect a prompt with no examples to know your house rules. |
| Right design | `count_tokens` before the call, `stop_reason` after it, effort set on purpose, rates over several runs, examples for your conventions. |
| Evidence | Predicted vs actual input tokens, a `max_tokens` stop, output tokens and seconds at effort low and high, distinct answers over three identical calls, and label accuracy zero-shot vs few-shot. |

## Run it

From this folder:

```bash
uv run lab.py --offline          # scripted replies: free, no sign-in
uv run lab.py                    # live: about 19 small calls on Haiku
```

Live runs need `ant auth login` once (see [the labs README](../README.md)). A live run costs about 0.2 US cents on `claude-haiku-5-5`.

## Steps

1. Run `uv run lab.py --offline` and read the five sections.
2. Run it live. In section 1, compare `count_tokens` with `usage.input_tokens`, and both with the word count. Tokens are not words.
3. Section 2: `max_tokens=24` ends the reply with `stop_reason: max_tokens`. With thinking on, you may get no text at all, because thinking spent the budget. That is a normal response, not an error.
4. Section 3: compare output tokens and seconds at `effort: low` and `high`. On a small model and a short question the gap can be small. That is the measurement telling you `low` is enough for this route.
5. Section 4: count the distinct answers. Then section 5: five tickets is too few to rank zero-shot against few-shot. What the examples reliably fix is format and your own conventions, which a model can't guess.

## Check yourself

- Why use `count_tokens` instead of counting words or using another vendor's tokenizer? *It is free, uses the model's own tokenizer, and token counts change between tokenizers. Budgets measured on an older model can be wrong on a newer one.*
- What is the difference between lower effort and fast mode? *Lower effort spends fewer tokens by being less thorough. Fast mode (`speed: "fast"`, Opus 5.5) runs the same model at the same effort with faster output, at a premium price.*

## Change one thing

Add a sixth example to `EXAMPLES`: `("The tent leaks and I want a full refund.", "replacement")`. Rerun live and watch T-206. You taught the convention with one example, without touching the instruction text.

## Files

- `lab.py`: the five experiments.
- `../kit/ccdvf.py`: shared helpers (sign-in, offline replies, cost, checks).
- `../kit/data/`: the Kestrel tickets and policy the experiments use.
