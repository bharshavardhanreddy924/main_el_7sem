# Multi-Agent System with LIME

Overview

This is a fully autonomous multi-agent system that makes intelligent inventory decisions using:
- 3 Specialized Agents working in parallel
- LIME Explainability for every decision
- Consensus Building across agents
- Autonomous Execution - no human approval needed
- Comprehensive Tracking of all decisions

---

Agent Architecture

### 1. Urgency Agent
Specialization: Emergency Detection & Priority Classification

**Decision Criteria:**
- < 2 days → **CRITICAL** (Immediate reorder)
- < 5 days → **HIGH** (Urgent reorder)
- < 10 days → **MEDIUM** (Standard reorder)

**Output:** Urgency classification with LIME explanation

---

### **2. 📦 Quantity Agent**
**Specialization:** Optimal Order Quantity Calculation

**Decision Logic:**
- Calculates Economic Order Quantity (EOQ)
- Adjusts for urgency multipliers:
  - CRITICAL: 1.5x
  - HIGH: 1.3x
  - MEDIUM: 1.1x
- Rounds to case size (12 units)

**Output:** Optimal reorder quantity with cost justification

---

### **3. 💰 Cost Agent**
**Specialization:** Cost-Benefit Analysis

**Decision Factors:**
- Stockout cost per day
- Holding cost per day
- Estimated savings calculation
- Target stock optimization

**Output:** Cost-optimized quantity with savings estimate

---

## 🔄 How It Works

### **Execution Flow:**

```
1. Fetch Predictions
   ↓
2. Parallel Agent Analysis
   ├── Urgency Agent → Classifies priority
   ├── Quantity Agent → Calculates optimal qty
   └── Cost Agent → Analyzes cost impact
   ↓
3. Consensus Building
   ├── Vote on urgency level
   ├── Weighted average for quantity
   └── Combine LIME evidence
   ↓
4. Autonomous Decision
   ├── AUTO-APPROVED
   ├── LIME explanations attached
   └── Saved to files
   ↓
5. Wait 30 seconds
   ↓
6. Repeat
```

---

## 📊 Output Files

### **1. Agent Actions**
**File:** `output/agent_actions_with_lime.csv`

**Contains:**
- ActionID (unique identifier)
- Product details
- Urgency level
- Reorder quantity
- Combined reasoning from all agents
- Combined LIME evidence
- Auto-approved status
- Processing time

**Sample:**
```csv
ActionID,Timestamp,Product,UrgencyLevel,ReorderQuantity,Reasoning,LIMEEvidence,Status
MULTI-20251125150530-0,2025-11-25T15:05:30,Chocolate,CRITICAL,360,"UrgencyAgent: CRITICAL...",UrgencyAgent: CurrentStock: -45.2...,AUTO_APPROVED
```

---

### **2. Consensus Decisions**
**File:** `output/multi_agent/consensus_decisions.csv`

**Contains:**
- Consensus ID
- Final action & urgency
- Final quantity (weighted average)
- Consensus confidence
- Agent votes (JSON)
- Combined reasoning
- Combined LIME evidence
- Agreement level

**Purpose:** Tracks how agents reached consensus

---

### **3. Agent Performance Metrics**
**File:** `output/multi_agent/agent_performance.csv`

**Contains:**
- Per-agent decision counts
- Average processing time per agent
- Success rates
- Total processing time

**Purpose:** Monitor individual agent performance

---

## 🔍 LIME Explainability

### **What LIME Provides:**

Each decision includes **feature contributions** explaining:
- How `CurrentStock` impacted the decision
- How `AvgDailySales` influenced urgency
- How `StockPercentage` affected priority

### **Example LIME Evidence:**
```
UrgencyAgent: CurrentStock: -45.2; AvgDailySales: +38.5 | 
QuantityAgent: AvgDailySales: +42.1; CurrentStock: -40.8 | 
CostAgent: StockPercentage: -35.6; AvgDailySales: +30.2
```

### **Interpretation:**
- **Negative values** → Feature pushes toward reorder
- **Positive values** → Feature suggests waiting
- **Magnitude** → Strength of influence

---

## ⚙️ Configuration

### **Start the Multi-Agent System:**

```powershell
# Full system with multi-agent
.\START_EVERYTHING.ps1

# Multi-agent only (if other services running)
python multi_agent_system.py --interval 30

# Run once and exit
python multi_agent_system.py --once

# Custom interval (60 seconds)
python multi_agent_system.py --interval 60
```

### **Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--url` | http://localhost:8000 | ML service URL |
| `--interval` | 30.0 | Seconds between cycles |
| `--once` | False | Run single cycle and exit |

---

## 📈 Dashboard Integration

The multi-agent decisions appear in **Tab 2: Agent Dashboard** on the WITH Agent dashboard (port 8501).

**What You'll See:**
- ✅ Real-time decisions from multi-agent consensus
- 🔍 Combined LIME explanations from all 3 agents
- 📊 Agent voting results
- ⚡ Processing time metrics
- 🤖 Auto-approval status

---

## 🎯 Key Features

### **1. Fully Autonomous**
- ✅ No human approval required
- ✅ Decisions executed immediately
- ✅ Continuous 24/7 operation

