#!/bin/bash

echo "======================================="
echo "   RoastPilot AI Project Bootstrap"
echo "======================================="

echo ""
echo "📁 Creating folders..."

mkdir -p app
mkdir -p ui
mkdir -p engine
mkdir -p profiles
mkdir -p assets
mkdir -p docs
mkdir -p tests
mkdir -p scripts
mkdir -p build
mkdir -p logs

echo ""
echo "📄 Creating files..."

touch README.md
touch requirements.txt
touch .gitignore
touch CHANGELOG.md
touch LICENSE

echo ""
echo "🐍 Creating Python Virtual Environment..."

python3 -m venv .venv

echo ""
echo "⚙️ Activating Virtual Environment..."

source .venv/bin/activate

echo ""
echo "📦 Installing Packages..."

pip install --upgrade pip

pip install \
PySide6 \
pyqtgraph \
numpy \
pandas \
matplotlib

echo ""
echo "📝 Saving requirements..."

pip freeze > requirements.txt

echo ""
echo "🚀 Creating app/main.py..."

cat > app/main.py << 'EOF'
from PySide6.QtWidgets import QApplication, QLabel

app = QApplication([])

label = QLabel("☕ RoastPilot AI Alpha")
label.resize(500,120)
label.show()

app.exec()
EOF

echo ""
echo "🛠 Initializing Git..."

git init

echo ""
echo "✅ Bootstrap Completed"

echo ""
echo "Run with:"
echo ""
echo "source .venv/bin/activate"
echo "python app/main.py"