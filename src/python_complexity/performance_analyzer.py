"""
Performance Analyzer Module
Handles speed, memory usage, and time profiling of Python code.
"""

import cProfile
import pstats
import io
import time
import tracemalloc
import psutil
import os
import sys
import ast
from pathlib import Path
from typing import Dict, Any
import subprocess
import tempfile


class PerformanceAnalyzer:
    """Analyzes the performance characteristics of Python code."""

    def __init__(self):
        self.results = {}

    def analyze_performance(self, file_path: str,
                            options: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze performance of a Python file.
        
        Args:
            file_path: Path to the Python file to analyze
            options: Analysis options dictionary
            
        Returns:
            Dictionary containing performance analysis results
        """

        results = {
            'file_path': file_path,
            'file_size': 0,
            'line_count': 0,
            'function_count': 0,
            'class_count': 0,
            'import_count': 0,
            'execution_time': None,
            'memory_usage': None,
            'cpu_usage': None,
            'profile_stats': None,
            'errors': []
        }

        try:
            # Basic file metrics
            results.update(self._get_basic_metrics(file_path))

            # Static analysis
            results.update(self._analyze_static_structure(file_path))

            # Dynamic analysis (if the file is executable)
            if self._is_executable(file_path):
                # Memory analysis (safer approach)
                try:
                    if options.get('memory_level', 0) > 0:
                        results['memory_usage'] = self._analyze_memory_usage(
                            file_path, options)
                except Exception as e:
                    results['errors'].append(f"Memory analysis failed: {str(e)}")

                # Time analysis
                try:
                    if options.get('time_level', 0) >= 0:
                        results['execution_time'] = self._analyze_execution_time(
                            file_path, options)
                        results['profile_stats'] = self._profile_execution(
                            file_path, options)
                except Exception as e:
                    results['errors'].append(f"Time analysis failed: {str(e)}")

                # CPU analysis (with timeout protection)
                try:
                    results['cpu_usage'] = self._analyze_cpu_usage(file_path)
                except Exception as e:
                    results['errors'].append(f"CPU analysis failed: {str(e)}")
                    results['cpu_usage'] = {'avg_cpu_percent': 0, 'peak_cpu_percent': 0}

        except Exception as e:
            results['errors'].append(f"Analysis error: {str(e)}")

        return results

    def _get_basic_metrics(self, file_path: str) -> Dict[str, Any]:
        """Get basic file metrics."""

        path_obj = Path(file_path)

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.split('\n')

            return {
                'file_size':
                path_obj.stat().st_size,
                'line_count':
                len(lines),
                'char_count':
                len(content),
                'blank_lines':
                sum(1 for line in lines if not line.strip()),
                'comment_lines':
                sum(1 for line in lines if line.strip().startswith('#'))
            }

        except Exception as e:
            return {
                'file_size': 0,
                'line_count': 0,
                'errors': [f"File reading error: {str(e)}"]
            }

    def _analyze_static_structure(self, file_path: str) -> Dict[str, Any]:
        """Analyze static code structure."""

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            tree = ast.parse(content)

            functions = []
            classes = []
            imports = []

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        'name':
                        node.name,
                        'line':
                        node.lineno,
                        'args':
                        len(node.args.args),
                        'decorators':
                        len(node.decorator_list),
                        'is_async':
                        isinstance(node, ast.AsyncFunctionDef)
                    })
                elif isinstance(node, ast.ClassDef):
                    classes.append({
                        'name':
                        node.name,
                        'line':
                        node.lineno,
                        'methods':
                        len([
                            n for n in node.body
                            if isinstance(n, ast.FunctionDef)
                        ]),
                        'decorators':
                        len(node.decorator_list)
                    })
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            imports.append({
                                'name': alias.name,
                                'type': 'import',
                                'line': node.lineno
                            })
                    else:
                        module = node.module or ''
                        for alias in node.names:
                            imports.append({
                                'name':
                                f"{module}.{alias.name}"
                                if module else alias.name,
                                'type':
                                'from_import',
                                'line':
                                node.lineno
                            })

            return {
                'function_count': len(functions),
                'class_count': len(classes),
                'import_count': len(imports),
                'functions': functions,
                'classes': classes,
                'imports': imports
            }

        except Exception as e:
            return {
                'function_count': 0,
                'class_count': 0,
                'import_count': 0,
                'functions': [],
                'classes': [],
                'imports': [],
                'errors': [f"Static analysis error: {str(e)}"]
            }

    def _is_executable(self, file_path: str) -> bool:
        """Check if the file can be executed."""

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            # Try to parse the file
            ast.parse(content)

            # Check if it has executable code (not just definitions)
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node,
                              (ast.Expr, ast.Assign, ast.AugAssign, ast.Call)):
                    # Check if it's at module level
                    if hasattr(node, 'lineno'):
                        return True

            return False

        except Exception:
            return False

    def _analyze_memory_usage(self, file_path: str,
                              options: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze memory usage of the code."""

        memory_results = {
            'peak_memory': 0,
            'average_memory': 0,
            'memory_timeline': [],
            'line_profiling': None,
            'errors': []
        }

        try:
            # Start memory tracing
            tracemalloc.start()

            # Get initial memory
            process = psutil.Process()
            initial_memory = process.memory_info().rss

            # Execute the file and monitor memory
            start_time = time.time()

            # Create a temporary script to run the target file
            with tempfile.NamedTemporaryFile(mode='w',
                                             suffix='.py',
                                             delete=False) as temp_file:
                temp_file.write(f"""
import tracemalloc
import time
import sys
import os

# Add the target file's directory to path
sys.path.insert(0, os.path.dirname('{file_path}'))

tracemalloc.start()

try:
    # Import and execute the target file
    import importlib.util
    spec = importlib.util.spec_from_file_location("target_module", '{file_path}')
    target_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(target_module)
except Exception as e:
    print(f"Execution error: {{e}}")

current, peak = tracemalloc.get_traced_memory()
print(f"MEMORY_STATS:{{current}},{{peak}}")
tracemalloc.stop()
""")
                temp_script = temp_file.name

            try:
                # Run the temporary script
                result = subprocess.run([sys.executable, temp_script],
                                        capture_output=True,
                                        text=True,
                                        timeout=30)

                # Parse memory stats from output
                for line in result.stdout.split('\n'):
                    if line.startswith('MEMORY_STATS:'):
                        current, peak = line.split(':')[1].split(',')
                        memory_results['peak_memory'] = int(peak)
                        memory_results['average_memory'] = int(current)
                        break

            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_script)
                except:
                    pass

            # Get memory after execution
            final_memory = process.memory_info().rss
            memory_results['memory_change'] = final_memory - initial_memory

            # Stop tracing
            tracemalloc.stop()

        except Exception as e:
            memory_results['errors'].append(f"Memory analysis error: {str(e)}")

        return memory_results

    def _analyze_execution_time(self, file_path: str,
                                options: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze execution time of the code."""

        time_results = {
            'total_time': 0,
            'setup_time': 0,
            'execution_time': 0,
            'iterations': 1,
            'times': [],
            'errors': []
        }

        try:
            iterations = options.get('iterations', 1)
            warmup = options.get('warmup', 0)

            # Warmup runs
            for _ in range(warmup):
                try:
                    self._execute_file(file_path)
                except:
                    pass

            # Timed runs
            times = []
            for i in range(iterations):
                start_time = time.perf_counter()
                try:
                    self._execute_file(file_path)
                    end_time = time.perf_counter()
                    times.append(end_time - start_time)
                except Exception as e:
                    time_results['errors'].append(
                        f"Execution {i+1} failed: {str(e)}")

            if times:
                time_results['total_time'] = sum(times)
                time_results['execution_time'] = sum(times) / len(times)
                time_results['min_time'] = min(times)
                time_results['max_time'] = max(times)
                time_results['iterations'] = len(times)
                time_results['times'] = times

        except Exception as e:
            time_results['errors'].append(f"Time analysis error: {str(e)}")

        return time_results

    def _profile_execution(self, file_path: str,
                           options: Dict[str, Any]) -> Dict[str, Any]:
        """Profile the execution of the code."""

        profile_results = {
            'function_stats': [],
            'total_calls': 0,
            'total_time': 0,
            'errors': []
        }

        try:
            # Create a profiler
            profiler = cProfile.Profile()

            # Profile the execution
            profiler.enable()
            self._execute_file(file_path)
            profiler.disable()

            # Get statistics
            stats_stream = io.StringIO()
            stats = pstats.Stats(profiler, stream=stats_stream)
            stats.sort_stats('cumulative')

            # Extract function statistics
            for func, (cc, nc, tt, ct, callers) in stats.stats.items():
                filename, line, func_name = func
                profile_results['function_stats'].append({
                    'function':
                    func_name,
                    'file':
                    filename,
                    'line':
                    line,
                    'calls':
                    nc,
                    'total_time':
                    tt,
                    'cumulative_time':
                    ct,
                    'per_call':
                    tt / nc if nc > 0 else 0
                })

            profile_results['total_calls'] = stats.total_calls
            profile_results['total_time'] = sum(
                stat[2] for stat in stats.stats.values())

            # Sort by cumulative time
            profile_results['function_stats'].sort(
                key=lambda x: x['cumulative_time'], reverse=True)

        except Exception as e:
            profile_results['errors'].append(f"Profiling error: {str(e)}")

        return profile_results

    def _analyze_cpu_usage(self, file_path: str) -> Dict[str, Any]:
        """Analyze CPU usage during execution."""

        cpu_results = {
            'avg_cpu_percent': 0,
            'peak_cpu_percent': 0,
            'cpu_timeline': [],
            'errors': []
        }

        try:
            process = psutil.Process()

            # Monitor CPU during execution
            cpu_readings = []

            def monitor_cpu():
                for _ in range(10):  # Monitor for ~1 second
                    cpu_readings.append(process.cpu_percent())
                    time.sleep(0.1)

            import threading
            monitor_thread = threading.Thread(target=monitor_cpu)
            monitor_thread.start()

            # Execute the file with timeout protection
            try:
                self._execute_file(file_path)
            except Exception:
                pass  # Ignore execution errors for CPU monitoring

            monitor_thread.join()

            if cpu_readings:
                cpu_results['avg_cpu_percent'] = sum(cpu_readings) / len(
                    cpu_readings)
                cpu_results['peak_cpu_percent'] = max(cpu_readings)
                cpu_results['cpu_timeline'] = cpu_readings

        except Exception as e:
            cpu_results['errors'].append(f"CPU analysis error: {str(e)}")

        return cpu_results

    def _execute_file(self, file_path: str):
        """Execute a Python file safely."""

        try:
            # Create a temporary script to execute the target file
            with tempfile.NamedTemporaryFile(mode='w',
                                             suffix='.py',
                                             delete=False) as temp_file:
                temp_file.write(f"""
import sys
import os

# Add the target file's directory to path
sys.path.insert(0, os.path.dirname('{file_path}'))

try:
    # Import and execute the target file
    import importlib.util
    spec = importlib.util.spec_from_file_location("target_module", '{file_path}')
    target_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(target_module)
except Exception as e:
    pass  # Silently handle errors during execution
""")
                temp_script = temp_file.name

            try:
                # Run the temporary script with a timeout
                subprocess.run([sys.executable, temp_script],
                               capture_output=True,
                               timeout=10)
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_script)
                except:
                    pass

        except Exception as e:
            raise Exception(f"Failed to execute {file_path}: {str(e)}")
