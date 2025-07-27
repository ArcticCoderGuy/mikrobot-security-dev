# 🏗️ BACKEND SIMPLIFICATION PLAN

## Current Django Model Analysis

### **KEEP (Core 3 Models)**:
1. **MQL5Signal** (signals/models.py) - ✅ CORE TRADING FUNCTIONALITY
   - Primary signal model with all essential fields
   - Status tracking, risk/reward calculation
   - 186 lines - well-structured, no redundancy

2. **UserSettings** (core/models.py) - ✅ CORE USER CONFIGURATION
   - Essential user preferences and trading settings
   - 40 lines - minimal, focused functionality
   - Required for personalization

3. **UCellProcessCapability** (signals/u_cell_models.py) - ✅ ABOVE ROBUST™ METRICS
   - Cp/Cpk monitoring essential for Six Sigma compliance
   - Lines 236-286 - minimal quality monitoring
   - Business requirement for Above Robust™ certification

### **REMOVE (5 Over-engineered Models)**:
1. **UCellSignalValidation** - REDUNDANT with MQL5Signal validation
2. **UCellRiskAssessment** - Move logic to MQL5Signal methods
3. **UCellExecution** - Merge with MQL5Signal execution tracking
4. **UCellQualityMeasurement** - Consolidate into UCellProcessCapability
5. **UCellSystemHealth** - Replace with simple status endpoint

## Simplification Strategy

### Phase 1: Model Consolidation
- Merge UCellRiskAssessment fields into MQL5Signal
- Add execution tracking to MQL5Signal
- Remove unnecessary foreign key relationships

### Phase 2: Business Logic Extraction
- Move risk calculation to service layer
- Create simple status monitoring without model storage
- Maintain Above Robust™ metrics in simplified form

### Phase 3: Migration Strategy
- Create Django migration to preserve data
- Update all views to use simplified models
- Remove unused admin interfaces

## Success Criteria
- 3 core models maintained
- All U-Cell functionality preserved
- Above Robust™ Cp/Cpk monitoring operational
- 80% model complexity reduction achieved