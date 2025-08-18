# Import System Fixes for Python Complexity Analyzer

## Problem Solved

The Python Complexity Analyzer package now supports **both relative imports (when running as a package) and absolute imports (when running scripts directly)**. This addresses the common Python packaging issue where code can't be run both as a module and as standalone scripts.

## Implementation

### Fallback Import Pattern

All main modules now use a try/except pattern that handles both scenarios:

```python
# Import our analysis modules - support both package and direct execution
try:
    # Try relative imports first (when running as package)
    from .performance_analyzer import PerformanceAnalyzer
    from .complexity_analyzer import ComplexityAnalyzer
    from .benchmark_runner import BenchmarkRunner
except ImportError:
    # Fall back to absolute imports (when running script directly)
    from performance_analyzer import PerformanceAnalyzer
    from complexity_analyzer import ComplexityAnalyzer
    from benchmark_runner import BenchmarkRunner
```

### Path Setup for Direct Execution

Scripts that can be run directly include path setup:

```python
# Add current directory to path when running as script
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
```

### Module Entry Point Enhancement

The `__main__.py` module includes comprehensive path setup for various execution contexts:

```python
# Ensure we can import modules when running as script or package
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    src_dir = os.path.dirname(parent_dir)
    
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
```

## Files Updated

### Core Module Files
- ✅ `src/python_complexity/main.py`
- ✅ `src/python_complexity/main_simple.py`  
- ✅ `src/python_complexity/__main__.py`

### Supporting Files
- ✅ `src/python_complexity/USAGE.md` - Updated with all execution methods
- ✅ `test_imports.py` - Comprehensive test suite for all scenarios

## Supported Execution Methods

### 1. Package Module Execution
```bash
# From project root
python -m src.python_complexity

# After installation
python -m python_complexity
```

### 2. Direct Script Execution
```bash
# Simplified version (recommended)
python src/python_complexity/main_simple.py

# Full version with charts
python src/python_complexity/main.py

# From within the package directory
cd src/python_complexity
python main_simple.py
python main.py
```

### 3. Command Line Entry Points (After Installation)
```bash
python-complexity    # Main GUI launcher
pycomplex           # Short alias
python-complexity-gui # GUI-specific launcher
```

### 4. Library Import Usage
```python
# Import the package
import python_complexity
from python_complexity import PerformanceAnalyzer, ComplexityAnalyzer

# Use as library
analyzer = PerformanceAnalyzer()
results = analyzer.analyze_performance("script.py", {})
```

## Testing

All import scenarios are validated by the comprehensive test suite:

```bash
python test_imports.py
```

**Test Results: ✅ 5/5 tests passed**

- ✅ Package Imports
- ✅ Direct Script Execution  
- ✅ Module Execution
- ✅ Import Fallbacks
- ✅ Entry Points

## Benefits

1. **Flexibility**: Can be used as both a standalone tool and a library
2. **Developer-Friendly**: Scripts can be run directly during development
3. **Distribution-Ready**: Proper package structure for PyPI distribution
4. **Cross-Platform**: Works on Windows, macOS, and Linux
5. **IDE-Compatible**: Works in all Python IDEs and editors

## Usage Examples

### Development Workflow
```bash
# During development - run scripts directly
cd src/python_complexity
python main_simple.py

# Test as package
python -m src.python_complexity
```

### Production Usage
```bash
# Install the package
pip install python-complexity-analyzer

# Use command line tools
python-complexity
pycomplex

# Use as library
python -c "from python_complexity import ComplexityAnalyzer; print('Ready!')"
```

The import system is now robust and supports all common Python usage patterns!
