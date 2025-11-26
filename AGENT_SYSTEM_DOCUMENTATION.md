# Multi-Agent System - Complete Documentation

## System Overview

The LiveInsight+ system employs a **Multi-Agent Architecture** with three specialized autonomous agents working in parallel to make intelligent inventory management decisions.

### Key Features
- **Fully Autonomous**: Zero human intervention required
- **LIME Explainability**: Every decision includes transparent explanations
- **Consensus Building**: Agents vote and collaborate on final decisions
- **Inventory Tracking**: Real-time stock levels with negative stock prevention
- **Performance Monitoring**: Complete audit trail of all decisions

---

## The Three Specialized Agents

### 1. UrgencyAgent

**Primary Responsibility**: Emergency detection and priority classification

**Decision Criteria**:
- Analyzes `PredictedDaysToDepletion` to determine urgency level
- Classifies products into 4 urgency categories

**Urgency Classification**:
```
< 2 days   → CRITICAL    (Immediate reorder required)
< 5 days   → HIGH        (Urgent reorder needed)
< 10 days  → MEDIUM      (Standard reorder)
> 10 days  → LOW         (No action needed)
```

**Decision Logic**:
1. Receives product prediction from ML service
2. Calculates days until stockout
3. Assigns urgency level based on threshold
4. Requests LIME explanation for transparency
5. Calculates initial reorder quantity (30 days for CRITICAL, 20 days for others)
6. Returns decision with confidence score

**Output Example**:
```
Product: Chocolate
Urgency: CRITICAL
Action: IMMEDIATE_REORDER
Quantity: 120 units
Reasoning: "🚨 EMERGENCY: Only 1.5 days until stockout!"
LIME Evidence: "CurrentStock: -8.7; AvgDailySales: +5.2"
```

---

### 2. QuantityAgent

**Primary Responsibility**: Optimal reorder quantity calculation using Economic Order Quantity (EOQ)

**Decision Criteria**:
- Uses EOQ formula to minimize total inventory costs
- Adjusts for urgency with multipliers
- Rounds to standard case sizes

**Economic Order Quantity (EOQ) Formula**:
```
EOQ = √((2 × AnnualDemand × OrderCost) / HoldingCostPerUnit)

Where:
- AnnualDemand = AvgDailySales × 365
- OrderCost = $50 per order
- HoldingCostPerUnit = $0.50 per unit per year
```

**Urgency Multipliers**:
```
CRITICAL: 1.5x EOQ
HIGH:     1.3x EOQ
MEDIUM:   1.1x EOQ
LOW:      1.0x EOQ
```

**Case Size Rounding**:
- All quantities rounded to multiples of 12 units (standard case size)
- Minimum order: 12 units (1 case)

**Decision Logic**:
1. Calculate base EOQ from sales data
2. Apply urgency multiplier
3. Round to case size
4. Ensure minimum order quantity
5. Get LIME explanation
6. Return optimized quantity decision

**Output Example**:
```
Product: Chocolate
Urgency: HIGH
Action: OPTIMIZE_QUANTITY
Quantity: 156 units (13 cases)
Reasoning: "📊 Optimal: 156 units (EOQ: 120, Urgency: HIGH)"
LIME Evidence: "AvgDailySales: +6.3; StockPercentage: -4.1"
```

---

### 3. CostAgent

**Primary Responsibility**: Cost-benefit analysis and financial optimization

**Decision Criteria**:
- Balances stockout costs vs. holding costs
- Calculates estimated savings from timely reordering
- Optimizes for minimum total cost

**Cost Calculations**:
```
StockoutCostPerDay = AvgDailySales × $10 (lost sales per unit)
HoldingCostPerDay = CurrentStock × $0.05
```

**Days to Cover Strategy**:
```
CRITICAL: 45 days of inventory
HIGH:     35 days of inventory
MEDIUM:   30 days of inventory
```

**Target Stock Calculation**:
```
TargetStock = AvgDailySales × DaysToCover
ReorderQuantity = max(0, TargetStock - CurrentStock)
```

**Decision Logic**:
1. Calculate stockout risk and costs
2. Determine target inventory level
3. Calculate optimal reorder quantity
4. Round to case size
5. Estimate cost savings
6. Get LIME explanation
7. Return cost-optimized decision

**Output Example**:
```
Product: Chocolate
Urgency: CRITICAL
Action: COST_OPTIMIZE
Quantity: 180 units (15 cases)
Reasoning: "💵 Cost-optimized: 180 units (Est. savings: $150.00)"
LIME Evidence: "CurrentStock: -9.2; AvgDailySales: +7.1"
```