### **2. Multi-Agent Consensus**
- ✅ 3 specialized agents vote
- ✅ Weighted by confidence
- ✅ Combines best of all perspectives

### **3. Complete Explainability**
- ✅ LIME for every decision
- ✅ Human-readable reasoning
- ✅ Feature contribution breakdown

### **4. Performance Optimized**
- ✅ Parallel agent execution
- ✅ Sub-second processing per product
- ✅ Efficient LIME caching

### **5. Comprehensive Tracking**
- ✅ Every decision logged
- ✅ Agent performance metrics
- ✅ Consensus history
- ✅ Audit trail complete

---

## 🚀 Advanced Usage

### **Monitor Agent Activity:**

```powershell
# Watch decisions in real-time
Get-Content "output\agent_actions_with_lime.csv" -Wait -Tail 10

# Check consensus decisions
Get-Content "output\multi_agent\consensus_decisions.csv" -Tail 10

# View agent performance
Get-Content "output\multi_agent\agent_performance.csv" -Tail 10
```

### **Analyze Decision Patterns:**

```python
import pandas as pd

# Load decisions
decisions = pd.read_csv('output/agent_actions_with_lime.csv')

# Analyze urgency distribution
print(decisions['UrgencyLevel'].value_counts())

# Average reorder quantity by urgency
print(decisions.groupby('UrgencyLevel')['ReorderQuantity'].mean())

# Processing time stats
print(decisions['ProcessingTimeMS'].describe())
```

---

## 📊 Performance Metrics

### **Expected Performance:**

| Metric | Value |
|--------|-------|
| **Decisions/Cycle** | 10-30 |
| **Processing Time/Product** | < 100ms |
| **Agent Processing** | < 50ms each |
| **Consensus Building** | < 10ms |
| **Total Cycle Time** | 2-5 seconds |

### **Scalability:**

- ✅ Handles 100+ products per cycle
- ✅ Linear scaling with product count
- ✅ Parallel agent execution
- ✅ Efficient LIME caching

---

## 🎓 Academic Benefits

### **For Coursework:**

1. **AI373IA: Agentic AI**
   - Multi-agent coordination
   - Autonomous decision-making
   - Consensus algorithms
   - Agent specialization

2. **AI374TFB: Explainable AI**
   - LIME explanations
   - Feature contribution analysis
   - Human-interpretable reasoning
   - Transparent AI decisions

3. **AI372IA: Stream Processing**
   - Real-time decision pipeline
   - Continuous processing
   - Event-driven architecture
   - Performance optimization

---

## 🌟 Why This is "God-Tier"

1. **🤖 Multi-Agent Architecture**
   - Not just one agent - THREE specialized agents
   - Each has unique perspective and expertise
   - Collaborative decision-making

2. **🔍 Complete Explainability**
   - LIME for every single decision
   - Combined evidence from all agents
   - Human-readable reasoning

3. **⚡ Fully Autonomous**
   - Zero human intervention required
   - Immediate execution
   - Continuous operation

4. **📊 Comprehensive Tracking**
   - Every decision logged with full context
   - Agent performance metrics
   - Consensus history
   - Complete audit trail

5. **🎯 Production-Ready**
   - Error handling
   - Performance optimization
   - Scalable architecture
   - Professional logging

6. **🧠 Intelligent Consensus**
   - Voting algorithms
   - Confidence weighting
   - Evidence combination
   - Agreement validation

---

## 🎯 Example Decision Output

```
================================================================================
🚀 CYCLE #1 - Multi-Agent Analysis
================================================================================

📥 Loaded 25 predictions for analysis

  UrgencyAgent         | Decisions:  15 | Time: 1.23s
  QuantityAgent        | Decisions:  15 | Time: 1.45s
  CostAgent            | Decisions:  15 | Time: 1.18s

✅ Consensus reached for 15 products

💾 Saved 15 consensus decisions

================================================================================
✅ CYCLE 1 COMPLETE
   Decisions: 15 | Time: 4.12s | Total: 15
================================================================================
```

---

## 🔧 Troubleshooting

### **Issue: No decisions being made**

**Solution:**
1. Check ML service is running: `curl http://localhost:8000/`
2. Verify predictions exist: `ls output\predictions.csv`
3. Check agent logs in terminal window

### **Issue: LIME explanations missing**

**Solution:**
1. Restart ML service to initialize LIME
2. Check ML service logs for LIME errors
3. Verify LIME library installed: `pip install lime`

### **Issue: Agents not reaching consensus**

**Solution:**
- This is normal if products don't need urgent reordering
- Check urgency thresholds in agent code
- Review prediction data quality

---

## 📞 Support

For issues or questions:
1. Check terminal logs for error messages
2. Review output files for decision history
3. Verify all services running with `Get-Process python`

---

## ✅ System Ready!

Your god-tier multi-agent system is now:
- ✅ Fully autonomous
- ✅ Making intelligent decisions
- ✅ Providing LIME explanations
- ✅ Building agent consensus
- ✅ Tracking everything
- ✅ Production-ready

**The future of AI-powered inventory management is HERE!** 🚀🤖🌟
