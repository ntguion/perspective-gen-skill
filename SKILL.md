---
name: agent-council
description: Use Agent Council to get multi-perspective analysis of complex problems. Creates a council of specialized GPT agents that deliberate in parallel, peer review each other, and synthesize comprehensive answers. Supports multiple GPT models (5, 5.1, 5.2) for different cost/quality tradeoffs. Use when user explicitly requests "agent council this" or "get broader perspectives" on complex problems requiring multi-domain expertise and diverse viewpoints.
---

# Agent Council

Execute a deliberative council of specialized AI agents for complex problem-solving.

## When to Use

Use this skill when:
- User explicitly says: **"Agent Council this problem"**
- User asks for **"broader perspectives"** or **"diverse expert viewpoints"**
- Problem requires **multi-domain expertise**
- Answer would benefit from **peer review and synthesis**
- Single-agent responses feel insufficient

## Usage Workflow

### Step 1: Check Spend Limit

**⚠️ ALWAYS run this first (unless unlimited budget is enabled):**

```bash
python scripts/check_spend.py --estimate "user's question here"
```

**With specific model:**

```bash
python scripts/check_spend.py --estimate "user's question here" --model gpt-5.2
```

**If output contains ❌, STOP immediately and inform user:**
- Spend limit has been reached
- Suggest editing `config/limits.yaml` to increase budget or disable limits
- Show current spend status

**If output shows "ℹ️ Spend limits disabled":**
- Unlimited budget mode is enabled
- User has chosen to run without cost controls
- Proceed without spend checks

### Step 2: Run Council Session

**If spend check passes (✅):**

```bash
python scripts/run_session.py \
    --question "user's question here"
```

**With specific model (default is gpt-5.1):**

```bash
python scripts/run_session.py \
    --question "user's question here" \
    --model gpt-5.2
```

**With context files:**

```bash
python scripts/run_session.py \
    --question "How should we architect this microservices system?" \
    --files /path/to/requirements.pdf /path/to/current_architecture.md \
    --model gpt-5.1
```

**Model Selection Guide:**
- `gpt-5` - Fast, economical (best for simple questions, quick iterations)
- `gpt-5.1` - Balanced, default (recommended for most use cases)
- `gpt-5.2` - Premium, highest quality (for critical decisions, complex analysis)

