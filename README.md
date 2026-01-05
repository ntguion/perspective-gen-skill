# Agent Council Skill

A Claude Code skill that enables multi-perspective analysis through deliberative AI agent councils.

## What This Does

When facing complex problems requiring diverse expert viewpoints, this skill:
1. Builds a council of 3-5 specialized GPT-5.1 agents
2. Executes all agents in parallel
3. Facilitates peer review between agents
4. Synthesizes a comprehensive final answer via chairman agent

All in a beautiful CLI interface with **no web server, no database, just pure Python**.

## Installation

```bash
cd ~/.claude/skills/agent-council
python scripts/install.py
```

This one-time setup:
- Installs dependencies
- Securely stores your OpenAI API key
- Configures spend limits

## Usage (for Claude)

When user says "Agent Council this problem", Claude should:

```bash
# 1. Check spend limit
python scripts/check_spend.py --estimate "user's question"

# 2. Run council (if spend check passes)
python scripts/run_session.py --question "user's question"

# 3. Read results
Read: sessions/[timestamp]/results.md

# 4. Summarize findings for user
```

See `SKILL.md` for complete instructions.

## Security Model

**API Key Protection:**
- Stored at `~/.config/agent-council/credentials.yaml`
- **Outside** the skill directory
- Claude Code **cannot** access this location
- Only the core engine (subprocess) reads it

**Spend Limits:**
- Pre-flight validation before every session
- Hard-coded checks Claude must respect
- Configurable per-session and lifetime limits

## Architecture

```
agent-council/
├── SKILL.md                 # Instructions for Claude
├── scripts/
│   ├── install.py          # One-time setup
│   ├── check_spend.py      # Pre-flight validation
│   └── run_session.py      # Main entry point
├── core/                    # Simplified Agent Council engine
│   ├── credentials.py      # Secure API key loading
│   ├── agent_builder.py    # Agent SDK initialization
│   ├── council.py          # Main execution logic
│   ├── config.py           # Configuration classes
│   └── cost_tracking.py    # Cost estimation
├── config/
│   └── limits.yaml         # Spend limits (user editable)
├── sessions/               # Output directory
│   └── [timestamp]/
│       ├── results.md      # Main output
│       └── full_transcript.json
└── references/             # Documentation
    ├── TROUBLESHOOTING.md
    └── EXAMPLES.md
```

## Key Features

✅ **CLI-only** - No web server, no database, just Python
✅ **Secure** - API key outside skill directory, never exposed
✅ **Spend-safe** - Hard limits enforced before execution
✅ **Rich UI** - Beautiful terminal output with progress bars
✅ **Full pipeline** - Build → Execute → Review → Synthesize
✅ **Cost tracking** - Precise token usage and cost breakdown
✅ **Self-contained** - All dependencies bundled

## Example Output

```
🚀 Agent Council Session
Session ID: 20260105_103045

Question: Should we use microservices or monolith?

═══════════════════════════════════════════════════════

Step 1/5: Building council of experts...

Proposed Council
┏━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ # ┃ Agent              ┃ Persona                  ┃ Tools    ┃
┡━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ 1 │ Senior Architect   │ 20 years enterprise...  │ 🌐 Web   │
│ 2 │ DevOps Engineer    │ Infrastructure expert... │ 🌐 Web   │
│ 3 │ Startup CTO        │ Speed-focused pragm...   │ -        │
│ 4 │ Platform Engineer  │ Scalability special...   │ 🌐 Web   │
└───┴────────────────────┴──────────────────────────┴──────────┘

Step 2/5: Executing agents in parallel...
⠹ Senior Architect      ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%
✓ DevOps Engineer       ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%
✓ Startup CTO          ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%
✓ Platform Engineer    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100%

Step 3/5: Running peer reviews...
✓ Generated 4 peer reviews

Step 4/5: Chairman synthesizing final verdict...
✓ Final synthesis complete

Step 5/5: Saving results...

══════════════════════════════════════════════════════════════════
✅ Session Complete!
💰 Total Cost: $0.18
📄 Results: sessions/20260105_103045/results.md
══════════════════════════════════════════════════════════════════
```

## Cost Management

Default limits:
- $2.00 per session
- $50.00 lifetime total

Edit `config/limits.yaml` to adjust.

Typical costs:
- Simple question: $0.05 - $0.15
- Medium complexity: $0.15 - $0.35
- Complex with files: $0.35 - $0.80

## Troubleshooting

See `references/TROUBLESHOOTING.md` for common issues.

Quick validation:
```bash
python scripts/check_spend.py --validate
```

## Dependencies

- Python 3.9+
- openai-agents
- rich
- pyyaml
- pydantic
- tiktoken

All installed automatically by `scripts/install.py`.

## Design Principles

1. **Security First** - API key never exposed to Claude
2. **Spend Safety** - Hard limits enforced pre-flight
3. **Simplicity** - CLI-only, no server/database complexity
4. **Transparency** - Rich terminal UI shows everything
5. **Self-Contained** - Everything needed is bundled

## License

MIT License - Part of the Agent Council project

## Credits

Based on [Agent Council](https://github.com/nguion/agent_council) by nguion.
Simplified and packaged as a Claude Code skill.