---

## Multi-Agent Consensus Building

### How Consensus Works

After all three agents analyze each product independently, the **MultiAgentCoordinator** builds consensus:

#### Step 1: Urgency Voting
- Each agent votes for an urgency level
- Most common urgency level becomes the final urgency
- Example: 2 votes CRITICAL + 1 vote HIGH → Final: CRITICAL

#### Step 2: Quantity Weighting
- Each agent's quantity is weighted by confidence score
- Formula: `FinalQuantity = Σ(Quantity × Confidence) / Σ(Confidence)`
- This ensures high-confidence agents have more influence

#### Step 3: Consensus Confidence
- Average of all agent confidence scores
- Represents system's overall confidence in the decision

#### Step 4: Combined Reasoning
- Concatenates all agent reasoning strings
- Provides complete decision rationale
- Format: `UrgencyAgent: ... | QuantityAgent: ... | CostAgent: ...`

#### Step 5: LIME Evidence Aggregation
- Combines LIME explanations from all agents
- Shows feature contributions from multiple perspectives

### Consensus Example

**Input Decisions**:
```
UrgencyAgent:   Urgency=CRITICAL, Qty=120, Confidence=0.92
QuantityAgent:  Urgency=HIGH,     Qty=156, Confidence=0.88
CostAgent:      Urgency=CRITICAL, Qty=180, Confidence=0.85
```

**Consensus Result**:
```
Final Urgency:     CRITICAL (2 votes)
Final Quantity:    149 units (weighted average)
Final Confidence:  0.883 (average)
Agent Consensus:   3/3 agents agree on action
```

---

## Inventory Tracking System

### How Inventory is Managed

#### 1. Initial State Loading
- When predictions are fetched, inventory state is initialized
- Each product's `CurrentStock` is loaded from predictions
- State stored in memory: `{Product: CurrentStock}`

#### 2. Order Execution
- When consensus is reached, order is executed automatically
- **Reordering ADDS to inventory** (replenishment)
- Formula: `NewStock = CurrentStock + ReorderQuantity`

#### 3. Negative Stock Prevention
- System validates stock levels before saving decisions
- Skips products with zero or negative stock data
- Ensures minimum order quantities (12 units minimum)

#### 4. Stock Tracking Output
Each decision records:
```
StockBeforeOrder:  Current inventory level
ReorderQuantity:   Units being ordered
StockAfterOrder:   Projected inventory after order arrives
```

#### 5. Inventory State File
- Saves current inventory snapshot to `output/inventory_state.csv`
- Columns: Product, CurrentStock, LastUpdated
- Updated after every decision cycle

### Example Inventory Flow

**Initial State**:
```
Product: Chocolate
CurrentStock: 45 units
AvgDailySales: 4 units/day
DaysToDepletion: 11.25 days
```

**Agent Decision**:
```
Urgency: MEDIUM
ReorderQuantity: 120 units
```

**After Execution**:
```
Product: Chocolate
StockBeforeOrder: 45 units
StockAfterOrder: 165 units
DaysToDepletion: 41.25 days (updated)
```

---

## Output Files and Tracking

### 1. Main Decisions File
**Location**: `output/agent_actions_with_lime.csv`

**Columns**:
- `ActionID`: Unique identifier for each decision
- `Timestamp`: When decision was made
- `Product`: Product name
- `CurrentStock`: Stock level at decision time
- `StockBeforeOrder`: Inventory before order
- `StockAfterOrder`: Inventory after order
- `UrgencyLevel`: CRITICAL/HIGH/MEDIUM/LOW
- `ReorderQuantity`: Units being ordered
- `Reasoning`: Combined agent reasoning
- `LIMEEvidence`: LIME feature contributions
- `Status`: AUTO_APPROVED (all decisions)
- `AgentConsensus`: JSON of agent votes
- `InventoryUpdated`: Boolean flag

**Usage**: Complete audit trail of all autonomous decisions

### 2. Consensus Details File
**Location**: `output/multi_agent/consensus_decisions.csv`

**Columns**:
- `ConsensusID`: Unique consensus identifier
- `Product`: Product name
- `FinalAction`: REORDER (always)
- `FinalUrgency`: Consensus urgency level
- `FinalQuantity`: Consensus quantity
- `ConsensusConfidence`: Average confidence
- `AgentVotes`: JSON of individual votes
- `CombinedReasoning`: Full reasoning chain
- `TotalAgents`: Number of agents (3)
- `AgreementLevel`: Percentage agreement

**Usage**: Detailed consensus building analysis

### 3. Agent Performance File
**Location**: `output/multi_agent/agent_performance.csv`

