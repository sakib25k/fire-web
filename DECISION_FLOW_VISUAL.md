# Decision Engine Visual Guide

## 🔄 Decision Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    FIRE DETECTION SYSTEM                        │
│                     DECISION ENGINE FLOW                        │
└─────────────────────────────────────────────────────────────────┘

                        START: Image Input
                              ↓
                    ┌─────────────────────┐
                    │  YOLO Detection     │
                    │  "fire" @ 0.81      │
                    └──────────┬──────────┘
                               ↓
                    ┌─────────────────────┐
                    │  Bounding Box       │
                    │  Area: 75%          │
                    │  Aspect: 1.2        │
                    │  Concentration: 90  │
                    └──────────┬──────────┘
                               ↓
               ┌───────────────────────────────────┐
               │   FUZZY LOGIC CLASSIFIER          │
               │   Inputs: confidence, area,       │
               │           aspect, concentration  │
               │   Output: bad_fire @ 88/100       │
               └───────────┬───────────────────────┘
                           ↓
        ╔════════════════════════════════════════════╗
        ║   DECISION ENGINE EVALUATION               ║
        ║   ────────────────────────────────────────║
        ║   Model Decision:  bad_fire ✓             ║
        ║   Fuzzy Decision:  bad_fire ✓             ║
        ║   Mismatch:        NO ✗                   ║
        ╚════════════════════════════════════════════╝
                           ↓
              ┌────────────────────────────┐
              │   CASE 1: CONSENSUS?       │
              │   Model == Fuzzy == Bad?   │
              └────────┬───────────────────┘
                       ↓ YES
          ┌────────────────────────────────┐
          │   🔴 DIRECT ALERT              │
          │   ────────────────────────────│
          │   Alert Type: direct_alert    │
          │   Risk Score: 88 × 1.1 = 96.8 │
          │   Priority: CRITICAL          │
          │   Email: "Dangerous Fire"     │
          └────────┬───────────────────────┘
                   ↓
          ┌────────────────────────────────┐
          │   📧 SEND EMAIL                │
          │   ────────────────────────────│
          │   Subject: 🔴 CRITICAL!       │
          │   Body: Model 81% + Fuzzy 88  │
          │   Screenshot: Attached        │
          └────────┬───────────────────────┘
                   ↓
                END: Alert Sent ✅
```

---

## 🎯 Decision Tree

```
                    START: Make Decision
                            ↓
        ┌─────────────────────┴──────────────────────┐
        │  Both Model & Fuzzy = Bad Fire?            │
        └──────────┬──────────────────┬──────────────┘
                 YES │                │ NO
                   ↓ │                │
            🔴 DIRECT_ALERT           ↓
            (Risk boosted)   ┌────────────────────────┐
                             │  Model = Bad Fire?     │
                             └──────────┬─────┬───────┘
                                      YES │   │ NO
                                        ↓ │   │
                                 🔴 DIRECT │   ↓
                                 _ALERT    │  ┌──────────────────────┐
                          (Conservative)  │  │ Model = Good &       │
                                         │  │ Fuzzy = Bad?         │
                                         │  └──────────┬────┬──────┘
                                         │          YES │    │ NO
                                         │            ↓ │    │
                                         │      🟡 MISMATCH│
                                         │      _ALERT     │
                                         │   (Conservative)│
                                         │                 ↓
                                         │  ┌──────────────────────────┐
                                         │  │ Both = Good Fire?        │
                                         │  └──────────┬────┬──────────┘
                                         │          YES │    │ NO
                                         │            ↓ │    │
                                         │      🟢 NO_ALERT│
                                         │      (Safe)    │
                                         │                ↓
                                         │      ┌─────────────────────┐
                                         │      │ Fuzzy = Bad?        │
                                         │      └──────────┬────┬─────┘
                                         │              YES │    │ NO
                                         │                ↓ │    │
                                         │         🔴 DIRECT│
                                         │         _ALERT   │
                                         │               ↓
                                         └─→ 🔵 INFO_ONLY
                                             (Uncertain)
