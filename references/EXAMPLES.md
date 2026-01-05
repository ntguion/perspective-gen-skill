# Agent Council - Usage Examples

Real-world examples of using the Agent Council skill effectively.

## Example 1: Technical Architecture Decision

**User asks:**
> "Should we use microservices or a monolith for our e-commerce platform?"

**Claude runs:**
```bash
python scripts/check_spend.py --estimate "Should we use microservices or a monolith for our e-commerce platform?"
# ✅ OK to proceed ($0.15 estimated)

python scripts/run_session.py \
    --question "Should we use microservices or a monolith for our e-commerce platform? Consider: team size (5 devs), expected scale (100k users year 1), budget constraints, and deployment complexity."
```

**Council created:**
1. **Senior Architect** - Enterprise systems expert, pragmatic
2. **DevOps Engineer** - Infrastructure and deployment specialist
3. **Startup CTO** - Bias toward speed and simplicity
4. **Platform Engineer** - Scalability and performance focus

**Key findings:**
- Consensus: Start with modular monolith
- Dissent: Platform Engineer pushed for event-driven microservices
- Peer review insight: DevOps Engineer noted operational overhead of microservices would slow 5-person team
- Chairman synthesis: Modular monolith with clear bounded contexts, plan migration to microservices at 50k+ users

**Cost:** $0.18

---

## Example 2: Product Strategy

**User asks:**
> "Agent Council this: Should we pivot from B2C to B2B SaaS?"

**Claude runs:**
```bash
python scripts/run_session.py \
    --question "Should our consumer app pivot to B2B SaaS? Current: 10k users, $2 MRR, slow growth. B2B opportunity: enterprise prospects asking for white-label version."
```

**Council created:**
1. **Growth Strategist** - User acquisition and retention expert
2. **Sales Leader** - B2B enterprise sales background
3. **Product Manager** - Customer research and validation focus
4. **Financial Analyst** - Unit economics and burn rate specialist

**Key findings:**
- Split decision: 2 for pivot, 2 against
- Pro-pivot: Higher ACV, predictable revenue, less churn
- Anti-pivot: Abandons existing users, unproven B2B fit, long sales cycles
- Peer review insight: Financial Analyst showed pivot requires 18-month runway
- Chairman synthesis: Don't pivot - instead launch B2B as separate SKU, test with 5 pilot customers, keep B2C running

**Cost:** $0.22

---

## Example 3: Code Review with Context

**User asks:**
> "Review this API design for security issues"

**Claude runs:**
```bash
python scripts/run_session.py \
    --question "Review this REST API design for security vulnerabilities, scalability issues, and best practice violations" \
    --files ./api_spec.md ./auth_flow.pdf
```

**Council created:**
1. **Security Engineer** - OWASP expert, penetration tester background
2. **API Architect** - REST/GraphQL design patterns specialist
3. **Backend Engineer** - Performance and database optimization focus

**Key findings:**
- Critical: Missing rate limiting (Security Engineer)
- Critical: JWT tokens never expire (Security Engineer)
- Warning: N+1 query problem in nested resources (Backend Engineer)
- Suggestion: Consider pagination for list endpoints (API Architect)
- Peer review: All agreed on JWT expiry as highest priority
- Chairman synthesis: Prioritized list of 8 fixes with security issues first

**Cost:** $0.35 (higher due to file context)

---

## Example 4: Business Model Analysis

**User asks:**
> "Analyze freemium vs paid-only pricing for our dev tool"

**Claude runs:**
```bash
python scripts/run_session.py \
    --question "Should we use freemium or paid-only pricing for our developer productivity CLI tool? Consider: OSS alternative exists, target market is indie devs + enterprises, tool saves ~5hrs/week"
```

**Council created:**
1. **Pricing Strategist** - SaaS monetization expert
2. **Developer Advocate** - Open source community background
3. **Growth Marketer** - PLG (product-led growth) specialist
4. **Enterprise Sales Rep** - B2B closing focus

