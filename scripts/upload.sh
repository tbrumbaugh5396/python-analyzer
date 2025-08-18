#!/bin/bash
# Upload script for Python Complexity Analyzer

set -e

if [ ! -d "dist" ]; then
    echo "❌ No dist/ directory found. Run build.sh first."
    exit 1
fi

if [ -z "$(ls -A dist/)" ]; then
    echo "❌ No files in dist/ directory. Run build.sh first."
    exit 1
fi

echo "🚀 Uploading Python Complexity Analyzer to PyPI..."

# Check if we should upload to TestPyPI first
read -p "🤔 Upload to TestPyPI first? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📤 Uploading to TestPyPI..."
    python3 -m twine upload --repository testpypi dist/*
    
    echo "✅ Uploaded to TestPyPI!"
    echo "🔗 Check your package at: https://test.pypi.org/project/python-complexity-analyzer/"
    echo ""
    echo "🧪 Test installation with:"
    echo "pip install --index-url https://test.pypi.org/simple/ python-complexity-analyzer"
    echo "pip install --index-url https://test.pypi.org/simple/ 'python-complexity-analyzer[gui]'"
    echo "pip install --index-url https://test.pypi.org/simple/ 'python-complexity-analyzer[full]'"
    echo ""
    
    read -p "Continue with PyPI upload? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Upload cancelled."
        exit 0
    fi
fi

echo "📤 Uploading to PyPI..."
python3 -m twine upload dist/*

echo "🎉 Successfully uploaded to PyPI!"
echo "🔗 Check your package at: https://pypi.org/project/python-complexity-analyzer/"
echo ""
echo "📦 Users can now install with:"
echo "pip install python-complexity-analyzer          # Basic install"
echo "pip install 'python-complexity-analyzer[gui]'   # With GUI support"
echo "pip install 'python-complexity-analyzer[full]'  # Full installation"
echo ""
echo "🚀 After installation, users can run:"
echo "python-complexity    # Start the GUI analyzer"
echo "pycomplex           # Short command alias" 