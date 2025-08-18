"""
Benchmark Runner Module
Handles real performance benchmarking of Python code with statistical analysis.
"""

import time
import timeit
import statistics
import gc
import sys
import os
import subprocess
import tempfile
import psutil
import tracemalloc
from typing import Dict, Any, List
import importlib.util
import threading
import multiprocessing


class BenchmarkRunner:
    """Runs comprehensive benchmarks on Python code."""
    
    def __init__(self):
        self.results = {}
        
    def run_benchmarks(self, file_path: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run comprehensive benchmarks on a Python file.
        
        Args:
            file_path: Path to the Python file to benchmark
            options: Benchmark options dictionary
            
        Returns:
            Dictionary containing benchmark results
        """
        results = {
            'file_path': file_path,
            'execution_benchmarks': {},
            'memory_benchmarks': {},
            'cpu_benchmarks': {},
            'comparative_analysis': {},
            'statistical_analysis': {},
            'environment_info': {},
            'errors': []
        }
        
        try:
            # Get environment information
            results['environment_info'] = self._get_environment_info()
            
            # Run execution time benchmarks
            try:
                results['execution_benchmarks'] = self._benchmark_execution_time(file_path, options)
            except Exception as e:
                results['errors'].append(f"Execution benchmark failed: {str(e)}")
            
            # Run memory benchmarks
            try:
                results['memory_benchmarks'] = self._benchmark_memory_usage(file_path, options)
            except Exception as e:
                results['errors'].append(f"Memory benchmark failed: {str(e)}")
            
            # Run CPU utilization benchmarks
            try:
                results['cpu_benchmarks'] = self._benchmark_cpu_usage(file_path, options)
            except Exception as e:
                results['errors'].append(f"CPU benchmark failed: {str(e)}")
            
            # Statistical analysis
            results['statistical_analysis'] = self._perform_statistical_analysis(results)
            
            # Comparative analysis with different inputs
            results['comparative_analysis'] = self._run_comparative_analysis(file_path, options)
            
        except Exception as e:
            results['errors'].append(f"Benchmark error: {str(e)}")
            
        return results
        
    def _get_environment_info(self) -> Dict[str, Any]:
        """Get system and Python environment information."""
        env_info = {
            'python_version': sys.version,
            'platform': sys.platform,
            'cpu_count': multiprocessing.cpu_count(),
            'total_memory': 0,
            'available_memory': 0,
            'cpu_info': {},
            'python_implementation': sys.implementation.name,
            'python_compiler': getattr(sys, 'version_info', 'Unknown')
        }
        
        try:
            # Get memory information
            memory = psutil.virtual_memory()
            env_info['total_memory'] = memory.total
            env_info['available_memory'] = memory.available
            
            # Get CPU information
            env_info['cpu_info'] = {
                'physical_cores': psutil.cpu_count(logical=False),
                'logical_cores': psutil.cpu_count(logical=True),
                'cpu_freq': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else {},
                'cpu_percent': psutil.cpu_percent(interval=1)
            }
            
        except Exception as e:
            env_info['errors'] = [f"Environment info error: {str(e)}"]
            
        return env_info
        
    def _benchmark_execution_time(self, file_path: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Benchmark execution time with various methods."""
        benchmark_results = {
            'timeit_results': {},
            'manual_timing': {},
            'function_timing': {},
            'statistical_summary': {},
            'errors': []
        }
        
        try:
            iterations = options.get('iterations', 100)
            warmup = options.get('warmup', 10)
            
            # Method 1: Using timeit module
            benchmark_results['timeit_results'] = self._run_timeit_benchmark(file_path, iterations)
            
            # Method 2: Manual timing with multiple runs
            benchmark_results['manual_timing'] = self._run_manual_timing(file_path, iterations, warmup)
            
            # Method 3: Function-level timing (if possible)
            benchmark_results['function_timing'] = self._run_function_timing(file_path, iterations)
            
            # Statistical summary
            all_times = []
            if benchmark_results['manual_timing'].get('times'):
                all_times.extend(benchmark_results['manual_timing']['times'])
                
            if all_times:
                benchmark_results['statistical_summary'] = self._calculate_timing_statistics(all_times)
                
        except Exception as e:
            benchmark_results['errors'].append(f"Execution timing error: {str(e)}")
            
        return benchmark_results
        
    def _run_timeit_benchmark(self, file_path: str, iterations: int) -> Dict[str, Any]:
        """Run benchmark using timeit module."""
        timeit_results = {
            'best_time': 0,
            'average_time': 0,
            'worst_time': 0,
            'total_time': 0,
            'iterations': iterations,
            'errors': []
        }
        
        try:
            # Create setup code
            setup_code = f"""
import sys
import os
sys.path.insert(0, os.path.dirname('{file_path}'))
"""
            
            # Create execution code
            exec_code = f"""
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location("benchmark_module", '{file_path}')
    benchmark_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(benchmark_module)
except Exception as e:
    pass
"""
            
            # Run multiple timing tests
            times = []
            for _ in range(min(iterations, 10)):  # Limit timeit runs to avoid too long execution
                try:
                    time_taken = timeit.timeit(exec_code, setup=setup_code, number=1)
                    times.append(time_taken)
                except Exception as e:
                    timeit_results['errors'].append(f"Timeit run failed: {str(e)}")
                    
            if times:
                timeit_results['best_time'] = min(times)
                timeit_results['average_time'] = statistics.mean(times)
                timeit_results['worst_time'] = max(times)
                timeit_results['total_time'] = sum(times)
                timeit_results['times'] = times
                
        except Exception as e:
            timeit_results['errors'].append(f"Timeit benchmark error: {str(e)}")
            
        return timeit_results
        
    def _run_manual_timing(self, file_path: str, iterations: int, warmup: int) -> Dict[str, Any]:
        """Run manual timing benchmark."""
        timing_results = {
            'times': [],
            'average_time': 0,
            'median_time': 0,
            'std_deviation': 0,
            'min_time': 0,
            'max_time': 0,
            'successful_runs': 0,
            'failed_runs': 0,
            'errors': []
        }
        
        try:
            # Warmup runs
            for _ in range(warmup):
                try:
                    self._execute_file_timed(file_path)
                except:
                    pass
                    
            # Actual benchmark runs
            times = []
            failed_runs = 0
            
            for i in range(iterations):
                try:
                    exec_time = self._execute_file_timed(file_path)
                    times.append(exec_time)
                except Exception as e:
                    failed_runs += 1
                    if failed_runs <= 5:  # Only log first few errors
                        timing_results['errors'].append(f"Run {i+1} failed: {str(e)}")
                        
            if times:
                timing_results['times'] = times
                timing_results['average_time'] = statistics.mean(times)
                timing_results['median_time'] = statistics.median(times)
                timing_results['min_time'] = min(times)
                timing_results['max_time'] = max(times)
                timing_results['successful_runs'] = len(times)
                timing_results['failed_runs'] = failed_runs
                
                if len(times) > 1:
                    timing_results['std_deviation'] = statistics.stdev(times)
                    
        except Exception as e:
            timing_results['errors'].append(f"Manual timing error: {str(e)}")
            
        return timing_results
        
    def _execute_file_timed(self, file_path: str) -> float:
        """Execute a file and return execution time."""
        # Create a temporary script to execute the target file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
            temp_file.write(f"""
import sys
import os
import time

# Add the target file's directory to path
sys.path.insert(0, os.path.dirname('{file_path}'))

start_time = time.perf_counter()
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location("target_module", '{file_path}')
    target_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(target_module)
except Exception as e:
    pass  # Silently handle execution errors
end_time = time.perf_counter()

print(f"EXECUTION_TIME:{{end_time - start_time}}")
""")
            temp_script = temp_file.name
            
        try:
            # Run the temporary script with a timeout
            result = subprocess.run([sys.executable, temp_script], 
                                   capture_output=True, text=True, timeout=30)
            
            # Parse execution time from output
            for line in result.stdout.split('\n'):
                if line.startswith('EXECUTION_TIME:'):
                    return float(line.split(':')[1])
                    
            return 0.0  # Default if no time found
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_script)
            except:
                pass
                
    def _run_function_timing(self, file_path: str, iterations: int) -> Dict[str, Any]:
        """Time individual functions in the file."""
        function_results = {
            'functions': {},
            'total_functions': 0,
            'errors': []
        }
        
        try:
            # Import the module to analyze its functions
            spec = importlib.util.spec_from_file_location("timing_module", file_path)
            module = importlib.util.module_from_spec(spec)
            
            # Get all functions from the module
            functions = []
            try:
                spec.loader.exec_module(module)
                for name in dir(module):
                    obj = getattr(module, name)
                    if callable(obj) and not name.startswith('_') and hasattr(obj, '__code__'):
                        functions.append((name, obj))
            except Exception as e:
                function_results['errors'].append(f"Module loading error: {str(e)}")
                return function_results
                
            function_results['total_functions'] = len(functions)
            
            # Time each function (if it can be called without arguments)
            for func_name, func_obj in functions:
                try:
                    # Check if function can be called without arguments
                    import inspect
                    sig = inspect.signature(func_obj)
                    if len(sig.parameters) == 0:
                        # Time the function
                        times = []
                        for _ in range(min(iterations, 50)):  # Limit per-function iterations
                            try:
                                start_time = time.perf_counter()
                                func_obj()
                                end_time = time.perf_counter()
                                times.append(end_time - start_time)
                            except Exception:
                                break  # Stop timing if function fails
                                
                        if times:
                            function_results['functions'][func_name] = {
                                'average_time': statistics.mean(times),
                                'min_time': min(times),
                                'max_time': max(times),
                                'times': times,
                                'successful_calls': len(times)
                            }
                            
                except Exception as e:
                    function_results['errors'].append(f"Function {func_name} timing error: {str(e)}")
                    
        except Exception as e:
            function_results['errors'].append(f"Function timing error: {str(e)}")
            
        return function_results
        
    def _benchmark_memory_usage(self, file_path: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Benchmark memory usage during execution."""
        memory_results = {
            'peak_memory': 0,
            'average_memory': 0,
            'memory_timeline': [],
            'memory_per_run': [],
            'baseline_memory': 0,
            'memory_leak_detected': False,
            'errors': []
        }
        
        try:
            iterations = min(options.get('iterations', 10), 20)  # Limit memory benchmarking
            
            # Get baseline memory
            process = psutil.Process()
            memory_results['baseline_memory'] = process.memory_info().rss
            
            memory_readings = []
            
            for i in range(iterations):
                try:
                    # Start memory tracing
                    tracemalloc.start()
                    gc.collect()  # Force garbage collection
                    
                    initial_memory = process.memory_info().rss
                    
                    # Execute the file
                    self._execute_file_timed(file_path)
                    
                    # Get memory after execution
                    final_memory = process.memory_info().rss
                    current, peak = tracemalloc.get_traced_memory()
                    
                    memory_readings.append({
                        'run': i + 1,
                        'initial_memory': initial_memory,
                        'final_memory': final_memory,
                        'memory_change': final_memory - initial_memory,
                        'traced_current': current,
                        'traced_peak': peak
                    })
                    
                    tracemalloc.stop()
                    
                except Exception as e:
                    memory_results['errors'].append(f"Memory run {i+1} failed: {str(e)}")
                    
            if memory_readings:
                memory_results['memory_per_run'] = memory_readings
                
                # Calculate statistics
                peak_memories = [r['traced_peak'] for r in memory_readings if r['traced_peak'] > 0]
                if peak_memories:
                    memory_results['peak_memory'] = max(peak_memories)
                    memory_results['average_memory'] = statistics.mean(peak_memories)
                    
                # Check for memory leaks (increasing trend)
                memory_changes = [r['memory_change'] for r in memory_readings]
                if len(memory_changes) > 3:
                    recent_changes = memory_changes[-3:]
                    if all(change > 0 for change in recent_changes):
                        memory_results['memory_leak_detected'] = True
                        
        except Exception as e:
            memory_results['errors'].append(f"Memory benchmark error: {str(e)}")
            
        return memory_results
        
    def _benchmark_cpu_usage(self, file_path: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Benchmark CPU usage during execution."""
        cpu_results = {
            'average_cpu_percent': 0,
            'peak_cpu_percent': 0,
            'cpu_timeline': [],
            'cpu_per_run': [],
            'cpu_efficiency': 0,
            'errors': []
        }
        
        try:
            iterations = min(options.get('iterations', 10), 15)  # Limit CPU benchmarking
            
            all_cpu_readings = []
            
            for i in range(iterations):
                try:
                    cpu_readings = []
                    
                    def monitor_cpu():
                        process = psutil.Process()
                        for _ in range(20):  # Monitor for ~2 seconds
                            try:
                                cpu_readings.append(process.cpu_percent())
                                time.sleep(0.1)
                            except:
                                break
                                
                    # Start CPU monitoring in a separate thread
                    monitor_thread = threading.Thread(target=monitor_cpu)
                    monitor_thread.start()
                    
                    # Execute the file
                    execution_start = time.time()
                    self._execute_file_timed(file_path)
                    execution_time = time.time() - execution_start
                    
                    # Wait for monitoring to complete
                    monitor_thread.join(timeout=3)
                    
                    if cpu_readings:
                        run_result = {
                            'run': i + 1,
                            'cpu_readings': cpu_readings,
                            'average_cpu': statistics.mean(cpu_readings),
                            'peak_cpu': max(cpu_readings),
                            'execution_time': execution_time
                        }
                        cpu_results['cpu_per_run'].append(run_result)
                        all_cpu_readings.extend(cpu_readings)
                        
                except Exception as e:
                    cpu_results['errors'].append(f"CPU run {i+1} failed: {str(e)}")
                    
            if all_cpu_readings:
                cpu_results['average_cpu_percent'] = statistics.mean(all_cpu_readings)
                cpu_results['peak_cpu_percent'] = max(all_cpu_readings)
                cpu_results['cpu_timeline'] = all_cpu_readings
                
                # Calculate CPU efficiency (lower is better for the same work)
                if cpu_results['cpu_per_run']:
                    avg_execution_time = statistics.mean([r['execution_time'] for r in cpu_results['cpu_per_run']])
                    if avg_execution_time > 0:
                        cpu_results['cpu_efficiency'] = cpu_results['average_cpu_percent'] / avg_execution_time
                        
        except Exception as e:
            cpu_results['errors'].append(f"CPU benchmark error: {str(e)}")
            
        return cpu_results
        
    def _calculate_timing_statistics(self, times: List[float]) -> Dict[str, Any]:
        """Calculate comprehensive timing statistics."""
        if not times:
            return {}
            
        stats = {
            'count': len(times),
            'mean': statistics.mean(times),
            'median': statistics.median(times),
            'mode': None,
            'std_dev': 0,
            'variance': 0,
            'min': min(times),
            'max': max(times),
            'range': max(times) - min(times),
            'quartiles': {},
            'percentiles': {},
            'outliers': []
        }
        
        try:
            if len(times) > 1:
                stats['std_dev'] = statistics.stdev(times)
                stats['variance'] = statistics.variance(times)
                
            # Calculate quartiles
            sorted_times = sorted(times)
            n = len(sorted_times)
            stats['quartiles'] = {
                'q1': sorted_times[n // 4] if n >= 4 else sorted_times[0],
                'q2': stats['median'],
                'q3': sorted_times[3 * n // 4] if n >= 4 else sorted_times[-1]
            }
            
            # Calculate percentiles
            stats['percentiles'] = {
                'p95': sorted_times[int(0.95 * n)] if n > 0 else 0,
                'p99': sorted_times[int(0.99 * n)] if n > 0 else 0
            }
            
            # Find outliers (using IQR method)
            if len(sorted_times) >= 4:
                q1, q3 = stats['quartiles']['q1'], stats['quartiles']['q3']
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                stats['outliers'] = [t for t in times if t < lower_bound or t > upper_bound]
                
        except Exception as e:
            stats['errors'] = [f"Statistics calculation error: {str(e)}"]
            
        return stats
        
    def _perform_statistical_analysis(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Perform statistical analysis on benchmark results."""
        analysis = {
            'consistency_score': 0,
            'performance_stability': 'unknown',
            'confidence_interval': {},
            'trend_analysis': {},
            'recommendations': [],
            'errors': []
        }
        
        try:
            # Get execution times for analysis
            times = []
            if 'execution_benchmarks' in results:
                manual_times = results['execution_benchmarks'].get('manual_timing', {}).get('times', [])
                times.extend(manual_times)
                
            if times and len(times) > 5:
                # Calculate consistency score (inverse of coefficient of variation)
                mean_time = statistics.mean(times)
                std_time = statistics.stdev(times) if len(times) > 1 else 0
                cv = (std_time / mean_time) if mean_time > 0 else 0
                analysis['consistency_score'] = max(0, 100 - (cv * 100))
                
                # Determine performance stability
                if cv < 0.05:
                    analysis['performance_stability'] = 'excellent'
                elif cv < 0.1:
                    analysis['performance_stability'] = 'good'
                elif cv < 0.2:
                    analysis['performance_stability'] = 'fair'
                else:
                    analysis['performance_stability'] = 'poor'
                    
                # Calculate confidence interval (95%)
                if len(times) > 2:
                    import math
                    margin_error = 1.96 * (std_time / math.sqrt(len(times)))
                    analysis['confidence_interval'] = {
                        'lower': mean_time - margin_error,
                        'upper': mean_time + margin_error,
                        'confidence': 95
                    }
                    
                # Simple trend analysis
                if len(times) >= 10:
                    first_half = times[:len(times)//2]
                    second_half = times[len(times)//2:]
                    first_avg = statistics.mean(first_half)
                    second_avg = statistics.mean(second_half)
                    
                    trend_change = ((second_avg - first_avg) / first_avg) * 100
                    analysis['trend_analysis'] = {
                        'trend_direction': 'improving' if trend_change < -5 else 'degrading' if trend_change > 5 else 'stable',
                        'trend_magnitude': abs(trend_change),
                        'first_half_avg': first_avg,
                        'second_half_avg': second_avg
                    }
                    
                # Generate recommendations
                if analysis['performance_stability'] == 'poor':
                    analysis['recommendations'].append("High performance variability detected. Consider investigating environmental factors or optimizing variable operations.")
                    
                if analysis.get('trend_analysis', {}).get('trend_direction') == 'degrading':
                    analysis['recommendations'].append("Performance degradation trend detected. This might indicate memory leaks or resource accumulation.")
                    
        except Exception as e:
            analysis['errors'].append(f"Statistical analysis error: {str(e)}")
            
        return analysis
        
    def _run_comparative_analysis(self, file_path: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Run comparative analysis with different scenarios."""
        comparative = {
            'different_inputs': {},
            'cold_vs_warm_start': {},
            'memory_pressure_test': {},
            'concurrent_execution': {},
            'errors': []
        }
        
        try:
            # Test cold vs warm start (if possible)
            comparative['cold_vs_warm_start'] = self._compare_cold_warm_start(file_path)
            
            # Test under memory pressure (if safe)
            comparative['memory_pressure_test'] = self._test_memory_pressure(file_path)
            
            # Test concurrent execution (if safe)
            comparative['concurrent_execution'] = self._test_concurrent_execution(file_path)
            
        except Exception as e:
            comparative['errors'].append(f"Comparative analysis error: {str(e)}")
            
        return comparative
        
    def _compare_cold_warm_start(self, file_path: str) -> Dict[str, Any]:
        """Compare cold start vs warm start performance."""
        comparison = {
            'cold_start_time': 0,
            'warm_start_times': [],
            'improvement_factor': 0,
            'errors': []
        }
        
        try:
            # Cold start (first execution)
            cold_time = self._execute_file_timed(file_path)
            comparison['cold_start_time'] = cold_time
            
            # Warm starts (subsequent executions)
            warm_times = []
            for _ in range(5):
                warm_time = self._execute_file_timed(file_path)
                warm_times.append(warm_time)
                
            comparison['warm_start_times'] = warm_times
            
            if warm_times and cold_time > 0:
                avg_warm_time = statistics.mean(warm_times)
                comparison['improvement_factor'] = cold_time / avg_warm_time if avg_warm_time > 0 else 1
                
        except Exception as e:
            comparison['errors'].append(f"Cold/warm comparison error: {str(e)}")
            
        return comparison
        
    def _test_memory_pressure(self, file_path: str) -> Dict[str, Any]:
        """Test performance under memory pressure."""
        pressure_test = {
            'normal_performance': 0,
            'under_pressure_performance': 0,
            'degradation_factor': 0,
            'errors': []
        }
        
        try:
            # Normal performance
            normal_time = self._execute_file_timed(file_path)
            pressure_test['normal_performance'] = normal_time
            
            # Create memory pressure (allocate some memory)
            try:
                # Allocate 100MB of memory
                memory_hog = [0] * (100 * 1024 * 1024 // 8)  # 8 bytes per int
                
                # Test performance under pressure
                pressure_time = self._execute_file_timed(file_path)
                pressure_test['under_pressure_performance'] = pressure_time
                
                # Calculate degradation
                if normal_time > 0:
                    pressure_test['degradation_factor'] = pressure_time / normal_time
                    
                # Clean up
                del memory_hog
                
            except MemoryError:
                pressure_test['errors'].append("Could not allocate memory for pressure test")
                
        except Exception as e:
            pressure_test['errors'].append(f"Memory pressure test error: {str(e)}")
            
        return pressure_test
        
    def _test_concurrent_execution(self, file_path: str) -> Dict[str, Any]:
        """Test performance with concurrent execution."""
        concurrent_test = {
            'single_thread_time': 0,
            'concurrent_times': [],
            'scalability_factor': 0,
            'thread_count': 0,
            'errors': []
        }
        
        try:
            # Single thread performance
            single_time = self._execute_file_timed(file_path)
            concurrent_test['single_thread_time'] = single_time
            
            # Concurrent execution (2-4 threads)
            thread_count = min(multiprocessing.cpu_count(), 4)
            concurrent_test['thread_count'] = thread_count
            
            concurrent_times = []
            
            def run_concurrent():
                try:
                    time_taken = self._execute_file_timed(file_path)
                    concurrent_times.append(time_taken)
                except:
                    pass
                    
            # Run concurrent executions
            threads = []
            start_time = time.time()
            
            for _ in range(thread_count):
                thread = threading.Thread(target=run_concurrent)
                threads.append(thread)
                thread.start()
                
            for thread in threads:
                thread.join(timeout=30)
                
            total_concurrent_time = time.time() - start_time
            
            concurrent_test['concurrent_times'] = concurrent_times
            concurrent_test['total_concurrent_time'] = total_concurrent_time
            
            # Calculate scalability factor
            if single_time > 0 and concurrent_times:
                expected_time = single_time * thread_count
                concurrent_test['scalability_factor'] = expected_time / total_concurrent_time
                
        except Exception as e:
            concurrent_test['errors'].append(f"Concurrent execution test error: {str(e)}")
            
        return concurrent_test 