**Key findings:**
- Consensus: Freemium required given OSS alternative
- Debate: Where to draw free/paid line
- Growth Marketer: "Free tier is your marketing budget"
- Enterprise Rep: "Free users poison sales pipeline"
- Peer review insight: Developer Advocate noted freemium builds community which drives enterprise adoption
- Chairman synthesis: Freemium with generous free tier (unlimited personal use), paid tiers for team features and enterprise support. OSS alternative actually validates market.

**Cost:** $0.19

---

## Example 5: Incident Post-Mortem

**User asks:**
> "Agent Council this: What went wrong in our database outage yesterday?"

**Claude runs:**
```bash
python scripts/run_session.py \
    --question "Analyze database outage root cause and prevention. Facts: Postgres master went down at 2AM, replica promotion failed, 4hr downtime, impacted 50k users, no automatic failover" \
    --files ./incident_timeline.md ./db_config.txt
```

**Council created:**
1. **Database SRE** - Postgres expert, HA specialist
2. **Infrastructure Engineer** - Cloud architecture focus
3. **Incident Commander** - Post-mortem and process expert
4. **CTO** - Risk management perspective

**Key findings:**
- Root cause consensus: Replica lag + failed promotion script
- Contributing factors: No automated failover, insufficient monitoring
- Database SRE: Sync replication would prevent this
- Infrastructure Engineer: Multi-AZ deployment reduces blast radius
- Incident Commander: Missing runbooks delayed recovery
- Peer reviews: All agreed runbooks were critical gap
- Chairman synthesis: 5 immediate actions (runbooks, monitoring alerts) + 3 long-term improvements (sync replication, auto-failover, chaos engineering)

**Cost:** $0.41

---

## Example 6: Simple Technical Question

**User asks:**
> "Which database should I use for real-time analytics?"

**Not a good fit for Agent Council!**

**Why:**
- Question is too simple
- Single expert could answer
- Doesn't need peer review
- Would waste money on unnecessary perspectives

**Better approach:**
Just answer directly or use web search. Save Agent Council for genuinely complex, multi-faceted problems.

---

## When to Use Agent Council

**Good use cases:**
✅ Architecture decisions with trade-offs
✅ Strategic pivots or major changes
✅ Code/design reviews needing multiple perspectives
✅ Post-mortems requiring root cause analysis
✅ Pricing or business model decisions
✅ Complex technical problems with no obvious answer

**Bad use cases:**
❌ Simple factual questions ("What is Docker?")
❌ Implementation details ("How do I use Array.map?")
❌ Debugging specific code issues
❌ Questions with clear documentation
❌ Anything a single expert could easily answer

**Rule of thumb:**
If you're genuinely uncertain and would benefit from diverse expert opinions, use Agent Council. If you just need information or implementation help, use regular research or coding.

---

## Tips for Better Results

### 1. Be Specific
**Bad:** "Should we use Kubernetes?"
**Good:** "Should we use Kubernetes for our 3-service app with 5 devs, targeting 10k users? Consider operational overhead vs scaling benefits."

### 2. Provide Context
**Bad:** "Review this code"
**Good:** "Review this authentication code for security issues" --files auth.py requirements.txt

### 3. Frame the Trade-offs
**Bad:** "What's the best database?"
**Good:** "Choose between Postgres and MongoDB for our social network. Priority: complex queries > horizontal scaling"

### 4. Include Constraints
Always mention:
- Team size and skills
- Budget limitations
- Timeline pressures
- Scale expectations
- Technical constraints

### 5. Let Council Debate
Don't over-constrain. Let agents disagree - that's where insights emerge.

---

## Cost Optimization

**To reduce costs:**
1. Disable web search if not needed (edit council manually)
2. Keep context files small (<5k chars each)
3. Ask focused questions, not open-ended explorations
4. Combine related questions into one session

**Typical costs:**
- Simple decision: $0.10 - $0.20
- Medium complexity: $0.20 - $0.40
- Complex with files: $0.40 - $0.80

---

## Advanced: Editing the Council

Currently, councils are auto-generated and executed as-is. Future versions may support:
- Adding specialized agents
- Removing redundant perspectives
- Adjusting reasoning effort per agent

For now, trust GPT-5.1's council design - it's quite good at selecting relevant experts.
