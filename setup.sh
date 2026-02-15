#!/bin/bash

###############################################################################
# AlgoWealth Setup Script
# Automated setup for the AlgoWealth trading platform
###############################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Print functions
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

print_header() {
    echo ""
    echo "=========================================="
    echo "$1"
    echo "=========================================="
    echo ""
}

# Check if Python is installed
check_python() {
    print_header "Checking Python Installation"
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version)
        print_success "Python is installed: $PYTHON_VERSION"
        
        # Check if version is 3.8 or higher
        PYTHON_MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
        PYTHON_MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')
        
        if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 8 ]; then
            print_success "Python version is compatible (3.8+)"
        else
            print_error "Python 3.8 or higher is required"
            exit 1
        fi
    else
        print_error "Python 3 is not installed"
        print_info "Please install Python 3.8 or higher from https://www.python.org/"
        exit 1
    fi
}

# Create virtual environment
create_venv() {
    print_header "Creating Virtual Environment"
    
    if [ -d "venv" ]; then
        print_info "Virtual environment already exists"
        read -p "Do you want to recreate it? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf venv
            python3 -m venv venv
            print_success "Virtual environment recreated"
        fi
    else
        python3 -m venv venv
        print_success "Virtual environment created"
    fi
}

# Install dependencies
install_dependencies() {
    print_header "Installing Dependencies"
    
    source venv/bin/activate
    
    print_info "Upgrading pip..."
    pip install --upgrade pip
    
    print_info "Installing requirements..."
    pip install -r requirements.txt
    
    print_success "All dependencies installed"
}

# Create necessary directories
create_directories() {
    print_header "Creating Project Directories"
    
    mkdir -p data/raw
    mkdir -p data/processed
    mkdir -p models
    mkdir -p logs
    mkdir -p scripts
    
    print_success "Directories created"
}

# Setup environment file
setup_env() {
    print_header "Setting Up Environment Configuration"
    
    if [ -f ".env" ]; then
        print_info ".env file already exists"
    else
        if [ -f ".env.example" ]; then
            cp .env.example .env
            print_success ".env file created from template"
            print_info "Please edit .env file with your API keys and configuration"
        else
            print_error ".env.example not found"
        fi
    fi
}

# Make scripts executable
setup_scripts() {
    print_header "Setting Up Scripts"
    
    if [ -d "scripts" ]; then
        chmod +x scripts/*.sh 2>/dev/null || true
        print_success "Scripts made executable"
    fi
}

# Test installation
test_installation() {
    print_header "Testing Installation"
    
    source venv/bin/activate
    
    print_info "Testing imports..."
    
    python3 << EOF
try:
    import streamlit
    import pandas
    import numpy
    import sklearn
    import yfinance
    print("✓ All required packages imported successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")
    exit(1)
EOF

    if [ $? -eq 0 ]; then
        print_success "Installation test passed"
    else
        print_error "Installation test failed"
        exit 1
    fi
}

# Display next steps
show_next_steps() {
    print_header "Setup Complete!"
    
    echo "To start using AlgoWealth:"
    echo ""
    echo "1. Activate the virtual environment:"
    echo "   source venv/bin/activate"
    echo ""
    echo "2. Edit .env file with your API keys:"
    echo "   nano .env"
    echo ""
    echo "3. Run the application:"
    echo "   streamlit run app.py"
    echo ""
    echo "4. (Optional) Schedule automated data fetching:"
    echo "   crontab -e"
    echo "   Add: */15 * * * * /path/to/scripts/fetch_market_data.sh"
    echo ""
    print_success "Happy Trading! 📈"
}

# Main execution
main() {
    echo "╔════════════════════════════════════════╗"
    echo "║     AlgoWealth Setup Script            ║"
    echo "║  Algorithmic Trading Platform Setup    ║"
    echo "╚════════════════════════════════════════╝"
    echo ""
    
    check_python
    create_venv
    install_dependencies
    create_directories
    setup_env
    setup_scripts
    test_installation
    show_next_steps
}

# Run main function
main
