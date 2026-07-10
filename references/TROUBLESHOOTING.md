# Agent Council Troubleshooting

## Python Version Error

The supported baseline is Python 3.11.

```bash
python --version
```

Create a new environment with Python 3.11 or 3.13, activate it, and rerun:

```bash
python scripts/install.py
```

## Missing Dependency

With the intended virtual environment active:

```bash
python -m pip install -r requirements.txt
python scripts/run_session.py --help
```

For development checks:

```bash
python -m pip install -r requirements-dev.txt
ruff check .
pytest
```

## Missing Credential or Spend Configuration

Run the installer:

```bash
python scripts/install.py
```

Do not paste an API key into chat or pass it on the command line. The installer hides key entry and creates the credential file at `~/.config/agent-council/credentials.yaml`.

Validate the presence of configuration and imports without reading the key:

```bash
python scripts/check_spend.py --validate
```

## GPT-5.6 Access Error

GPT-5.6 Sol, Terra, and Luna are currently limited-preview models. A valid API key may belong to a project without access.

Confirm the selected project is approved for the preview. If it is not, stop; do not silently substitute another model because model quality, latency, and price differ.

## Spend Check Blocks the Run

The runner blocks a session when its buffered estimate exceeds `max_per_session` or the remaining `max_total` budget in `config/limits.yaml`.

Review the estimate:

```bash
python scripts/check_spend.py \
  --estimate "your question" \
  --model gpt-5.6-sol
```

Change the ignored local limits only with the user's approval. The API dashboard is authoritative for billed usage.

## Unsupported Context File

Supported context formats are `.txt`, `.md`, `.json`, `.yaml`, `.yml`, and `.csv`, encoded as UTF-8.

PDFs, presentations, images, audio, and other binary formats must be converted to a supported text representation before use. Each file and the combined context are truncated to documented bounds.

## Session Output Location

Successful sessions are stored under the repository's `sessions/` directory, regardless of the shell's current directory. The runner prints the exact `results.md` path.

If a run fails before the session starts, no paid request should be made. Partial API-stage failures may not produce a complete result file.

## Cost Differs From the API Dashboard

The local ledger uses standard GPT-5.6 text-token rates dated 2026-07-10. It does not include web-search fees, priority processing, cached-input discounts, cache-write premiums, or other billing modifiers.

Use the OpenAI API dashboard as the source of truth.

## Results Are Weak or Repetitive

- Make the question specific about the decision, constraints, and evidence required.
- Provide concise supported text context.
- Ask for perspectives that genuinely differ in assumptions or incentives.
- Treat consensus as a signal to inspect, not proof.
- Verify important claims outside the council before acting.
