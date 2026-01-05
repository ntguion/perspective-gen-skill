# Agent Council Troubleshooting Guide

## Common Issues and Solutions

### Installation Problems

#### "Python 3.9+ required"
**Problem:** Your Python version is too old.

**Solution:**
```bash
# Check your version
python3 --version

# Install Python 3.9+ from python.org or use pyenv
pyenv install 3.11
pyenv global 3.11
```

#### "Failed to install dependencies"
**Problem:** pip installation failed.

**Solution:**
```bash
# Upgrade pip first
python3 -m pip install --upgrade pip

# Try installing dependencies manually
pip install openai-agents rich pyyaml pydantic tiktoken

# Then re-run install
python scripts/install.py
```

#### "API key validation failed"
**Problem:** OpenAI API key is invalid or has no credits.

**Solution:**
1. Check your API key at https://platform.openai.com/api-keys
2. Verify you have credits: https://platform.openai.com/account/billing
3. Make sure key starts with `sk-`
4. Re-run installation with correct key

---

### Runtime Errors

#### "Credentials file not found"
**Problem:** Skill not installed or credentials deleted.

**Solution:**
```bash
cd ~/.claude/skills/agent-council
python scripts/install.py
```

#### "Agent execution failed"
**Problem:** OpenAI API error during council execution.

**Solution:**
1. Check API status: https://status.openai.com/
2. Verify API key is still valid:
   ```bash
   cat ~/.config/agent-council/credentials.yaml
   ```
3. Check if you hit rate limits (wait and retry)
4. Ensure you have sufficient credits

#### "Import Error: agents package not found"
**Problem:** openai-agents SDK not installed.

**Solution:**
```bash
pip install openai-agents

# Or re-run full install
python scripts/install.py
```

#### "JSON Parse Error in Council Builder"
**Problem:** GPT-5.1 returned malformed JSON.

**Solution:**
- This is usually transient - just retry
- The skill has built-in retry logic
- If persistent, may indicate API issues

---

### Spend Limit Issues

#### "LIMIT EXCEEDED - Per-Session"
**Problem:** Estimated cost exceeds per-session limit.

**Solution:**
Edit `config/limits.yaml` and increase `max_per_session`:
```yaml
spend_limit:
  max_per_session: 5.00  # Increase this
```

#### "BUDGET EXCEEDED - Lifetime Total"
**Problem:** You've used your full budget.

**Solution:**
Reset or increase budget in `config/limits.yaml`:
```yaml
spend_limit:
  max_total: 100.00      # Increase budget
  current_total: 0.00    # Or reset to 0
  last_reset: "2026-01-05"  # Update date
```

---

### File Issues

#### "Could not read context file"
**Problem:** File path is invalid or file is unreadable.

**Solution:**
1. Check file exists:
   ```bash
   ls -la /path/to/file.pdf
   ```
2. Ensure absolute path (not relative)
3. Check file permissions (should be readable)

#### "Sessions directory not found"
**Problem:** First run, sessions directory doesn't exist yet.

**Solution:**
- This is normal - directory is created automatically
- Check after first successful run:
  ```bash
  ls sessions/
  ```

---

### Configuration Issues

#### "Spend limits file not found"
**Problem:** limits.yaml missing.

**Solution:**
```bash
# Copy example
cp config/limits.yaml.example config/limits.yaml

# Or re-run install
python scripts/install.py
```

#### "Failed to load spend limits"
**Problem:** limits.yaml is malformed.

**Solution:**
```bash
# Validate YAML syntax
python3 -c "import yaml; yaml.safe_load(open('config/limits.yaml'))"

# If error, restore from example
cp config/limits.yaml.example config/limits.yaml
```

---

### Performance Issues

#### "Session taking too long"
**Problem:** Execution is slow.

**Possible causes:**
- Agents using web search (adds 30-60s per agent)
- Complex question requiring deep reasoning
- API rate limiting or slowness

**Solutions:**
- This is normal - councils take 2-4 minutes
- Web search agents are slower but more accurate
- Be patient - parallel execution helps

#### "High costs"
**Problem:** Sessions cost more than expected.

**Solutions:**
1. Review question complexity - simpler questions cost less
2. Reduce context files - each file adds tokens
3. Check if agents need web search - disable if not needed
4. Set tighter spend limits in config/limits.yaml

---

### Validation

**To check if everything is working:**

```bash
python scripts/check_spend.py --validate
```

This verifies:
- ✅ Credentials exist
- ✅ Spend limits configured
- ✅ Dependencies installed
- ✅ Core modules load

If any check fails, re-run installation.

---

### Getting Help

**Check session logs:**
```bash
ls sessions/
cat sessions/[session_id]/full_transcript.json
```

**View cost breakdown:**
```bash
cat sessions/[session_id]/cost_breakdown.txt
```

**Test with simple question:**
```bash
python scripts/run_session.py \
    --question "What is 2+2?"
```

If this works, your setup is fine - the issue may be with specific questions or files.

---

### Nuclear Option: Fresh Install

If nothing works, start fresh:

```bash
# 1. Remove old installation
rm -rf ~/.config/agent-council
rm -rf config/limits.yaml

# 2. Reinstall dependencies
pip uninstall -y openai-agents rich pyyaml pydantic tiktoken
pip install openai-agents rich pyyaml pydantic tiktoken

# 3. Run install
python scripts/install.py

# 4. Validate
python scripts/check_spend.py --validate
```
