# Quick Reference: Three Agents & Their Roles

## The Multi-Agent Team

```
┌─────────────────────────────────────────────────────────────────────┐
│                    MULTI-AGENT SYSTEM                               │
│                   3 Specialized Agents                              │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────┼─────────────────────┐
        ↓                     ↓                     ↓
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  UrgencyAgent   │  │  QuantityAgent  │  │   CostAgent     │
│   🚨 WHEN       │  │   📦 HOW MUCH   │  │   💰 OPTIMIZE   │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

---

## Agent 1: UrgencyAgent 🚨

### Primary Role
**Emergency Responder** - Detects time-critical stockout situations

### Key Responsibility
**Determine WHEN to reorder** based on urgency

### Decision Criteria
```
< 2 days   → CRITICAL   (Emergency!)
< 5 days   → HIGH       (Urgent)
< 10 days  → MEDIUM     (Standard)
> 10 days  → LOW        (No action)
```

### What It Does
1. Analyzes `PredictedDaysToDepletion`
2. Classifies urgency level
3. Gets LIME explanation
4. Calculates initial quantity (30 days for CRITICAL, 20 for others)

### Example Output
```
Product: Chocolate
Status: CRITICAL
Reasoning: "🚨 EMERGENCY: Only 1.5 days until stockout!"
Quantity: 120 units
LIME: "CurrentStock: -8.7; AvgDailySales: +5.2"
```

### Key Metric
⏰ **Time to stockout** (days)

---

## Agent 2: QuantityAgent 📦

### Primary Role
**Inventory Optimizer** - Calculates economically efficient order sizes

### Key Responsibility
**Determine HOW MUCH to reorder** using EOQ formula

### Decision Criteria
```
EOQ Formula: √((2 × AnnualDemand × OrderCost) / HoldingCost)

Urgency Multipliers:
- CRITICAL: 1.5x EOQ
- HIGH:     1.3x EOQ
- MEDIUM:   1.1x EOQ
- LOW:      1.0x EOQ
```

### What It Does
1. Calculates Economic Order Quantity (EOQ)
2. Applies urgency multiplier
3. Rounds to case size (12 units)
4. Ensures minimum order (12 units)
5. Gets LIME explanation

### Example Output
```
Product: Chocolate
Status: HIGH
Reasoning: "📊 Optimal: 156 units (EOQ: 120, Urgency: HIGH)"
Quantity: 156 units (13 cases)
LIME: "AvgDailySales: +6.3; StockPercentage: -4.1"
```

### Key Metric
💰 **Total inventory cost** (ordering + holding)

---

## Agent 3: CostAgent 💰

### Primary Role
**Financial Analyst** - Optimizes for cost savings

### Key Responsibility
**Determine OPTIMAL quantity** balancing stockout vs holding costs

### Decision Criteria
```
Stockout Cost: $10 per unit per day (lost sales)
Holding Cost: $0.05 per unit per day

Target Coverage:
- CRITICAL: 45 days of inventory
- HIGH:     35 days of inventory
- MEDIUM:   30 days of inventory
```

### What It Does
1. Calculates stockout risk and cost
2. Calculates holding costs
3. Determines target inventory level
4. Calculates reorder quantity
5. Estimates cost savings
6. Gets LIME explanation

### Example Output
```
Product: Chocolate
Status: CRITICAL
Reasoning: "💵 Cost-optimized: 180 units (Est. savings: $150.00)"
Quantity: 180 units (15 cases)
LIME: "CurrentStock: -9.2; AvgDailySales: +7.1"
```

### Key Metric
💵 **Cost savings** (avoided stockout losses)

---

## How They Work Together

### Consensus Building Process

```
Step 1: All agents analyze same product independently
        ↓
        UrgencyAgent:   CRITICAL, 120 units, 0.92 confidence
        QuantityAgent:  HIGH,     156 units, 0.88 confidence
        CostAgent:      CRITICAL, 180 units, 0.85 confidence
        
Step 2: Vote on urgency level
        ↓
        CRITICAL: 2 votes (UrgencyAgent, CostAgent)
        HIGH:     1 vote  (QuantityAgent)
        → Winner: CRITICAL
        
Step 3: Weight quantities by confidence
        ↓
        (120×0.92 + 156×0.88 + 180×0.85) / (0.92+0.88+0.85) = 149 units
        
Step 4: Calculate consensus confidence
        ↓
        (0.92 + 0.88 + 0.85) / 3 = 0.883
        
Step 5: Combine reasoning
        ↓
        "UrgencyAgent: 🚨 EMERGENCY | QuantityAgent: 📊 Optimal: 156 
         | CostAgent: 💵 Cost-optimized: 180"

FINAL DECISION:
  Urgency: CRITICAL
  Quantity: 149 units
  Confidence: 0.883
  Consensus: 3/3 agents agree