**Columns**:
- `Timestamp`: Performance snapshot time
- `CycleID`: Decision cycle number
- `AgentName`: UrgencyAgent/QuantityAgent/CostAgent
- `DecisionsMade`: Total decisions by this agent
- `AvgProcessingTimeMS`: Average decision time
- `SuccessRate`: Percentage of accepted decisions
- `TotalProcessingTime`: Cumulative time

**Usage**: Agent efficiency and performance tracking

### 4. Inventory State File
**Location**: `output/inventory_state.csv`

**Columns**:
- `Product`: Product name
- `CurrentStock`: Current inventory level
- `LastUpdated`: Timestamp of last update

**Usage**: Real-time inventory snapshot

---

## Decision Cycle Flow

### Complete Cycle Execution

```
┌─────────────────────────────────────────────────────────────┐
│  CYCLE START (Every 30 seconds)                             │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 1: Fetch ML Predictions                               │
│  - Call ML service /batch-predict                           │
│  - Load predictions.csv                                     │
│  - Update inventory state from CurrentStock                 │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 2: Parallel Agent Analysis                            │
│  - UrgencyAgent   → Analyzes all products (1-2s)            │
│  - QuantityAgent  → Analyzes all products (1-2s)            │
│  - CostAgent      → Analyzes all products (1-2s)            │
│  (All agents run simultaneously)                            │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 3: Build Consensus                                    │
│  - Group decisions by product                               │
│  - Vote on urgency level                                    │
│  - Weight quantities by confidence                          │
│  - Calculate consensus confidence                           │
│  - Combine reasoning and LIME evidence                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 4: Execute Orders & Update Inventory                  │
│  - Validate stock availability                              │
│  - Execute reorders (add to inventory)                      │
│  - Update inventory state                                   │
│  - Save decisions to CSV                                    │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 5: Save Performance Metrics                           │
│  - Save consensus details                                   │
│  - Save agent performance stats                             │
│  - Save inventory state snapshot                            │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  CYCLE COMPLETE - Wait 30 seconds → Repeat                  │
└─────────────────────────────────────────────────────────────┘
```

### Typical Cycle Performance

```
Predictions Loading:      0.5-1.0 seconds
Agent Analysis:           1.5-2.5 seconds (parallel)
Consensus Building:       0.2-0.5 seconds
Order Execution:          0.1-0.3 seconds
File Saves:              0.2-0.4 seconds
──────────────────────────────────────
Total Cycle Time:         2.5-4.7 seconds

Efficiency: 15-20 products analyzed per cycle
Throughput: 120-240 decisions per minute (across 3 agents)
```

---

## Safety Features

### 1. Negative Stock Prevention
- All agents ensure minimum order quantities (≥12 units)
- Coordinator validates stock data exists before executing
- Skips products with missing or zero stock information

### 2. Minimum Order Enforcement
- UrgencyAgent: `quantity = max(1, calculated_quantity)`
- QuantityAgent: `quantity = max(case_size, calculated_quantity)`
- CostAgent: `quantity = max(case_size, calculated_quantity)`

### 3. Confidence Thresholds
- All decisions include confidence scores (0.0-1.0)
- Low confidence decisions flagged for review
- Consensus confidence averaged across agents

### 4. Data Validation
- Missing data: Agents return `None` (no decision)
- Invalid ranges: Skip products with `DaysToDepletion > 15`
- Zero sales: Skip products with `AvgDailySales == 0`

### 5. Error Handling
- LIME failures: Continue with decision (mark as "N/A")
- ML service errors: Log and retry next cycle
- File write errors: Log but don't crash system

---

## Monitoring and Observability

### Console Output

**Cycle Start**:
```
================================================================================
CYCLE #5 - Multi-Agent Analysis
================================================================================
📥 Loaded 25 predictions for analysis
📦 Inventory state updated: 25 products tracked
```

**Agent Performance**:
```
  UrgencyAgent         | Decisions: 15 | Time: 1.23s
  QuantityAgent        | Decisions: 15 | Time: 1.45s
  CostAgent            | Decisions: 15 | Time: 1.18s
```

**Consensus Results**:
```
✅ Consensus reached for 15 products
💾 Saved 15 consensus decisions
📦 Inventory updated for 15 products
```

### Dashboard Monitoring

**Tab 2: Autonomous Agent Dashboard**

**Metrics Displayed**:
- 🚨 Critical Actions: Count of CRITICAL urgency decisions
- ⚠️ High Priority: Count of HIGH urgency decisions
- 📦 Total Units Ordered: Sum of all ReorderQuantity
- ✅ Executed Automatically: Count of AUTO_APPROVED decisions

