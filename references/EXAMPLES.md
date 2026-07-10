# Agent Council Examples

These examples use synthetic questions and do not imply a particular result, cost, or runtime.

## Architecture Tradeoff

```bash
python scripts/run_session.py \
  --question "For a five-person team, compare a modular monolith with microservices. Address delivery speed, operational burden, scaling triggers, and migration options." \
  --model gpt-5.6-sol
```

Useful output should distinguish near-term delivery needs from future scaling assumptions and identify what evidence would change the recommendation.

## Question File for Sensitive Text

Create an ignored or temporary UTF-8 file containing the question, then run:

```bash
python scripts/run_session.py \
  --question-file /tmp/council-question.txt \
  --model gpt-5.6-terra
```

This keeps the question itself out of the command line. The question and responses are still sent to the OpenAI API and saved in the local session transcript.

## Text Context

```bash
python scripts/run_session.py \
  --question "Identify the most important design risks and propose a validation plan." \
  --files ./requirements.md ./constraints.yaml \
  --model gpt-5.6-sol
```

Only supported UTF-8 text formats are accepted. Context is bounded and may be truncated; the result should not claim to have reviewed omitted content.

## Lower-Cost Exploration

```bash
python scripts/check_spend.py \
  --estimate "Generate competing explanations for this product metric change." \
  --model gpt-5.6-luna

python scripts/run_session.py \
  --question "Generate competing explanations for this product metric change and list the evidence needed to distinguish them." \
  --model gpt-5.6-luna
```

The runner repeats the spend check before starting the paid session.

## Reading the Result

The runner prints a path similar to:

```text
sessions/20260710_103045_123456/results.md
```

When presenting the result, separate consensus, disagreement, evidence, uncertainty, and next actions. Do not treat the final synthesis as independently verified.