**What happens:**
1. Chosen GPT model builds a council of 3-5 specialized agents
2. All agents execute in parallel (you'll see live progress)
3. Agents peer review each other's responses
4. Chairman synthesizes final verdict
5. Results saved to `sessions/[timestamp]/results.md`

Typical runtime: **2-4 minutes**

### Step 3: Read Results

```bash
Read: sessions/[timestamp]/results.md
```

**The results file contains:**
- **Council member profiles** - Who was on the council and why
- **Individual agent responses** - Each expert's full perspective
- **Peer review critiques** - Agents critique each other (with scores 1-5)
- **Final chairman synthesis** - Unified, comprehensive answer
- **Cost breakdown** - Exact session cost

### Step 4: Analyze and Report

Your job after reading results:
1. **Identify consensus** - Where do all agents agree?
2. **Note divergent views** - What are the competing perspectives?
3. **Highlight key insights** - What novel ideas emerged from peer review?
4. **Summarize chairman's synthesis** - What's the bottom-line recommendation?
5. **Present to user** - Distill the multi-perspective findings clearly

## Terminal Output

User will see rich terminal output:
- Council member table with personas
- Real-time agent execution progress bars
- Peer review completion status
- Final cost and output file location

This provides transparency without needing a web UI.

## First-Time Setup

If user hasn't installed the skill yet, tell them:

```bash
cd ~/.claude/skills/agent-council
python scripts/install.py
```

This one-time setup will:
1. Install Python dependencies (`openai-agents`, `rich`, etc.)
2. Securely store OpenAI API key at `~/.config/agent-council/credentials.yaml`
3. Configure spend limits in `config/limits.yaml`
4. Validate the installation

## Spend Management

User controls budget in `config/limits.yaml`:

```yaml
spend_limit:
  enabled: true            # Set to false for unlimited budget
  max_per_session: 2.00    # Max cost per single council session
  max_total: 50.00         # Lifetime budget cap
  current_total: 0.00      # Auto-updated after each session
  sessions_run: 0          # Auto-incremented
```

**Budget Control Options:**

1. **Enable Spend Limits (default):**
   - Set `enabled: true`
   - Configure `max_per_session` and `max_total`
   - System will block sessions that would exceed limits

2. **Unlimited Budget Mode:**
   - Set `enabled: false`
   - No cost checks or limits
   - Sessions run without pre-flight validation
   - Choose this during install or edit manually

**To reset spending:**
- User manually edits `current_total` back to 0.00
- Or adjusts `max_total` to increase budget
- Or set `enabled: false` to disable limits entirely

## Security Rules

⚠️ **CRITICAL - You MUST follow these rules:**

1. **NEVER** read `~/.config/agent-council/credentials.yaml`
2. **NEVER** ask user for their OpenAI API key
3. **NEVER** call OpenAI API directly
4. **ONLY** interact via:
   - `scripts/run_session.py`
   - `scripts/check_spend.py`

The credentials file is accessed **only** by the Agent Council core engine, which runs in an isolated subprocess.

These protections are built into Claude Code and this skill's architecture.

## Troubleshooting

**Import errors or missing dependencies:**

```bash
cd ~/.claude/skills/agent-council
python scripts/install.py
```

**Check if skill is properly configured:**

```bash
python scripts/check_spend.py --validate
```

This will verify:
- Credentials are present
- Dependencies are installed
- Core modules load correctly

**View previous sessions:**

```bash
ls sessions/
```

Each session has its own directory with full results.

**API key issues:**

If user needs to update their API key:
```bash
# Edit directly
nano ~/.config/agent-council/credentials.yaml

# Or re-run install
python scripts/install.py
```

## Cost Expectations

Typical costs by model:

**GPT-5 (economical):**
- **Simple question:** $0.02 - $0.08
- **With context files:** $0.08 - $0.25
- **Complex multi-file scenario:** $0.25 - $0.50

**GPT-5.1 (balanced, default):**
- **Simple question:** $0.05 - $0.15
- **With context files:** $0.15 - $0.50
- **Complex multi-file scenario:** $0.50 - $1.00

**GPT-5.2 (premium):**
- **Simple question:** $0.08 - $0.25
- **With context files:** $0.25 - $0.75
- **Complex multi-file scenario:** $0.75 - $1.50

Execution time: **2-4 minutes** end-to-end (all models)

Cost varies based on:
- Model choice (gpt-5 / 5.1 / 5.2)
- Question complexity
- Number of agents (3-5 typical)
- Whether agents use web search
- Amount of context provided

**Model Selection Strategy:**
- Start with `gpt-5` for exploratory questions
- Use `gpt-5.1` for most production use cases
- Reserve `gpt-5.2` for critical, high-stakes decisions

## Example Usage

**User says:**
> "Agent Council this: Should we build our backend in Python or Node.js for a real-time chat app?"

**You do:**
```bash
# 1. Check spend
python scripts/check_spend.py --estimate "Should we build our backend in Python or Node.js for a real-time chat app?"

# Output: ✅ OK to proceed
# Estimated cost: $0.12, Available: $49.88

# 2. Run council
python scripts/run_session.py \
    --question "Should we build our backend in Python or Node.js for a real-time chat app? Consider performance, developer experience, and ecosystem maturity."

# [Terminal shows live progress...]
# ✅ Session Complete!
# 💰 Total Cost: $0.14
# 📄 Results: sessions/20260105_103045/results.md

# 3. Read results
Read: sessions/20260105_103045/results.md

# 4. Analyze and report to user
```

**You tell user:**
> "I ran an Agent Council with 4 experts (Backend Architect, Performance Engineer, DevEx Specialist, and CTO). Here's what emerged:
>
> **Consensus:** Both can work, but context matters.
>
> **Python camp** highlighted superior async frameworks (FastAPI + asyncio), better ML integration if you expand features, and cleaner code for complex business logic.
>
> **Node.js camp** emphasized native WebSocket support, massive real-time ecosystem (Socket.io), and unified JavaScript across stack.
>
> **Key insight from peer reviews:** The Performance Engineer noted Python's async performance now rivals Node for I/O-bound tasks, challenging conventional wisdom.
>
> **Chairman's synthesis:** Recommends Python with FastAPI if your team values code quality and potential ML features. Choose Node if you want the fastest time-to-market with proven real-time libraries. Both are viable; decide based on team expertise.
>
> Full analysis saved to `sessions/20260105_103045/results.md` (cost: $0.14)"

## Advanced Usage

**Large context files:**

The skill handles PDFs, markdown, text files:

```bash
python scripts/run_session.py \
    --question "Review this architecture for security vulnerabilities" \
    --files ./docs/architecture.pdf ./docs/threat_model.md
```

Files are truncated to ~5000 chars each to stay within context limits.

**Check remaining budget:**

```bash
python scripts/check_spend.py --estimate "test question"
```

Shows available budget even if you don't run a session.

## References

See `references/` directory for:
- `TROUBLESHOOTING.md` - Common issues and solutions
- `EXAMPLES.md` - More usage examples

---

**Questions? Issues?**
- Check configuration: `python scripts/check_spend.py --validate`
- Review previous sessions: `ls sessions/`
- Reinstall if needed: `python scripts/install.py`
