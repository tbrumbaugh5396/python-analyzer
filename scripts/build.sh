#!/bin/bash
# Build script for Python Code Complexity and Performance Analyzer

set -e

echo "🔧 Building Python Complexity Analyzer..."

# Clean previous builds
echo "🧹 Cleaning previous builds..."
rm -rf build/
rm -rf dist/
rm -rf *.egg-info/
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
find . -name "*.pyc" -delete 2>/dev/null || true

# Install build dependencies
echo "📦 Installing build dependencies..."
python3 -m pip install --upgrade build twine

# Install package dependencies for testing
echo "📋 Installing package dependencies..."
python3 -m pip install --upgrade psutil

# Run basic tests to ensure package integrity
echo "🧪 Running basic package tests..."
if [ -f "src/python_complexity/__init__.py" ]; then
    python3 -c "import sys; sys.path.insert(0, 'src'); import python_complexity; print(f'✅ Package version: {python_complexity.__version__}')"
else
    echo "⚠️  Package not found, continuing with build..."
fi

# Build the package
echo "🏗️  Building package..."
python3 -m build

# Check the distribution
echo "✅ Checking package..."
python3 -m twine check dist/*

echo "🎉 Build complete! Files created:"
ls -la dist/

echo ""
echo "📋 Installation options:"
echo "1. Basic install:     pip install dist/*.whl"
echo "2. With GUI:          pip install 'dist/*.whl[gui]'"
echo "3. With charts:       pip install 'dist/*.whl[charts]'"
echo "4. Full install:      pip install 'dist/*.whl[full]'"
echo ""
echo "📋 Publishing options:"
echo "1. Test on TestPyPI:  python3 -m twine upload --repository testpypi dist/*"
echo "2. Publish to PyPI:   python3 -m twine upload dist/*"
echo ""
echo "🚀 Usage after install:"
echo "   python-complexity   # Start the GUI analyzer"
echo "   pycomplex           # Short command alias" 