```

---

## Agent Comparison Table

| Aspect | UrgencyAgent | QuantityAgent | CostAgent |
|--------|-------------|---------------|-----------|
| **Focus** | Time | Efficiency | Savings |
| **Question** | When? | How much? | Optimize? |
| **Input** | DaysToDepletion | AvgDailySales | StockoutCost |
| **Formula** | Threshold-based | EOQ | Cost-Benefit |
| **Output** | Urgency Level | Optimal Quantity | Savings Est. |
| **Priority** | Speed | Efficiency | Economics |
| **Emoji** | 🚨 | 📦 | 💰 |

---

## Example: Complete Decision Flow

### Product: Chocolate

**ML Prediction**:
```
CurrentStock: 45 units
AvgDailySales: 4 units/day
PredictedDaysToDepletion: 11.25 days
```

**Agent Analysis**:

**UrgencyAgent**:
```
Urgency: MEDIUM (11.25 days is 10-15 range)
Quantity: 80 units (20 days × 4 units/day)
Confidence: 0.89
Reasoning: "📋 MEDIUM: 11.25 days supply"
```

**QuantityAgent**:
```
EOQ: 95 units (from formula)
Multiplier: 1.1x (MEDIUM)
Quantity: 108 units (9 cases after rounding)
Confidence: 0.92
Reasoning: "📊 Optimal: 108 units (EOQ: 95, Urgency: MEDIUM)"
```

**CostAgent**:
```
Target: 120 units (30 days × 4 units/day)
Current: 45 units
Reorder: 84 units (7 cases after rounding)
Confidence: 0.87
Reasoning: "💵 Cost-optimized: 84 units (Est. savings: $45.00)"
```

**Consensus Result**:
```
Final Urgency: MEDIUM (unanimous)
Final Quantity: 92 units (weighted average)
Final Confidence: 0.893 (average)
Combined LIME: "CurrentStock: -7.2 | AvgDailySales: +5.8 | StockPercentage: -3.1"
```

**Inventory Update**:
```
StockBeforeOrder: 45 units
ReorderQuantity:  92 units
StockAfterOrder:  137 units (45 + 92)
Status: AUTO_APPROVED ✅
```

---

## Safety Features

### Negative Stock Prevention

**Agent Level**:
- UrgencyAgent: `max(1, quantity)`
- QuantityAgent: `max(12, quantity)`
- CostAgent: `max(12, quantity)`

**Coordinator Level**:
- Skips products with `CurrentStock <= 0`
- Validates stock data exists
- Logs warnings for invalid data

**Business Logic**:
- Reorders ADD to inventory (replenishment)
- No deductions from agent orders
- Sales consumption tracked separately

**Result**: CurrentStock mathematically cannot go negative

---

## Performance

### Typical Cycle (30 seconds interval)

```
Predictions Loading:      0.5-1.0s
UrgencyAgent Analysis:    0.5-0.8s
QuantityAgent Analysis:   0.6-0.9s
CostAgent Analysis:       0.5-0.8s
Consensus Building:       0.2-0.5s
Inventory Update:         0.1-0.3s
File Saves:              0.2-0.4s
────────────────────────────────
Total Cycle Time:         2.5-4.7s

Products Analyzed: 15-25 per cycle
Decisions Made:    3 per product = 45-75 total
Efficiency:        ~20 decisions/second
```

---

## Output Files

### agent_actions_with_lime.csv
**What**: Final consensus decisions with inventory tracking
**Columns**: Product, StockBeforeOrder, StockAfterOrder, UrgencyLevel, ReorderQuantity, Reasoning, LIME

### multi_agent/consensus_decisions.csv
**What**: Detailed consensus building data
**Columns**: Product, AgentVotes, CombinedReasoning, AgreementLevel

### multi_agent/agent_performance.csv
**What**: Individual agent performance metrics
**Columns**: AgentName, DecisionsMade, AvgProcessingTime

### inventory_state.csv
**What**: Current inventory snapshot
**Columns**: Product, CurrentStock, LastUpdated

---

## Quick Commands

### Monitor Decisions
```powershell
Get-Content output\agent_actions_with_lime.csv -Wait -Tail 5
```

### Check Inventory
```powershell
Import-Csv output\inventory_state.csv | Format-Table
```

### Agent Performance
```powershell
Import-Csv output\multi_agent\agent_performance.csv | Format-Table
```

### Consensus Analysis
```powershell
$consensus = Import-Csv output\multi_agent\consensus_decisions.csv
$consensus | Group-Object FinalUrgency | Select Count, Name
```

---

## Summary

**Three Agents, One Goal: Optimal Inventory Management**

- 🚨 **UrgencyAgent**: Detects emergencies (WHEN)
- 📦 **QuantityAgent**: Optimizes efficiency (HOW MUCH)
- 💰 **CostAgent**: Maximizes savings (OPTIMIZE)

**Together**: They vote, combine insights, and reach consensus for robust, explainable, autonomous decisions with complete inventory tracking and negative stock prevention.

**Result**: Intelligent inventory management with full transparency and audit trail.