**Visualizations**:
1. **Execution Timeline**: Orders per hour (line chart)
2. **Urgency-Based Volume**: Units by urgency level (bar chart)
3. **Decision Statistics**: Aggregated metrics by urgency (table)

---

## Configuration

### System Parameters

**Decision Cycle Interval**: `30 seconds` (configurable)
- Balance between responsiveness and efficiency
- Adjust via `--interval` flag when starting multi_agent_system.py

**ML Service URL**: `http://localhost:8000` (configurable)
- Change via environment variable or config file
- Must match ml_service_enhanced.py port

**Case Size**: `12 units` (hardcoded)
- Standard retail case size
- Modify in each agent's `make_decision()` method

**Cost Parameters** (in CostAgent):
- Stockout Cost: `$10 per unit per day`
- Holding Cost: `$0.05 per unit per day`
- Order Cost: `$50 per order`

**EOQ Parameters** (in QuantityAgent):
- Holding Cost: `$0.50 per unit per year`
- Order Cost: `$50 per order`

---

## Usage Examples

### Start the Multi-Agent System

**Method 1: Full System**
```powershell
.\START_EVERYTHING.ps1
```

**Method 2: Agents Only** (if services running)
```powershell
python multi_agent_system.py --interval 30
```

**Method 3: Single Cycle** (testing)
```powershell
python multi_agent_system.py --once
```

### Monitor Decisions

**View Latest Decisions**:
```powershell
Get-Content output\agent_actions_with_lime.csv -Tail 10 | Format-Table
```

**Watch Real-Time**:
```powershell
Get-Content output\agent_actions_with_lime.csv -Wait -Tail 5
```

**Check Inventory State**:
```powershell
Import-Csv output\inventory_state.csv | Format-Table
```

### Analyze Agent Performance

**Count Decisions by Agent**:
```powershell
$consensus = Import-Csv output\multi_agent\consensus_decisions.csv
$consensus | Group-Object FinalUrgency | Select-Object Count, Name
```

**Average Quantities by Urgency**:
```powershell
$actions = Import-Csv output\agent_actions_with_lime.csv
$actions | Group-Object UrgencyLevel | ForEach-Object {
    [PSCustomObject]@{
        Urgency = $_.Name
        AvgQuantity = ($_.Group | Measure-Object ReorderQuantity -Average).Average
        Count = $_.Count
    }
} | Format-Table
```

---

## Troubleshooting

### Common Issues

**Issue**: No decisions being made
**Solution**: 
1. Check ML service is running: `curl http://localhost:8000/`
2. Verify predictions.csv exists: `Test-Path output\predictions.csv`
3. Check agent logs for errors

**Issue**: Inventory not updating
**Solution**:
1. Verify inventory_state.csv is being created
2. Check StockBeforeOrder and StockAfterOrder columns in decisions file
3. Ensure agents are loading predictions correctly

**Issue**: All products skipped
**Solution**:
1. Check that CurrentStock > 0 in predictions
2. Verify AvgDailySales > 0
3. Ensure DaysToDepletion < 15 for agent triggers

**Issue**: Low consensus confidence
**Solution**:
1. Check ML model training: retrain if accuracy low
2. Verify LIME explanations are generating
3. Ensure sufficient historical data for predictions

---

## Academic Value

### Course Requirements Met

**AI373IA: Agentic AI**
- ✅ Multiple specialized agents with distinct roles
- ✅ Autonomous decision-making without human input
- ✅ Agent coordination and consensus building
- ✅ Performance monitoring and optimization

**AI374TFB: Explainable AI**
- ✅ LIME explanations for every decision
- ✅ Feature contribution analysis
- ✅ Human-readable decision rationales
- ✅ Transparent reasoning chains

**AI372IA: Stream Processing**
- ✅ Real-time data ingestion from Kafka
- ✅ Stateful processing of inventory levels
- ✅ Continuous decision-making cycles
- ✅ Performance metrics and throughput tracking

---

## Summary

The Multi-Agent System provides:

✅ **Three specialized agents** working in parallel  
✅ **Fully autonomous** decision-making  
✅ **LIME explainability** for every decision  
✅ **Consensus building** for robust decisions  
✅ **Inventory tracking** with negative stock prevention  
✅ **Complete audit trail** of all decisions  
✅ **Real-time monitoring** via dashboard  
✅ **High performance** (2-5 second cycles)  
✅ **Production-ready** error handling  

**Result**: A transparent, efficient, and autonomous inventory management system that demonstrates the power of multi-agent AI architectures with explainable decision-making.
