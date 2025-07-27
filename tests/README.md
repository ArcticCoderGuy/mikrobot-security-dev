# MikroBot Test Suite

## Test Organization

### `/` (Current Tests)
Active test suite for MikroBot Above Robust™ system:
- `above_robust_testing_suite.py` - Comprehensive quality testing
- `complete_u_cell_performance_test.py` - U-Cell performance validation
- `phase5_end_to_end_validation.py` - End-to-end system validation
- `test_mt5_executor.py` - MT5 execution testing

### `/legacy/` 
Legacy test files from development sessions 1-14:
- Historical test implementations
- Session-specific validation scripts
- Development iteration artifacts

## Running Tests

### Main Test Suite
```bash
# Run comprehensive Above Robust™ testing
python tests/above_robust_testing_suite.py

# U-Cell performance validation
python tests/complete_u_cell_performance_test.py

# End-to-end system validation
python tests/phase5_end_to_end_validation.py
```

### Legacy Tests (Development Reference)
```bash
# Legacy tests are preserved for reference
cd tests/legacy
python test_session13_flow.py  # Session 13 validation
python test_mcp_simple.py      # MCP integration test
```

## Test Quality Standards
- Above Robust™ Cp/Cpk ≥ 3.0 requirements
- Six Sigma quality validation (99.9997% defect-free)
- Production-ready validation suite
- Comprehensive coverage for all U-Cells

## Safety Notes
- Main tests are production-validated
- Legacy tests preserved for development history
- Always run tests in isolated environment first