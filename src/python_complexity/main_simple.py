#!/usr/bin/env python3
"""
Python Code Complexity and Performance Analyzer (Simplified Version)
A comprehensive tool for analyzing code performance, complexity, and benchmarking.
This version works without matplotlib to avoid NumPy compatibility issues.
"""

import os
import sys
from pathlib import Path

# Add current directory to path when running as script
if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)

import wx
import threading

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


class SimpleResultsPanel(wx.Panel):
    """Simplified results panel without charts."""

    def __init__(self, parent):
        super().__init__(parent)
        self.results_data = {}
        self.init_ui()

    def init_ui(self):
        """Initialize the results UI."""
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Create notebook for different result views
        self.notebook = wx.Notebook(self)

        # Summary Panel
        self.summary_panel = self.create_summary_panel(self.notebook)
        self.notebook.AddPage(self.summary_panel, "Summary")

        # Performance Panel
        self.performance_panel = self.create_performance_panel(self.notebook)
        self.notebook.AddPage(self.performance_panel, "Performance")

        # Complexity Panel
        self.complexity_panel = self.create_complexity_panel(self.notebook)
        self.notebook.AddPage(self.complexity_panel, "Complexity")

        # Benchmarks Panel
        self.benchmarks_panel = self.create_benchmarks_panel(self.notebook)
        self.notebook.AddPage(self.benchmarks_panel, "Benchmarks")

        # Raw Data Panel
        self.raw_data_panel = self.create_raw_data_panel(self.notebook)
        self.notebook.AddPage(self.raw_data_panel, "Raw Data")

        sizer.Add(self.notebook, 1, wx.EXPAND | wx.ALL, 5)
        self.SetSizer(sizer)

    def create_summary_panel(self, parent):
        """Create the summary panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel, label="Analysis Summary")
        title_font = wx.Font(16, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL,
                             wx.FONTWEIGHT_BOLD)
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL | wx.CENTER, 10)

        # Summary text control
        self.summary_text = wx.TextCtrl(panel,
                                        style=wx.TE_MULTILINE | wx.TE_READONLY
                                        | wx.TE_WORDWRAP)
        self.summary_text.SetFont(
            wx.Font(10, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL,
                    wx.FONTWEIGHT_NORMAL))
        sizer.Add(self.summary_text, 1, wx.EXPAND | wx.ALL, 10)

        panel.SetSizer(sizer)
        return panel

    def create_performance_panel(self, parent):
        """Create the performance analysis panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Performance details
        performance_details_box = wx.StaticBox(
            panel, label="Performance Analysis Results")
        performance_details_sizer = wx.StaticBoxSizer(performance_details_box,
                                                      wx.VERTICAL)

        self.performance_details = wx.TextCtrl(panel,
                                               style=wx.TE_MULTILINE
                                               | wx.TE_READONLY)
        self.performance_details.SetFont(
            wx.Font(9, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL,
                    wx.FONTWEIGHT_NORMAL))
        performance_details_sizer.Add(self.performance_details, 1,
                                      wx.EXPAND | wx.ALL, 5)

        sizer.Add(performance_details_sizer, 1, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(sizer)
        return panel

    def create_complexity_panel(self, parent):
        """Create the complexity analysis panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Complexity overview
        overview_box = wx.StaticBox(panel, label="Complexity Overview")
        overview_sizer = wx.StaticBoxSizer(overview_box, wx.HORIZONTAL)

        # Overall complexity
        overall_sizer = wx.BoxSizer(wx.VERTICAL)
        overall_sizer.Add(
            wx.StaticText(panel, label="Overall Time Complexity:"), 0, wx.ALL,
            2)
        self.overall_time_complexity = wx.StaticText(panel, label="O(1)")
        complexity_font = wx.Font(14, wx.FONTFAMILY_DEFAULT,
                                  wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        self.overall_time_complexity.SetFont(complexity_font)
        overall_sizer.Add(self.overall_time_complexity, 0, wx.ALL, 2)

        overall_sizer.Add(
            wx.StaticText(panel, label="Overall Space Complexity:"), 0, wx.ALL,
            2)
        self.overall_space_complexity = wx.StaticText(panel, label="O(1)")
        self.overall_space_complexity.SetFont(complexity_font)
        overall_sizer.Add(self.overall_space_complexity, 0, wx.ALL, 2)

        overview_sizer.Add(overall_sizer, 0, wx.ALL, 10)

        sizer.Add(overview_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Complexity details
        details_box = wx.StaticBox(panel, label="Detailed Complexity Analysis")
        details_sizer = wx.StaticBoxSizer(details_box, wx.VERTICAL)

        self.complexity_details = wx.TextCtrl(panel,
                                              style=wx.TE_MULTILINE
                                              | wx.TE_READONLY)
        self.complexity_details.SetFont(
            wx.Font(9, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL,
                    wx.FONTWEIGHT_NORMAL))
        details_sizer.Add(self.complexity_details, 1, wx.EXPAND | wx.ALL, 5)

        sizer.Add(details_sizer, 1, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(sizer)
        return panel

    def create_benchmarks_panel(self, parent):
        """Create the benchmarks panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Detailed benchmark results
        details_box = wx.StaticBox(panel, label="Benchmark Results")
        details_sizer = wx.StaticBoxSizer(details_box, wx.VERTICAL)

        self.benchmark_details = wx.TextCtrl(panel,
                                             style=wx.TE_MULTILINE
                                             | wx.TE_READONLY)
        self.benchmark_details.SetFont(
            wx.Font(9, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL,
                    wx.FONTWEIGHT_NORMAL))
        details_sizer.Add(self.benchmark_details, 1, wx.EXPAND | wx.ALL, 5)

        sizer.Add(details_sizer, 1, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(sizer)
        return panel

    def create_raw_data_panel(self, parent):
        """Create the raw data panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Controls
        controls_sizer = wx.BoxSizer(wx.HORIZONTAL)

        save_btn = wx.Button(panel, label="Save Raw Data")
        save_btn.Bind(wx.EVT_BUTTON, self.on_save_raw_data)

        controls_sizer.Add(save_btn, 0, wx.ALL, 5)

        sizer.Add(controls_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Raw data display
        self.raw_data_text = wx.TextCtrl(panel,
                                         style=wx.TE_MULTILINE
                                         | wx.TE_READONLY)
        self.raw_data_text.SetFont(
            wx.Font(9, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL,
                    wx.FONTWEIGHT_NORMAL))
        sizer.Add(self.raw_data_text, 1, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(sizer)
        return panel

    def update_results(self, results):
        """Update the results display with new data."""

        self.results_data = results
        self.update_summary_panel()
        self.update_performance_panel()
        self.update_complexity_panel()
        self.update_benchmarks_panel()
        self.update_raw_data_panel()

    def update_summary_panel(self):
        """Update the summary panel."""

        if not self.results_data:
            return

        summary_text = "ANALYSIS SUMMARY\n"
        summary_text += "=" * 50 + "\n\n"

        # Files analyzed
        file_count = len(self.results_data)
        summary_text += f"Files Analyzed: {file_count}\n\n"

        for file_path, file_results in self.results_data.items():
            summary_text += f"File: {file_path}\n"
            summary_text += "-" * 40 + "\n"

            # Performance summary
            if 'performance' in file_results:
                perf = file_results['performance']
                if 'execution_time' in perf and perf['execution_time']:
                    avg_time = perf['execution_time'].get('execution_time', 0)
                    summary_text += f"  Average Execution Time: {avg_time:.6f}s\n"

                if 'memory_usage' in perf and perf['memory_usage']:
                    peak_memory = perf['memory_usage'].get(
                        'peak_memory', 0) / (1024 * 1024)  # Convert to MB
                    summary_text += f"  Peak Memory Usage: {peak_memory:.2f} MB\n"

            # Complexity summary
            if 'complexity' in file_results:
                comp = file_results['complexity']
                summary_text += f"  Time Complexity: {comp.get('overall_time_complexity', 'Unknown')}\n"
                summary_text += f"  Space Complexity: {comp.get('overall_space_complexity', 'Unknown')}\n"
                summary_text += f"  Functions Analyzed: {len(comp.get('function_complexities', []))}\n"

                hotspots = comp.get('complexity_hotspots', [])
                if hotspots:
                    summary_text += f"  Complexity Hotspots: {len(hotspots)}\n"

            summary_text += "\n"

        self.summary_text.SetValue(summary_text)

    def update_performance_panel(self):
        """Update the performance panel."""

        details_text = "PERFORMANCE ANALYSIS RESULTS\n"
        details_text += "=" * 50 + "\n\n"

        for file_path, file_results in self.results_data.items():
            if 'performance' in file_results:
                details_text += f"Performance Details for {file_path}:\n"
                details_text += "-" * 50 + "\n"

                perf = file_results['performance']

                # Basic metrics
                details_text += f"File size: {perf.get('file_size', 0):,} bytes\n"
                details_text += f"Line count: {perf.get('line_count', 0):,}\n"
                details_text += f"Functions: {perf.get('function_count', 0)}\n"
                details_text += f"Classes: {perf.get('class_count', 0)}\n\n"

                # Execution time
                if 'execution_time' in perf and perf['execution_time']:
                    exec_time = perf['execution_time']
                    details_text += "Execution Time Analysis:\n"
                    details_text += f"  Average time: {exec_time.get('execution_time', 0):.6f}s\n"
                    details_text += f"  Min time: {exec_time.get('min_time', 0):.6f}s\n"
                    details_text += f"  Max time: {exec_time.get('max_time', 0):.6f}s\n"
                    details_text += f"  Iterations: {exec_time.get('iterations', 0)}\n\n"

                # Memory usage
                if 'memory_usage' in perf and perf['memory_usage']:
                    memory = perf['memory_usage']
                    peak_mb = memory.get('peak_memory', 0) / (1024 * 1024)
                    avg_mb = memory.get('average_memory', 0) / (1024 * 1024)
                    details_text += "Memory Usage Analysis:\n"
                    details_text += f"  Peak memory: {peak_mb:.2f} MB\n"
                    details_text += f"  Average memory: {avg_mb:.2f} MB\n\n"

                details_text += "\n"

        self.performance_details.SetValue(details_text)

    def update_complexity_panel(self):
        """Update the complexity panel."""

        # Update overall complexity
        overall_time = "O(1)"
        overall_space = "O(1)"

        for file_results in self.results_data.values():
            if 'complexity' in file_results:
                comp = file_results['complexity']
                file_time = comp.get('overall_time_complexity', 'O(1)')
                file_space = comp.get('overall_space_complexity', 'O(1)')

                # Use worst complexity across all files
                if self._complexity_worse_than(file_time, overall_time):
                    overall_time = file_time
                if self._complexity_worse_than(file_space, overall_space):
                    overall_space = file_space

        self.overall_time_complexity.SetLabel(overall_time)
        self.overall_space_complexity.SetLabel(overall_space)

        # Set color based on complexity
        if overall_time in ['O(n²)', 'O(n³)', 'O(2^n)', 'O(n!)']:
            self.overall_time_complexity.SetForegroundColour(
                wx.Colour(255, 0, 0))  # Red
        elif overall_time in ['O(n log n)', 'O(n)']:
            self.overall_time_complexity.SetForegroundColour(
                wx.Colour(255, 165, 0))  # Orange
        else:
            self.overall_time_complexity.SetForegroundColour(
                wx.Colour(0, 128, 0))  # Green

        # Update complexity details
        details_text = "COMPLEXITY ANALYSIS RESULTS\n"
        details_text += "=" * 50 + "\n\n"

        for file_path, file_results in self.results_data.items():
            if 'complexity' in file_results:
                comp = file_results['complexity']
                details_text += f"Complexity Analysis for {file_path}:\n"
                details_text += "-" * 50 + "\n"

                details_text += f"Overall Time Complexity: {comp.get('overall_time_complexity', 'Unknown')}\n"
                details_text += f"Overall Space Complexity: {comp.get('overall_space_complexity', 'Unknown')}\n\n"

                # Function complexities
                functions = comp.get('function_complexities', [])
                if functions:
                    details_text += "Function Complexity Details:\n"
                    for func in functions:
                        details_text += f"  {func.get('name', 'Unknown')}:\n"
                        details_text += f"    Time: {func.get('time_complexity', 'O(1)')}\n"
                        details_text += f"    Space: {func.get('space_complexity', 'O(1)')}\n"
                        details_text += f"    Cyclomatic: {func.get('cyclomatic_complexity', 1)}\n"
                        details_text += f"    Loop depth: {func.get('loop_nesting_depth', 0)}\n"
                        details_text += f"    Recursive calls: {func.get('recursive_calls', 0)}\n\n"

                # Hotspots
                hotspots = comp.get('complexity_hotspots', [])
                if hotspots:
                    details_text += "Complexity Hotspots:\n"
                    for hotspot in hotspots:
                        details_text += f"  {hotspot.get('function', 'Unknown')} (line {hotspot.get('line', 'N/A')})\n"
                        details_text += f"    Priority: {hotspot.get('priority', 'medium')}\n"
                        if 'time_complexity' in hotspot:
                            details_text += f"    Complexity: {hotspot['time_complexity']}\n"
                        details_text += "\n"

                # Recommendations
                recommendations = comp.get('recommendations', [])
                if recommendations:
                    details_text += "Optimization Recommendations:\n"
                    for i, rec in enumerate(recommendations, 1):
                        details_text += f"  {i}. {rec}\n"

                details_text += "\n"

        self.complexity_details.SetValue(details_text)

    def update_benchmarks_panel(self):
        """Update the benchmarks panel."""

        details_text = "BENCHMARK RESULTS\n"
        details_text += "=" * 50 + "\n\n"

        for file_path, file_results in self.results_data.items():
            if 'benchmark' in file_results:
                details_text += f"Benchmark Results for {file_path}:\n"
                details_text += "-" * 50 + "\n"

                bench = file_results['benchmark']

                # Execution benchmarks
                if 'execution_benchmarks' in bench:
                    exec_bench = bench['execution_benchmarks']
                    details_text += "Execution Benchmarks:\n"

                    if 'manual_timing' in exec_bench:
                        manual = exec_bench['manual_timing']
                        details_text += f"  Successful runs: {manual.get('successful_runs', 0)}\n"
                        details_text += f"  Failed runs: {manual.get('failed_runs', 0)}\n"
                        details_text += f"  Average time: {manual.get('average_time', 0):.6f}s\n"
                        details_text += f"  Median time: {manual.get('median_time', 0):.6f}s\n"
                        details_text += f"  Min time: {manual.get('min_time', 0):.6f}s\n"
                        details_text += f"  Max time: {manual.get('max_time', 0):.6f}s\n"
                        details_text += f"  Std deviation: {manual.get('std_deviation', 0):.6f}s\n\n"

                # Memory benchmarks
                if 'memory_benchmarks' in bench:
                    memory_bench = bench['memory_benchmarks']
                    peak_mb = memory_bench.get('peak_memory',
                                               0) / (1024 * 1024)
                    avg_mb = memory_bench.get('average_memory',
                                              0) / (1024 * 1024)

                    details_text += "Memory Benchmarks:\n"
                    details_text += f"  Peak memory: {peak_mb:.2f} MB\n"
                    details_text += f"  Average memory: {avg_mb:.2f} MB\n"
                    details_text += f"  Memory leak detected: {memory_bench.get('memory_leak_detected', False)}\n\n"

                # Statistical analysis
                if 'statistical_analysis' in bench:
                    stats = bench['statistical_analysis']
                    details_text += "Statistical Analysis:\n"
                    details_text += f"  Performance stability: {stats.get('performance_stability', 'unknown')}\n"
                    details_text += f"  Consistency score: {stats.get('consistency_score', 0):.1f}%\n\n"

                details_text += "\n"

        self.benchmark_details.SetValue(details_text)

    def update_raw_data_panel(self):
        """Update the raw data panel."""

        import json
        formatted_data = json.dumps(self.results_data, indent=2, default=str)
        self.raw_data_text.SetValue(formatted_data)

    def _complexity_worse_than(self, complexity1: str,
                               complexity2: str) -> bool:
        """Check if complexity1 is worse than complexity2."""

        complexity_order = {
            'O(1)': 0,
            'O(log n)': 1,
            'O(n)': 2,
            'O(n log n)': 3,
            'O(n²)': 4,
            'O(n³)': 5,
            'O(2^n)': 6,
            'O(n!)': 7
        }

        order1 = complexity_order.get(complexity1, 0)
        order2 = complexity_order.get(complexity2, 0)

        return order1 > order2

    def on_save_raw_data(self, event):
        """Save raw data to file."""

        wildcard = "JSON files (*.json)|*.json|Text files (*.txt)|*.txt"
        dlg = wx.FileDialog(self,
                            "Save Raw Data",
                            wildcard=wildcard,
                            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT)

        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath()

            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(self.raw_data_text.GetValue())
                wx.MessageBox(f"Data saved to {path}", "Success",
                              wx.OK | wx.ICON_INFORMATION)
            except Exception as e:
                wx.MessageBox(f"Error saving file: {str(e)}", "Error",
                              wx.OK | wx.ICON_ERROR)

        dlg.Destroy()


class CodeAnalyzerFrame(wx.Frame):
    """Main frame for the code analyzer application."""

    def __init__(self):
        super().__init__(None,
                         title="Python Code Complexity & Performance Analyzer",
                         size=(1200, 800))

        self.analyzer = PerformanceAnalyzer()
        self.complexity_analyzer = ComplexityAnalyzer()
        self.benchmark_runner = BenchmarkRunner()

        self.init_ui()
        self.Center()

    def init_ui(self):
        """Initialize the user interface."""

        # Create main panel
        main_panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Create notebook for different tabs
        notebook = wx.Notebook(main_panel)

        # File Selection Panel
        file_panel = self.create_file_selection_panel(notebook)
        notebook.AddPage(file_panel, "File Selection")

        # Analysis Options Panel
        options_panel = self.create_analysis_options_panel(notebook)
        notebook.AddPage(options_panel, "Analysis Options")

        # Results Panel
        self.results_panel = SimpleResultsPanel(notebook)
        notebook.AddPage(self.results_panel, "Results")

        # Add notebook to main sizer
        main_sizer.Add(notebook, 1, wx.EXPAND | wx.ALL, 5)

        # Status bar
        self.CreateStatusBar()
        self.SetStatusText("Ready to analyze code...")

        # Menu bar
        self.create_menu_bar()

        main_panel.SetSizer(main_sizer)

    def create_file_selection_panel(self, parent):
        """Create the file selection panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel,
                              label="Select Files/Directories to Analyze")
        title_font = wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL,
                             wx.FONTWEIGHT_BOLD)
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL | wx.CENTER, 10)

        # File selection section
        file_box = wx.StaticBox(panel, label="Target Selection")
        file_box_sizer = wx.StaticBoxSizer(file_box, wx.VERTICAL)

        # Path input
        path_sizer = wx.BoxSizer(wx.HORIZONTAL)
        path_label = wx.StaticText(panel, label="Path:")
        self.path_ctrl = wx.TextCtrl(panel, size=(400, -1))
        browse_btn = wx.Button(panel, label="Browse...")
        browse_btn.Bind(wx.EVT_BUTTON, self.on_browse)

        path_sizer.Add(path_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        path_sizer.Add(self.path_ctrl, 1, wx.ALL | wx.EXPAND, 5)
        path_sizer.Add(browse_btn, 0, wx.ALL, 5)

        # Selection type
        type_sizer = wx.BoxSizer(wx.HORIZONTAL)
        type_label = wx.StaticText(panel, label="Type:")
        self.type_choice = wx.Choice(
            panel, choices=["Single File", "Directory", "Module"])
        self.type_choice.SetSelection(0)

        type_sizer.Add(type_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        type_sizer.Add(self.type_choice, 0, wx.ALL, 5)

        # File filter
        filter_sizer = wx.BoxSizer(wx.HORIZONTAL)
        filter_label = wx.StaticText(panel, label="File Filter:")
        self.filter_ctrl = wx.TextCtrl(panel, value="*.py")

        filter_sizer.Add(filter_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        filter_sizer.Add(self.filter_ctrl, 1, wx.ALL | wx.EXPAND, 5)

        file_box_sizer.Add(path_sizer, 0, wx.EXPAND | wx.ALL, 5)
        file_box_sizer.Add(type_sizer, 0, wx.EXPAND | wx.ALL, 5)
        file_box_sizer.Add(filter_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Selected files list
        list_box = wx.StaticBox(panel, label="Selected Files")
        list_box_sizer = wx.StaticBoxSizer(list_box, wx.VERTICAL)

        self.file_list = wx.ListCtrl(panel,
                                     style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.file_list.AppendColumn("File Path", width=400)
        self.file_list.AppendColumn("Size", width=100)
        self.file_list.AppendColumn("Lines", width=100)

        list_box_sizer.Add(self.file_list, 1, wx.EXPAND | wx.ALL, 5)

        # Buttons
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        add_btn = wx.Button(panel, label="Add Files")
        remove_btn = wx.Button(panel, label="Remove Selected")
        clear_btn = wx.Button(panel, label="Clear All")

        add_btn.Bind(wx.EVT_BUTTON, self.on_add_files)
        remove_btn.Bind(wx.EVT_BUTTON, self.on_remove_file)
        clear_btn.Bind(wx.EVT_BUTTON, self.on_clear_files)

        btn_sizer.Add(add_btn, 0, wx.ALL, 5)
        btn_sizer.Add(remove_btn, 0, wx.ALL, 5)
        btn_sizer.Add(clear_btn, 0, wx.ALL, 5)

        # Add to main sizer
        sizer.Add(file_box_sizer, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(list_box_sizer, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(btn_sizer, 0, wx.CENTER | wx.ALL, 10)

        panel.SetSizer(sizer)
        return panel

    def create_analysis_options_panel(self, parent):
        """Create the analysis options panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel, label="Analysis Configuration")
        title_font = wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL,
                             wx.FONTWEIGHT_BOLD)
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL | wx.CENTER, 10)

        # Analysis types
        analysis_box = wx.StaticBox(panel, label="Analysis Types")
        analysis_sizer = wx.StaticBoxSizer(analysis_box, wx.VERTICAL)

        self.performance_cb = wx.CheckBox(
            panel, label="Performance Analysis (Speed & Memory)")
        self.complexity_cb = wx.CheckBox(
            panel, label="Complexity Analysis (Time & Space)")
        self.benchmark_cb = wx.CheckBox(panel, label="Benchmarking")
        self.static_analysis_cb = wx.CheckBox(panel,
                                              label="Static Code Analysis")

        # Set defaults
        self.performance_cb.SetValue(True)
        self.complexity_cb.SetValue(True)
        self.benchmark_cb.SetValue(True)
        self.static_analysis_cb.SetValue(True)

        analysis_sizer.Add(self.performance_cb, 0, wx.ALL, 5)
        analysis_sizer.Add(self.complexity_cb, 0, wx.ALL, 5)
        analysis_sizer.Add(self.benchmark_cb, 0, wx.ALL, 5)
        analysis_sizer.Add(self.static_analysis_cb, 0, wx.ALL, 5)

        # Benchmark options
        bench_box = wx.StaticBox(panel, label="Benchmark Options")
        bench_sizer = wx.StaticBoxSizer(bench_box, wx.VERTICAL)

        iterations_sizer = wx.BoxSizer(wx.HORIZONTAL)
        iterations_label = wx.StaticText(panel, label="Iterations:")
        self.iterations_ctrl = wx.SpinCtrl(panel, value="10", min=1, max=100)
        iterations_sizer.Add(iterations_label, 0,
                             wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        iterations_sizer.Add(self.iterations_ctrl, 0, wx.ALL, 5)

        warmup_sizer = wx.BoxSizer(wx.HORIZONTAL)
        warmup_label = wx.StaticText(panel, label="Warmup runs:")
        self.warmup_ctrl = wx.SpinCtrl(panel, value="3", min=0, max=20)
        warmup_sizer.Add(warmup_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        warmup_sizer.Add(self.warmup_ctrl, 0, wx.ALL, 5)

        bench_sizer.Add(iterations_sizer, 0, wx.EXPAND | wx.ALL, 5)
        bench_sizer.Add(warmup_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Run button
        run_btn = wx.Button(panel, label="Start Analysis", size=(200, 40))
        run_btn.Bind(wx.EVT_BUTTON, self.on_run_analysis)
        run_btn_font = wx.Font(12, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL,
                               wx.FONTWEIGHT_BOLD)
        run_btn.SetFont(run_btn_font)

        # Add to main sizer
        sizer.Add(analysis_sizer, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(bench_sizer, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(run_btn, 0, wx.CENTER | wx.ALL, 20)

        panel.SetSizer(sizer)
        return panel

    def create_menu_bar(self):
        """Create the menu bar."""

        menubar = wx.MenuBar()

        # File menu
        file_menu = wx.Menu()
        exit_item = file_menu.Append(wx.ID_EXIT, "E&xit\tCtrl+Q")

        # Help menu
        help_menu = wx.Menu()
        about_item = help_menu.Append(wx.ID_ABOUT, "&About")

        menubar.Append(file_menu, "&File")
        menubar.Append(help_menu, "&Help")

        self.SetMenuBar(menubar)

        # Bind events
        self.Bind(wx.EVT_MENU, self.on_exit, exit_item)
        self.Bind(wx.EVT_MENU, self.on_about, about_item)

    def on_browse(self, event):
        """Handle browse button click."""

        if self.type_choice.GetSelection() == 1:  # Directory
            dlg = wx.DirDialog(self, "Choose directory")
        else:  # File
            wildcard = "Python files (*.py)|*.py|All files (*.*)|*.*"
            dlg = wx.FileDialog(self, "Choose file", wildcard=wildcard)

        if dlg.ShowModal() == wx.ID_OK:
            self.path_ctrl.SetValue(dlg.GetPath())
        dlg.Destroy()

    def on_add_files(self, event):
        """Add files to the analysis list."""

        path = self.path_ctrl.GetValue()
        if not path:
            wx.MessageBox("Please select a path first.", "No Path Selected",
                          wx.OK | wx.ICON_WARNING)
            return

        try:
            files_added = 0
            if self.type_choice.GetSelection() == 1:  # Directory
                # Add all Python files in directory
                path_obj = Path(path)
                pattern = self.filter_ctrl.GetValue()
                for file_path in path_obj.rglob(pattern):
                    if file_path.is_file():
                        self.add_file_to_list(str(file_path))
                        files_added += 1
            else:  # Single file
                self.add_file_to_list(path)
                files_added = 1

            self.SetStatusText(f"Added {files_added} file(s) to analysis list")

        except Exception as e:
            wx.MessageBox(f"Error adding files: {str(e)}", "Error",
                          wx.OK | wx.ICON_ERROR)

    def add_file_to_list(self, file_path):
        """Add a single file to the list."""

        # Check if already exists
        for i in range(self.file_list.GetItemCount()):
            if self.file_list.GetItemText(i, 0) == file_path:
                return  # Already exists

        try:
            # Get file info
            path_obj = Path(file_path)
            size = path_obj.stat().st_size

            # Count lines
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = sum(1 for _ in f)

            # Add to list
            index = self.file_list.InsertItem(self.file_list.GetItemCount(),
                                              file_path)
            self.file_list.SetItem(index, 1, f"{size:,} bytes")
            self.file_list.SetItem(index, 2, f"{lines:,} lines")

        except Exception as e:
            print(f"Warning: Could not process {file_path}: {e}")

    def on_remove_file(self, event):
        """Remove selected file from list."""

        selected = self.file_list.GetFirstSelected()
        if selected != -1:
            self.file_list.DeleteItem(selected)

    def on_clear_files(self, event):
        """Clear all files from list."""
        self.file_list.DeleteAllItems()

    def on_run_analysis(self, event):
        """Start the analysis process."""
        if self.file_list.GetItemCount() == 0:
            wx.MessageBox("Please add files to analyze first.",
                          "No Files Selected", wx.OK | wx.ICON_WARNING)
            return

        # Get selected files
        files = []
        for i in range(self.file_list.GetItemCount()):
            files.append(self.file_list.GetItemText(i, 0))

        # Get options
        options = {
            'performance': self.performance_cb.GetValue(),
            'complexity': self.complexity_cb.GetValue(),
            'benchmark': self.benchmark_cb.GetValue(),
            'static_analysis': self.static_analysis_cb.GetValue(),
            'iterations': self.iterations_ctrl.GetValue(),
            'warmup': self.warmup_ctrl.GetValue()
        }

        # Start analysis in separate thread
        self.SetStatusText("Starting analysis...")
        analysis_thread = threading.Thread(target=self.run_analysis_thread,
                                           args=(files, options))
        analysis_thread.daemon = True
        analysis_thread.start()

    def run_analysis_thread(self, files, options):
        """Run analysis in separate thread."""

        try:
            wx.CallAfter(self.SetStatusText, "Running analysis...")

            results = {}
            total_files = len(files)

            for i, file_path in enumerate(files):
                wx.CallAfter(
                    self.SetStatusText,
                    f"Analyzing {i+1}/{total_files}: {Path(file_path).name}")

                file_results = {}

                if options['complexity']:
                    file_results[
                        'complexity'] = self.complexity_analyzer.analyze_complexity(
                            file_path)

                if options['performance']:
                    file_results[
                        'performance'] = self.analyzer.analyze_performance(
                            file_path, options)

                if options['benchmark']:
                    file_results[
                        'benchmark'] = self.benchmark_runner.run_benchmarks(
                            file_path, options)

                results[file_path] = file_results

            # Update results panel
            wx.CallAfter(self.results_panel.update_results, results)
            wx.CallAfter(self.SetStatusText,
                         f"Analysis complete! Processed {total_files} files.")

        except Exception as e:
            wx.CallAfter(wx.MessageBox, f"Analysis error: {str(e)}", "Error",
                         wx.OK | wx.ICON_ERROR)
            wx.CallAfter(self.SetStatusText, "Analysis failed.")

    def on_exit(self, event):
        """Exit the application."""

        self.Close()

    def on_about(self, event):
        """Show about dialog."""

        info = wx.adv.AboutDialogInfo()
        info.SetName("Python Code Analyzer")
        info.SetVersion("1.0")
        info.SetDescription(
            "A comprehensive tool for analyzing Python code performance, complexity, and benchmarking."
        )
        info.SetCopyright("(C) 2024")

        wx.adv.AboutBox(info)


class CodeAnalyzerApp(wx.App):
    """Main application class."""

    def OnInit(self):
        frame = CodeAnalyzerFrame()
        frame.Show()
        return True


if __name__ == "__main__":
    app = CodeAnalyzerApp()
    app.MainLoop()
