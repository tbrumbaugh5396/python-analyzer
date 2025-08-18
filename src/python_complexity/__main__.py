#!/usr/bin/env python3
"""
Entry point for running the Python Complexity Analyzer as a module.
Usage: python -m python_complexity
"""

import sys
import os

# Ensure we can import modules when running as script or package
if __name__ == "__main__":
    # Add the src directory to the path so we can import the package
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    src_dir = os.path.dirname(parent_dir)
    
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)

def main():
    """Main entry point for the application."""
    try:
        import wx
        
        # Import the main application
        try:
            # Try relative import first (when running as package)
            from .main_simple import CodeAnalyzerApp
        except ImportError:
            # Fall back to absolute import (when running script directly)
            from main_simple import CodeAnalyzerApp
        
        # Create and run the application
        app = CodeAnalyzerApp()
        app.MainLoop()
        
    except ImportError as e:
        print(f"Error importing required modules: {e}")
        print("Please ensure all dependencies are installed:")
        print("  pip install wxpython psutil")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