```

---

## 📊 Decision Matrix

```
╔════════════════╦════════════════╦═══════════════╦═════════════════╦════════════╗
║    MODEL       ║    FUZZY       ║  DECISION     ║    ACTION       ║  PRIORITY  ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ bad_fire ✓     ║ bad_fire ✓     ║ DIRECT_ALERT  ║ Send Critical   ║ 🔴 CRIT   ║
║                ║                ║               ║ Email           ║            ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ bad_fire ✓     ║ uncertain      ║ DIRECT_ALERT  ║ Send Warning    ║ 🟡 WARN   ║
║                ║                ║               ║ Email           ║            ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ bad_fire ✓     ║ good_fire      ║ DIRECT_ALERT  ║ Send Warning    ║ 🟡 WARN   ║
║                ║                ║               ║ Email           ║            ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ good_fire      ║ bad_fire ✓     ║ MISMATCH_ALRT ║ Send Mismatch   ║ 🟡 WARN   ║
║                ║                ║               ║ Email           ║            ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ good_fire      ║ good_fire ✓    ║ NO_ALERT      ║ No Email Sent   ║ 🟢 NONE   ║
║                ║                ║               ║ (Safe)          ║            ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ good_fire      ║ uncertain      ║ INFO_ONLY     ║ Send Info       ║ 🔵 INFO   ║
║                ║                ║               ║ Email           ║            ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ unknown        ║ bad_fire ✓     ║ DIRECT_ALERT  ║ Send Warning    ║ 🟡 WARN   ║
║                ║                ║               ║ Email           ║            ║
╠════════════════╬════════════════╬═══════════════╬═════════════════╬════════════╣
║ unknown        ║ uncertain      ║ INFO_ONLY     ║ Send Info       ║ 🔵 INFO   ║
║                ║                ║               ║ Email           ║            ║
╚════════════════╩════════════════╩═══════════════╩═════════════════╩════════════╝
```

---

## 🎨 Email Color Coding

```
┌──────────────────────────────────────────────────────────────┐
│  DIRECT ALERT EMAIL                                          │
│  ──────────────────                                          │
│  Header: 🔴 Red Gradient (Danger)                            │
│  Title:  🔴 CRITICAL: Dangerous Fire Detected!              │
│  Badge:  Risk: 96.8/100 (Prominent, Bold)                   │
│  Urgency: 🔴 URGENT - CONSENSUS ALERT                       │
│                                                               │
│  📊 Analysis:                                                 │
│  · Model Decision: bad_fire                                  │
│  · Fuzzy Decision: bad_fire                                  │
│  · Consensus: ✓ Valid                                        │
│  · Risk Score: 96.8/100                                      │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  MISMATCH ALERT EMAIL                                        │
│  ──────────────────                                          │
│  Header: 🟡 Orange Gradient (Warning)                        │
│  Title:  🟡 ALERT: Model vs Rules Mismatch                  │
│  Badge:  Risk: 72/100 (Orange, Bold)                        │
│  Urgency: 🟠 MISMATCH ALERT - Conservative Approach          │
│                                                               │
│  ⚠️ Mismatch Explanation:                                     │
│  · Model Decision: good_fire (62%)                           │
│  · Fuzzy Decision: bad_fire (65/100)                         │
│  · → Conservative: Treating as DANGEROUS FIRE               │
│  · Risk Score: 72/100                                        │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  INFO ONLY EMAIL                                             │
│  ──────────────────                                          │
│  Header: 🔵 Blue Gradient (Info)                             │
│  Title:  🔵 INFO: Uncertain Fire Detection                  │
│  Badge:  Risk: 40/100 (Blue, Regular)                        │
│  Urgency: 🔵 INFO - Manual Verification Recommended          │
│                                                               │
│  📋 Analysis:                                                 │
│  · Model: good_fire                                          │
│  · Fuzzy: uncertain                                          │
│  · Action: Please verify manually                            │
│  · Risk Score: 40/100                                        │
└──────────────────────────────────────────────────────────────┘
```

---

## 🔢 Risk Score Calculation

```
Fuzzy Output: 88/100
Consensus Check: Model = Fuzzy = Bad? YES ✓
Boost Applied: 88 × 1.1 = 96.8
Final Risk Score: 96.8/100

Priority Mapping:
  0-30   → Good Fire (🟢 NONE)
  30-70  → Uncertain (🔵 INFO)
  70-100 → Bad Fire  (🔴/🟡 ALERT)
```

---

## 🔐 Safety Guarantees

```
┌─────────────────────────────────────────────────────────┐
│  SAFETY FIRST PRINCIPLE                                 │
│  ─────────────────────────────────────────────────────  │
│                                                         │
│  ✅ When Model says BAD → Alert sent                   │
│  ✅ When Fuzzy says BAD → Alert sent                   │
│  ✅ When BOTH agree BAD → Alert sent (boosted)         │
│  ✅ When uncertain       → Info email sent              │
│  ✅ When BOTH say GOOD   → No alert (safe)             │
│                                                         │
│  🎯 Result: NO FALSE NEGATIVES                         │
│     "If in doubt, alert is sent"                       │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📱 Alert Flow to User

```
Fire Detected
    ↓
[Decision Engine Processing: 50-200ms]
    ↓
Decision Made: DIRECT_ALERT
    ↓
[Screenshot Saved]
    ↓
[Email Composed & Sent: <2sec]
    ↓
📧 Email Received by User
    ↓
🚨 User Receives Alert
    ↓
User Takes Action

Total Time: ~2-3 seconds
```

---

## 🎯 Key Takeaways

1. **Consensus = Strong Signal**
   - When both agree → boost confidence → High priority

2. **Mismatch = Play It Safe**
   - When disagree → trust fuzzy logic → Still send alert
   - Forward-thinking approach that prevents missing real fires

3. **Model is Priority**
   - If model says bad → send alert (even if fuzzy unsure)
   - Preserves existing model accuracy

4. **Fuzzy is Safety Net**
   - Catches cases model might miss
   - Prevents false negatives through additional rules

5. **Transparency**
   - Every email explains the decision
   - Users understand why alert was sent
   - Builds trust in the system

---

**Visual Guide Created:** 2026-03-10
**Status:** Ready for Reference
