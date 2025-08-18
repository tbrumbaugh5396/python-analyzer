"""
Results Viewer Module
Displays analysis results in a comprehensive tabbed interface.
"""

import wx
import wx.grid
import matplotlib.pyplot as plt
from matplotlib.backends.backend_wxagg import FigureCanvasWxAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np
from typing import Dict, Any, List
import json


class ResultsPanel(wx.Panel):
    """Panel for displaying analysis results."""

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

        # Charts Panel
        self.charts_panel = self.create_charts_panel(self.notebook)
        self.notebook.AddPage(self.charts_panel, "Charts")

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

        # Export button
        export_btn = wx.Button(panel, label="Export Summary")
        export_btn.Bind(wx.EVT_BUTTON, self.on_export_summary)
        sizer.Add(export_btn, 0, wx.ALL | wx.CENTER, 10)

        panel.SetSizer(sizer)
        return panel

    def create_performance_panel(self, parent):
        """Create the performance analysis panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Performance metrics grid
        self.performance_grid = wx.grid.Grid(panel)
        self.performance_grid.CreateGrid(0, 4)
        self.performance_grid.SetColLabelValue(0, "File")
        self.performance_grid.SetColLabelValue(1, "Execution Time (s)")
        self.performance_grid.SetColLabelValue(2, "Memory Usage (MB)")
        self.performance_grid.SetColLabelValue(3, "CPU Usage (%)")

        sizer.Add(wx.StaticText(panel, label="Performance Metrics"), 0, wx.ALL,
                  5)
        sizer.Add(self.performance_grid, 1, wx.EXPAND | wx.ALL, 5)

        # Performance details
        performance_details_box = wx.StaticBox(panel,
                                               label="Performance Details")
        performance_details_sizer = wx.StaticBoxSizer(performance_details_box,
                                                      wx.VERTICAL)

        self.performance_details = wx.TextCtrl(panel,
                                               style=wx.TE_MULTILINE
                                               | wx.TE_READONLY)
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

        # Hotspots
        hotspots_sizer = wx.BoxSizer(wx.VERTICAL)
        hotspots_sizer.Add(wx.StaticText(panel, label="Complexity Hotspots:"),
                           0, wx.ALL, 2)
        self.hotspots_list = wx.ListCtrl(panel,
                                         style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.hotspots_list.AppendColumn("Function", width=150)
        self.hotspots_list.AppendColumn("Complexity", width=100)
        self.hotspots_list.AppendColumn("Priority", width=80)
        hotspots_sizer.Add(self.hotspots_list, 1, wx.EXPAND | wx.ALL, 2)

        overview_sizer.Add(hotspots_sizer, 1, wx.EXPAND | wx.ALL, 10)

        sizer.Add(overview_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Function complexity grid
        self.complexity_grid = wx.grid.Grid(panel)
        self.complexity_grid.CreateGrid(0, 6)
        self.complexity_grid.SetColLabelValue(0, "Function")
        self.complexity_grid.SetColLabelValue(1, "Time Complexity")
        self.complexity_grid.SetColLabelValue(2, "Space Complexity")
        self.complexity_grid.SetColLabelValue(3, "Cyclomatic Complexity")
        self.complexity_grid.SetColLabelValue(4, "Loop Depth")
        self.complexity_grid.SetColLabelValue(5, "Recursive Calls")

        sizer.Add(wx.StaticText(panel, label="Function Complexity Details"), 0,
                  wx.ALL, 5)
        sizer.Add(self.complexity_grid, 1, wx.EXPAND | wx.ALL, 5)

        # Recommendations
        recommendations_box = wx.StaticBox(
            panel, label="Optimization Recommendations")
        recommendations_sizer = wx.StaticBoxSizer(recommendations_box,
                                                  wx.VERTICAL)

        self.recommendations_list = wx.ListCtrl(panel,
                                                style=wx.LC_REPORT
                                                | wx.LC_SINGLE_SEL)
        self.recommendations_list.AppendColumn("Recommendation", width=600)
        recommendations_sizer.Add(self.recommendations_list, 1,
                                  wx.EXPAND | wx.ALL, 5)

        sizer.Add(recommendations_sizer, 1, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(sizer)
        return panel

    def create_benchmarks_panel(self, parent):
        """Create the benchmarks panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Benchmark summary
        summary_box = wx.StaticBox(panel, label="Benchmark Summary")
        summary_sizer = wx.StaticBoxSizer(summary_box, wx.HORIZONTAL)

        # Timing stats
        timing_sizer = wx.BoxSizer(wx.VERTICAL)
        timing_sizer.Add(wx.StaticText(panel, label="Execution Time Stats:"),
                         0, wx.ALL, 2)

        self.avg_time_label = wx.StaticText(panel, label="Average: 0.000s")
        self.min_time_label = wx.StaticText(panel, label="Minimum: 0.000s")
        self.max_time_label = wx.StaticText(panel, label="Maximum: 0.000s")
        self.std_time_label = wx.StaticText(panel, label="Std Dev: 0.000s")

        timing_sizer.Add(self.avg_time_label, 0, wx.ALL, 2)
        timing_sizer.Add(self.min_time_label, 0, wx.ALL, 2)
        timing_sizer.Add(self.max_time_label, 0, wx.ALL, 2)
        timing_sizer.Add(self.std_time_label, 0, wx.ALL, 2)

        summary_sizer.Add(timing_sizer, 0, wx.ALL, 10)

        # Memory stats
        memory_sizer = wx.BoxSizer(wx.VERTICAL)
        memory_sizer.Add(wx.StaticText(panel, label="Memory Stats:"), 0,
                         wx.ALL, 2)

        self.peak_memory_label = wx.StaticText(panel, label="Peak: 0 MB")
        self.avg_memory_label = wx.StaticText(panel, label="Average: 0 MB")
        self.memory_leak_label = wx.StaticText(panel, label="Memory Leak: No")

        memory_sizer.Add(self.peak_memory_label, 0, wx.ALL, 2)
        memory_sizer.Add(self.avg_memory_label, 0, wx.ALL, 2)
        memory_sizer.Add(self.memory_leak_label, 0, wx.ALL, 2)

        summary_sizer.Add(memory_sizer, 0, wx.ALL, 10)

        # Performance stability
        stability_sizer = wx.BoxSizer(wx.VERTICAL)
        stability_sizer.Add(
            wx.StaticText(panel, label="Performance Stability:"), 0, wx.ALL, 2)

        self.consistency_score_label = wx.StaticText(panel,
                                                     label="Consistency: 0%")
        self.stability_rating_label = wx.StaticText(panel,
                                                    label="Rating: Unknown")

        stability_sizer.Add(self.consistency_score_label, 0, wx.ALL, 2)
        stability_sizer.Add(self.stability_rating_label, 0, wx.ALL, 2)

        summary_sizer.Add(stability_sizer, 0, wx.ALL, 10)

        sizer.Add(summary_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Detailed benchmark results
        details_box = wx.StaticBox(panel, label="Detailed Results")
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

    def create_charts_panel(self, parent):
        """Create the charts panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Chart selection
        chart_selection_sizer = wx.BoxSizer(wx.HORIZONTAL)
        chart_label = wx.StaticText(panel, label="Chart Type:")
        self.chart_choice = wx.Choice(panel,
                                      choices=[
                                          "Execution Time Histogram",
                                          "Memory Usage Timeline",
                                          "CPU Usage Timeline",
                                          "Performance Comparison",
                                          "Complexity Distribution"
                                      ])
        self.chart_choice.SetSelection(0)
        self.chart_choice.Bind(wx.EVT_CHOICE, self.on_chart_selection)

        refresh_btn = wx.Button(panel, label="Refresh")
        refresh_btn.Bind(wx.EVT_BUTTON, self.on_refresh_chart)

        chart_selection_sizer.Add(chart_label, 0,
                                  wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        chart_selection_sizer.Add(self.chart_choice, 1, wx.ALL | wx.EXPAND, 5)
        chart_selection_sizer.Add(refresh_btn, 0, wx.ALL, 5)

        sizer.Add(chart_selection_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Matplotlib figure
        self.figure = Figure()
        self.canvas = FigureCanvas(panel, -1, self.figure)
        sizer.Add(self.canvas, 1, wx.EXPAND | wx.ALL, 5)

        # Chart controls
        controls_sizer = wx.BoxSizer(wx.HORIZONTAL)
        save_chart_btn = wx.Button(panel, label="Save Chart")
        save_chart_btn.Bind(wx.EVT_BUTTON, self.on_save_chart)
        controls_sizer.Add(save_chart_btn, 0, wx.ALL, 5)

        sizer.Add(controls_sizer, 0, wx.CENTER | wx.ALL, 5)

        panel.SetSizer(sizer)
        return panel

    def create_raw_data_panel(self, parent):
        """Create the raw data panel."""

        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Controls
        controls_sizer = wx.BoxSizer(wx.HORIZONTAL)

        format_label = wx.StaticText(panel, label="Format:")
        self.format_choice = wx.Choice(
            panel, choices=["JSON", "Pretty Print", "CSV Export"])
        self.format_choice.SetSelection(1)
        self.format_choice.Bind(wx.EVT_CHOICE, self.on_format_change)

        save_btn = wx.Button(panel, label="Save Raw Data")
        save_btn.Bind(wx.EVT_BUTTON, self.on_save_raw_data)

        controls_sizer.Add(format_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL,
                           5)
        controls_sizer.Add(self.format_choice, 0, wx.ALL, 5)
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

    def update_results(self, results: Dict[str, Any]):
        """Update the results display with new data."""

        self.results_data = results

        # Update all panels
        self.update_summary_panel()
        self.update_performance_panel()
        self.update_complexity_panel()
        self.update_benchmarks_panel()
        self.update_charts_panel()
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

            # Benchmark summary
            if 'benchmark' in file_results:
                bench = file_results['benchmark']
                if 'statistical_analysis' in bench:
                    stats = bench['statistical_analysis']
                    stability = stats.get('performance_stability', 'Unknown')
                    summary_text += f"  Performance Stability: {stability}\n"

            summary_text += "\n"

        # Recommendations
        all_recommendations = []
        for file_results in self.results_data.values():
            if 'complexity' in file_results:
                recommendations = file_results['complexity'].get(
                    'recommendations', [])
                all_recommendations.extend(recommendations)

        if all_recommendations:
            summary_text += "RECOMMENDATIONS:\n"
            summary_text += "-" * 20 + "\n"
            for i, rec in enumerate(all_recommendations[:5],
                                    1):  # Limit to top 5
                summary_text += f"{i}. {rec}\n"

        self.summary_text.SetValue(summary_text)

    def update_performance_panel(self):
        """Update the performance panel."""

        if not self.results_data:
            return

        # Clear and resize grid
        if self.performance_grid.GetNumberRows() > 0:
            self.performance_grid.DeleteRows(
                0, self.performance_grid.GetNumberRows())

        # Add data to grid
        for file_path, file_results in self.results_data.items():
            row = self.performance_grid.GetNumberRows()
            self.performance_grid.AppendRows(1)

            file_name = file_path.split('/')[-1]  # Get just filename
            self.performance_grid.SetCellValue(row, 0, file_name)

            # Execution time
            exec_time = "N/A"
            if 'performance' in file_results and 'execution_time' in file_results[
                    'performance']:
                time_data = file_results['performance']['execution_time']
                if time_data and 'execution_time' in time_data:
                    exec_time = f"{time_data['execution_time']:.6f}"
            self.performance_grid.SetCellValue(row, 1, exec_time)

            # Memory usage
            memory_usage = "N/A"
            if 'performance' in file_results and 'memory_usage' in file_results[
                    'performance']:
                memory_data = file_results['performance']['memory_usage']
                if memory_data and 'peak_memory' in memory_data:
                    memory_mb = memory_data['peak_memory'] / (1024 * 1024)
                    memory_usage = f"{memory_mb:.2f}"
            self.performance_grid.SetCellValue(row, 2, memory_usage)

            # CPU usage
            cpu_usage = "N/A"
            if 'performance' in file_results and 'cpu_usage' in file_results[
                    'performance']:
                cpu_data = file_results['performance']['cpu_usage']
                if cpu_data and 'avg_cpu_percent' in cpu_data:
                    cpu_usage = f"{cpu_data['avg_cpu_percent']:.1f}"
            self.performance_grid.SetCellValue(row, 3, cpu_usage)

        # Auto-size columns
        self.performance_grid.AutoSizeColumns()

        # Update performance details
        details_text = ""
        for file_path, file_results in self.results_data.items():
            if 'performance' in file_results:
                details_text += f"Performance Details for {file_path}:\n"
                perf = file_results['performance']

                # Function count and structure
                details_text += f"  Functions: {perf.get('function_count', 0)}\n"
                details_text += f"  Classes: {perf.get('class_count', 0)}\n"
                details_text += f"  Lines of Code: {perf.get('line_count', 0)}\n"

                # Profile stats
                if 'profile_stats' in perf and perf['profile_stats']:
                    profile = perf['profile_stats']
                    details_text += f"  Total Function Calls: {profile.get('total_calls', 0)}\n"
                    details_text += f"  Total Execution Time: {profile.get('total_time', 0):.6f}s\n"

                    # Top functions by time
                    func_stats = profile.get('function_stats', [])
                    if func_stats:
                        details_text += "  Top Time-Consuming Functions:\n"
                        for i, func in enumerate(func_stats[:5], 1):
                            details_text += f"    {i}. {func['function']}: {func['cumulative_time']:.6f}s\n"

                details_text += "\n"

        self.performance_details.SetValue(details_text)

    def update_complexity_panel(self):
        """Update the complexity panel."""

        if not self.results_data:
            return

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

        # Update hotspots
        self.hotspots_list.DeleteAllItems()
        all_hotspots = []

        for file_results in self.results_data.values():
            if 'complexity' in file_results:
                hotspots = file_results['complexity'].get(
                    'complexity_hotspots', [])
                all_hotspots.extend(hotspots)

        # Sort by priority
        all_hotspots.sort(key=lambda x: x.get('priority') == 'high',
                          reverse=True)

        for i, hotspot in enumerate(all_hotspots[:10]):  # Show top 10
            index = self.hotspots_list.InsertItem(
                i, hotspot.get('function', 'Unknown'))
            complexity = hotspot.get(
                'time_complexity', hotspot.get('cyclomatic_complexity', 'N/A'))
            self.hotspots_list.SetItem(index, 1, str(complexity))
            self.hotspots_list.SetItem(index, 2,
                                       hotspot.get('priority', 'medium'))

        # Update function complexity grid
        if self.complexity_grid.GetNumberRows() > 0:
            self.complexity_grid.DeleteRows(
                0, self.complexity_grid.GetNumberRows())

        for file_results in self.results_data.values():
            if 'complexity' in file_results:
                functions = file_results['complexity'].get(
                    'function_complexities', [])

                for func in functions:
                    row = self.complexity_grid.GetNumberRows()
                    self.complexity_grid.AppendRows(1)

                    self.complexity_grid.SetCellValue(
                        row, 0, func.get('name', 'Unknown'))
                    self.complexity_grid.SetCellValue(
                        row, 1, func.get('time_complexity', 'O(1)'))
                    self.complexity_grid.SetCellValue(
                        row, 2, func.get('space_complexity', 'O(1)'))
                    self.complexity_grid.SetCellValue(
                        row, 3, str(func.get('cyclomatic_complexity', 1)))
                    self.complexity_grid.SetCellValue(
                        row, 4, str(func.get('loop_nesting_depth', 0)))
                    self.complexity_grid.SetCellValue(
                        row, 5, str(func.get('recursive_calls', 0)))

        self.complexity_grid.AutoSizeColumns()

        # Update recommendations
        self.recommendations_list.DeleteAllItems()
        all_recommendations = []

        for file_results in self.results_data.values():
            if 'complexity' in file_results:
                recommendations = file_results['complexity'].get(
                    'recommendations', [])
                all_recommendations.extend(recommendations)

        for i, rec in enumerate(all_recommendations):
            self.recommendations_list.InsertItem(i, rec)

    def update_benchmarks_panel(self):
        """Update the benchmarks panel."""

        if not self.results_data:
            return

        # Aggregate benchmark data
        all_times = []
        all_memory_peaks = []
        stability_ratings = []

        for file_results in self.results_data.values():
            if 'benchmark' in file_results:
                bench = file_results['benchmark']

                # Execution times
                if 'execution_benchmarks' in bench:
                    exec_bench = bench['execution_benchmarks']
                    if 'manual_timing' in exec_bench and exec_bench[
                            'manual_timing'].get('times'):
                        all_times.extend(exec_bench['manual_timing']['times'])

                # Memory data
                if 'memory_benchmarks' in bench:
                    memory_bench = bench['memory_benchmarks']
                    peak_memory = memory_bench.get('peak_memory', 0)
                    if peak_memory > 0:
                        all_memory_peaks.append(peak_memory /
                                                (1024 * 1024))  # Convert to MB

                # Stability data
                if 'statistical_analysis' in bench:
                    stats = bench['statistical_analysis']
                    stability = stats.get('performance_stability', 'unknown')
                    stability_ratings.append(stability)

        # Update timing stats
        if all_times:
            import statistics
            self.avg_time_label.SetLabel(
                f"Average: {statistics.mean(all_times):.6f}s")
            self.min_time_label.SetLabel(f"Minimum: {min(all_times):.6f}s")
            self.max_time_label.SetLabel(f"Maximum: {max(all_times):.6f}s")
            if len(all_times) > 1:
                self.std_time_label.SetLabel(
                    f"Std Dev: {statistics.stdev(all_times):.6f}s")

        # Update memory stats
        if all_memory_peaks:
            self.peak_memory_label.SetLabel(
                f"Peak: {max(all_memory_peaks):.2f} MB")
            self.avg_memory_label.SetLabel(
                f"Average: {statistics.mean(all_memory_peaks):.2f} MB")

        # Check for memory leaks
        memory_leak_detected = False
        for file_results in self.results_data.values():
            if 'benchmark' in file_results and 'memory_benchmarks' in file_results[
                    'benchmark']:
                if file_results['benchmark']['memory_benchmarks'].get(
                        'memory_leak_detected', False):
                    memory_leak_detected = True
                    break

        self.memory_leak_label.SetLabel(
            f"Memory Leak: {'Yes' if memory_leak_detected else 'No'}")
        if memory_leak_detected:
            self.memory_leak_label.SetForegroundColour(wx.Colour(255, 0, 0))
        else:
            self.memory_leak_label.SetForegroundColour(wx.Colour(0, 128, 0))

        # Update stability stats
        consistency_scores = []
        for file_results in self.results_data.values():
            if 'benchmark' in file_results and 'statistical_analysis' in file_results[
                    'benchmark']:
                score = file_results['benchmark']['statistical_analysis'].get(
                    'consistency_score', 0)
                consistency_scores.append(score)

        if consistency_scores:
            avg_consistency = statistics.mean(consistency_scores)
            self.consistency_score_label.SetLabel(
                f"Consistency: {avg_consistency:.1f}%")

        # Most common stability rating
        if stability_ratings:
            from collections import Counter
            most_common = Counter(stability_ratings).most_common(1)[0][0]
            self.stability_rating_label.SetLabel(
                f"Rating: {most_common.title()}")

        # Update detailed results
        details_text = ""
        for file_path, file_results in self.results_data.items():
            if 'benchmark' in file_results:
                details_text += f"Benchmark Details for {file_path}:\n"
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
                        details_text += f"  Std deviation: {manual.get('std_deviation', 0):.6f}s\n"

                # Statistical analysis
                if 'statistical_analysis' in bench:
                    stats = bench['statistical_analysis']
                    details_text += "\nStatistical Analysis:\n"
                    details_text += f"  Performance stability: {stats.get('performance_stability', 'unknown')}\n"
                    details_text += f"  Consistency score: {stats.get('consistency_score', 0):.1f}%\n"

                    if 'trend_analysis' in stats:
                        trend = stats['trend_analysis']
                        details_text += f"  Performance trend: {trend.get('trend_direction', 'unknown')}\n"

                details_text += "\n"

        self.benchmark_details.SetValue(details_text)

    def update_charts_panel(self):
        """Update the charts panel."""

        self.on_refresh_chart(None)

    def update_raw_data_panel(self):
        """Update the raw data panel."""

        self.on_format_change(None)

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

    def on_chart_selection(self, event):
        """Handle chart selection change."""

        self.on_refresh_chart(event)

    def on_refresh_chart(self, event):
        """Refresh the current chart."""

        if not self.results_data:
            return

        self.figure.clear()
        chart_type = self.chart_choice.GetSelection()

        try:
            if chart_type == 0:  # Execution Time Histogram
                self._plot_execution_time_histogram()
            elif chart_type == 1:  # Memory Usage Timeline
                self._plot_memory_timeline()
            elif chart_type == 2:  # CPU Usage Timeline
                self._plot_cpu_timeline()
            elif chart_type == 3:  # Performance Comparison
                self._plot_performance_comparison()
            elif chart_type == 4:  # Complexity Distribution
                self._plot_complexity_distribution()

            self.canvas.draw()

        except Exception as e:
            # Show error message on plot
            ax = self.figure.add_subplot(111)
            ax.text(0.5,
                    0.5,
                    f"Chart Error: {str(e)}",
                    ha='center',
                    va='center',
                    transform=ax.transAxes)
            ax.set_title("Chart Generation Error")
            self.canvas.draw()

    def _plot_execution_time_histogram(self):
        """Plot execution time histogram."""

        all_times = []
        file_labels = []

        for file_path, file_results in self.results_data.items():
            if 'benchmark' in file_results and 'execution_benchmarks' in file_results[
                    'benchmark']:
                exec_bench = file_results['benchmark']['execution_benchmarks']
                if 'manual_timing' in exec_bench and exec_bench[
                        'manual_timing'].get('times'):
                    times = exec_bench['manual_timing']['times']
                    all_times.extend(times)
                    file_labels.extend([file_path.split('/')[-1]] * len(times))

        if all_times:
            ax = self.figure.add_subplot(111)
            ax.hist(all_times, bins=20, alpha=0.7, edgecolor='black')
            ax.set_xlabel('Execution Time (seconds)')
            ax.set_ylabel('Frequency')
            ax.set_title('Execution Time Distribution')
            ax.grid(True, alpha=0.3)
        else:
            ax = self.figure.add_subplot(111)
            ax.text(0.5,
                    0.5,
                    'No execution time data available',
                    ha='center',
                    va='center',
                    transform=ax.transAxes)
            ax.set_title('Execution Time Histogram')

    def _plot_memory_timeline(self):
        """Plot memory usage timeline."""

        ax = self.figure.add_subplot(111)

        has_data = False
        for file_path, file_results in self.results_data.items():
            if 'benchmark' in file_results and 'memory_benchmarks' in file_results[
                    'benchmark']:
                memory_bench = file_results['benchmark']['memory_benchmarks']
                memory_per_run = memory_bench.get('memory_per_run', [])

                if memory_per_run:
                    runs = [r['run'] for r in memory_per_run]
                    memory_changes = [
                        r['memory_change'] / (1024 * 1024)
                        for r in memory_per_run
                    ]  # Convert to MB

                    ax.plot(runs,
                            memory_changes,
                            marker='o',
                            label=file_path.split('/')[-1])
                    has_data = True

        if has_data:
            ax.set_xlabel('Run Number')
            ax.set_ylabel('Memory Change (MB)')
            ax.set_title('Memory Usage Timeline')
            ax.legend()
            ax.grid(True, alpha=0.3)
        else:
            ax.text(0.5,
                    0.5,
                    'No memory timeline data available',
                    ha='center',
                    va='center',
                    transform=ax.transAxes)
            ax.set_title('Memory Usage Timeline')

    def _plot_cpu_timeline(self):
        """Plot CPU usage timeline."""

        ax = self.figure.add_subplot(111)

        has_data = False
        for file_path, file_results in self.results_data.items():
            if 'benchmark' in file_results and 'cpu_benchmarks' in file_results[
                    'benchmark']:
                cpu_bench = file_results['benchmark']['cpu_benchmarks']
                cpu_timeline = cpu_bench.get('cpu_timeline', [])

                if cpu_timeline:
                    time_points = list(range(len(cpu_timeline)))
                    ax.plot(time_points,
                            cpu_timeline,
                            label=file_path.split('/')[-1])
                    has_data = True

        if has_data:
            ax.set_xlabel('Time Points')
            ax.set_ylabel('CPU Usage (%)')
            ax.set_title('CPU Usage Timeline')
            ax.legend()
            ax.grid(True, alpha=0.3)
        else:
            ax.text(0.5,
                    0.5,
                    'No CPU timeline data available',
                    ha='center',
                    va='center',
                    transform=ax.transAxes)
            ax.set_title('CPU Usage Timeline')

    def _plot_performance_comparison(self):
        """Plot performance comparison across files."""

        files = []
        exec_times = []
        memory_peaks = []

        for file_path, file_results in self.results_data.items():
            files.append(file_path.split('/')[-1])

            # Get execution time
            exec_time = 0
            if 'benchmark' in file_results and 'execution_benchmarks' in file_results[
                    'benchmark']:
                exec_bench = file_results['benchmark']['execution_benchmarks']
                if 'manual_timing' in exec_bench:
                    exec_time = exec_bench['manual_timing'].get(
                        'average_time', 0)
            exec_times.append(exec_time)

            # Get memory peak
            memory_peak = 0
            if 'benchmark' in file_results and 'memory_benchmarks' in file_results[
                    'benchmark']:
                memory_bench = file_results['benchmark']['memory_benchmarks']
                memory_peak = memory_bench.get('peak_memory', 0) / (
                    1024 * 1024)  # Convert to MB
            memory_peaks.append(memory_peak)

        if files:
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

            # Execution time comparison
            ax1.bar(files, exec_times, alpha=0.7, color='skyblue')
            ax1.set_ylabel('Execution Time (s)')
            ax1.set_title('Execution Time Comparison')
            ax1.tick_params(axis='x', rotation=45)

            # Memory usage comparison
            ax2.bar(files, memory_peaks, alpha=0.7, color='lightcoral')
            ax2.set_ylabel('Peak Memory (MB)')
            ax2.set_title('Memory Usage Comparison')
            ax2.tick_params(axis='x', rotation=45)

            plt.tight_layout()
        else:
            ax = self.figure.add_subplot(111)
            ax.text(0.5,
                    0.5,
                    'No performance data available for comparison',
                    ha='center',
                    va='center',
                    transform=ax.transAxes)
            ax.set_title('Performance Comparison')

    def _plot_complexity_distribution(self):
        """Plot complexity distribution."""

        complexity_counts = {}

        for file_results in self.results_data.values():
            if 'complexity' in file_results:
                functions = file_results['complexity'].get(
                    'function_complexities', [])
                for func in functions:
                    complexity = func.get('time_complexity', 'O(1)')
                    complexity_counts[complexity] = complexity_counts.get(
                        complexity, 0) + 1

        if complexity_counts:
            ax = self.figure.add_subplot(111)
            complexities = list(complexity_counts.keys())
            counts = list(complexity_counts.values())

            colors = [
                'green', 'yellow', 'orange', 'red', 'darkred', 'purple',
                'black'
            ]
            ax.pie(counts,
                   labels=complexities,
                   autopct='%1.1f%%',
                   colors=colors[:len(complexities)],
                   startangle=90)
            ax.set_title('Complexity Distribution')
        else:
            ax = self.figure.add_subplot(111)
            ax.text(0.5,
                    0.5,
                    'No complexity data available',
                    ha='center',
                    va='center',
                    transform=ax.transAxes)
            ax.set_title('Complexity Distribution')

    def on_save_chart(self, event):
        """Save the current chart."""

        wildcard = "PNG files (*.png)|*.png|PDF files (*.pdf)|*.pdf"
        dlg = wx.FileDialog(self,
                            "Save Chart",
                            wildcard=wildcard,
                            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT)

        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath()
            self.figure.savefig(path, dpi=300, bbox_inches='tight')
            wx.MessageBox(f"Chart saved to {path}", "Success",
                          wx.OK | wx.ICON_INFORMATION)

        dlg.Destroy()

    def on_format_change(self, event):
        """Handle format change for raw data."""

        if not self.results_data:
            self.raw_data_text.SetValue("No data available")
            return

        format_choice = self.format_choice.GetSelection()

        if format_choice == 0:  # JSON
            formatted_data = json.dumps(self.results_data,
                                        indent=2,
                                        default=str)
        elif format_choice == 1:  # Pretty Print
            formatted_data = self._format_pretty_print(self.results_data)
        else:  # CSV Export
            formatted_data = self._format_csv_export(self.results_data)

        self.raw_data_text.SetValue(formatted_data)

    def _format_pretty_print(self, data: Dict[str, Any]) -> str:
        """Format data for pretty printing."""

        output = []

        for file_path, file_results in data.items():
            output.append(f"FILE: {file_path}")
            output.append("=" * 60)

            for category, category_data in file_results.items():
                output.append(f"\n{category.upper()}:")
                output.append("-" * 30)

                if isinstance(category_data, dict):
                    for key, value in category_data.items():
                        if isinstance(value, (list, dict)):
                            output.append(
                                f"  {key}: {type(value).__name__} with {len(value) if hasattr(value, '__len__') else 0} items"
                            )
                        else:
                            output.append(f"  {key}: {value}")
                else:
                    output.append(f"  {category_data}")

            output.append("\n")

        return "\n".join(output)

    def _format_csv_export(self, data: Dict[str, Any]) -> str:
        """Format data for CSV export."""

        lines = ["File,Category,Metric,Value"]

        for file_path, file_results in data.items():
            file_name = file_path.split('/')[-1]

            for category, category_data in file_results.items():
                if isinstance(category_data, dict):
                    for key, value in category_data.items():
                        if not isinstance(value, (list, dict)):
                            lines.append(
                                f'"{file_name}","{category}","{key}","{value}"'
                            )

        return "\n".join(lines)

    def on_save_raw_data(self, event):
        """Save raw data to file."""

        format_choice = self.format_choice.GetSelection()

        if format_choice == 0:
            wildcard = "JSON files (*.json)|*.json"
            default_ext = ".json"
        elif format_choice == 2:
            wildcard = "CSV files (*.csv)|*.csv"
            default_ext = ".csv"
        else:
            wildcard = "Text files (*.txt)|*.txt"
            default_ext = ".txt"

        dlg = wx.FileDialog(self,
                            "Save Raw Data",
                            wildcard=wildcard,
                            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT)

        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath()
            if not path.endswith(default_ext):
                path += default_ext

            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(self.raw_data_text.GetValue())
                wx.MessageBox(f"Data saved to {path}", "Success",
                              wx.OK | wx.ICON_INFORMATION)
            except Exception as e:
                wx.MessageBox(f"Error saving file: {str(e)}", "Error",
                              wx.OK | wx.ICON_ERROR)

        dlg.Destroy()

    def on_export_summary(self, event):
        """Export summary to file."""

        wildcard = "Text files (*.txt)|*.txt|PDF files (*.pdf)|*.pdf"
        dlg = wx.FileDialog(self,
                            "Export Summary",
                            wildcard=wildcard,
                            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT)

        if dlg.ShowModal() == wx.ID_OK:
            path = dlg.GetPath()

            try:
                if path.endswith('.pdf'):
                    # For PDF export, we'd need reportlab or similar
                    wx.MessageBox(
                        "PDF export not yet implemented. Use text format for now.",
                        "Info", wx.OK | wx.ICON_INFORMATION)
                else:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(self.summary_text.GetValue())
                    wx.MessageBox(f"Summary exported to {path}", "Success",
                                  wx.OK | wx.ICON_INFORMATION)

            except Exception as e:
                wx.MessageBox(f"Error exporting summary: {str(e)}", "Error",
                              wx.OK | wx.ICON_ERROR)

        dlg.Destroy()
