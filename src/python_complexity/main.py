#!/usr/bin/env python3
"""
Python Code Complexity and Performance Analyzer
A comprehensive tool for analyzing code performance, complexity, and benchmarking.
"""

import sys
import os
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
    from .results_viewer import ResultsPanel
except ImportError:
    # Fall back to absolute imports (when running script directly)
    from performance_analyzer import PerformanceAnalyzer
    from complexity_analyzer import ComplexityAnalyzer
    from benchmark_runner import BenchmarkRunner
    from results_viewer import ResultsPanel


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
        self.results_panel = ResultsPanel(notebook)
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

        # Performance options
        perf_box = wx.StaticBox(panel, label="Performance Options")
        perf_sizer = wx.StaticBoxSizer(perf_box, wx.VERTICAL)

        memory_sizer = wx.BoxSizer(wx.HORIZONTAL)
        memory_label = wx.StaticText(panel, label="Memory Profiling:")
        self.memory_choice = wx.Choice(
            panel, choices=["Basic", "Detailed", "Line-by-line"])
        self.memory_choice.SetSelection(1)
        memory_sizer.Add(memory_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        memory_sizer.Add(self.memory_choice, 0, wx.ALL, 5)

        time_sizer = wx.BoxSizer(wx.HORIZONTAL)
        time_label = wx.StaticText(panel, label="Time Profiling:")
        self.time_choice = wx.Choice(
            panel, choices=["Function-level", "Line-level", "Both"])
        self.time_choice.SetSelection(0)
        time_sizer.Add(time_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        time_sizer.Add(self.time_choice, 0, wx.ALL, 5)

        perf_sizer.Add(memory_sizer, 0, wx.EXPAND | wx.ALL, 5)
        perf_sizer.Add(time_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Benchmark options
        bench_box = wx.StaticBox(panel, label="Benchmark Options")
        bench_sizer = wx.StaticBoxSizer(bench_box, wx.VERTICAL)

        iterations_sizer = wx.BoxSizer(wx.HORIZONTAL)
        iterations_label = wx.StaticText(panel, label="Iterations:")
        self.iterations_ctrl = wx.SpinCtrl(panel,
                                           value="100",
                                           min=1,
                                           max=10000)
        iterations_sizer.Add(iterations_label, 0,
                             wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        iterations_sizer.Add(self.iterations_ctrl, 0, wx.ALL, 5)

        warmup_sizer = wx.BoxSizer(wx.HORIZONTAL)
        warmup_label = wx.StaticText(panel, label="Warmup runs:")
        self.warmup_ctrl = wx.SpinCtrl(panel, value="10", min=0, max=100)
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
        sizer.Add(perf_sizer, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(bench_sizer, 0, wx.EXPAND | wx.ALL, 10)
        sizer.Add(run_btn, 0, wx.CENTER | wx.ALL, 20)

        panel.SetSizer(sizer)
        return panel

    def create_menu_bar(self):
        """Create the menu bar."""

        menubar = wx.MenuBar()

        # File menu
        file_menu = wx.Menu()
        save_item = file_menu.Append(wx.ID_SAVE, "&Save Results\tCtrl+S")
        export_item = file_menu.Append(wx.ID_ANY, "&Export Report\tCtrl+E")
        file_menu.AppendSeparator()
        exit_item = file_menu.Append(wx.ID_EXIT, "E&xit\tCtrl+Q")

        # Help menu
        help_menu = wx.Menu()
        about_item = help_menu.Append(wx.ID_ABOUT, "&About")

        menubar.Append(file_menu, "&File")
        menubar.Append(help_menu, "&Help")

        self.SetMenuBar(menubar)

        # Bind events
        self.Bind(wx.EVT_MENU, self.on_save, save_item)
        self.Bind(wx.EVT_MENU, self.on_export, export_item)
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
            'memory_level': self.memory_choice.GetSelection(),
            'time_level': self.time_choice.GetSelection(),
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

                if options['performance']:
                    file_results[
                        'performance'] = self.analyzer.analyze_performance(
                            file_path, options)

                if options['complexity']:
                    file_results[
                        'complexity'] = self.complexity_analyzer.analyze_complexity(
                            file_path)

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

    def on_save(self, event):
        """Save results to file."""

        # TODO: Implement save functionality
        wx.MessageBox("Save functionality coming soon!", "Info",
                      wx.OK | wx.ICON_INFORMATION)

    def on_export(self, event):
        """Export results report."""

        # TODO: Implement export functionality
        wx.MessageBox("Export functionality coming soon!", "Info",
                      wx.OK | wx.ICON_INFORMATION)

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
