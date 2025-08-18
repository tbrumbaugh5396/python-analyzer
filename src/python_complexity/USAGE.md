# Python Complexity Analyzer - Usage Guide

## Overview
The Python Complexity Analyzer is a comprehensive tool for analyzing code performance, complexity, and benchmarking.

## Installation Requirements
Before using the analyzer, install the required dependencies:

```bash
pip install wxpython psutil
```

Optional dependencies for full functionality:
```bash
pip install matplotlib numpy
```

## Running the Analyzer

### As a Package Module
```bash
# From the project root directory
python -m src.python_complexity

# Or if installed via pip
python -m python_complexity
```

### Direct Script Execution
```bash
# Run the simplified version (recommended)
python src/python_complexity/main_simple.py

# Run the full version with charts (requires matplotlib)
python src/python_complexity/main.py

# Both scripts support running from any directory
cd src/python_complexity
python main_simple.py
```

### Command Line Entry Points (After Installation)
```bash
# Main launcher
python-complexity

# Short alias
pycomplex

# GUI-specific launcher
python-complexity-gui
```

### Library Usage
```python
# Import as a library for programmatic use
from python_complexity import PerformanceAnalyzer, ComplexityAnalyzer, BenchmarkRunner

# Initialize analyzers
perf_analyzer = PerformanceAnalyzer()
complexity_analyzer = ComplexityAnalyzer()
benchmark_runner = BenchmarkRunner()

# Analyze a Python file
results = perf_analyzer.analyze_performance("your_script.py", options={})
complexity = complexity_analyzer.analyze_complexity("your_script.py")
benchmarks = benchmark_runner.run_benchmarks("your_script.py", options={})
```

## Features

### 1. Performance Analysis
- Execution time measurement
- Memory usage profiling
- CPU utilization monitoring
- Function-level profiling

### 2. Complexity Analysis
- Time complexity detection (O(1), O(n), O(n²), etc.)
- Space complexity analysis
- Cyclomatic complexity measurement
- Loop nesting depth analysis
- Recursive call detection

### 3. Benchmarking
- Statistical analysis of execution times
- Memory leak detection
- Performance stability assessment
- Comparative analysis

### 4. Results Visualization
- Summary reports
- Detailed analysis breakdowns
- Performance metrics
- Raw data export (JSON/CSV)

## Example Usage

1. **Launch the Application**: Run one of the commands above
2. **Add Files**: Use the "File Selection" tab to add Python files to analyze
3. **Configure Options**: Set analysis parameters in the "Analysis Options" tab
4. **Run Analysis**: Click "Start Analysis" to begin the process
5. **View Results**: Check the "Results" tab for comprehensive analysis data

## Testing with Example File

The package includes `example_test.py` with various algorithms for testing:

```bash
# Add this file to the analyzer to see different complexity patterns
src/python_complexity/example_test.py
```

## Package Structure

- `__init__.py` - Package initialization and exports
- `__main__.py` - Module entry point
- `main.py` - Full GUI application with charts
- `main_simple.py` - Simplified GUI application (recommended)
- `performance_analyzer.py` - Performance analysis engine
- `complexity_analyzer.py` - Code complexity analysis
- `benchmark_runner.py` - Benchmarking and statistical analysis
- `results_viewer.py` - Results display and visualization
- `example_test.py` - Example code for testing

## Error Handling

The analyzer includes comprehensive error handling:
- Missing dependencies are reported with installation instructions
- Analysis failures are logged with detailed error messages
- Individual analysis components can fail without breaking the entire process
- Timeout protection prevents infinite execution

## Output Formats

Results can be exported in multiple formats:
- JSON (structured data)
- Text (human-readable reports)
- CSV (spreadsheet-compatible)

## Notes

- The analyzer works best with executable Python files
- Large files or complex algorithms may take time to analyze
- Memory analysis is performed safely with smaller data sets
- CPU analysis includes timeout protection
