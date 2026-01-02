#!/bin/bash

# Google Cloud CLI Installation Script for macOS
# LyntX Production Setup - Step 0

set -e

echo "🚀 Installing Google Cloud CLI for LyntX Production Setup"
echo "========================================================"

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "❌ Homebrew not found. Installing Homebrew first..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Install Google Cloud SDK
echo "📦 Installing Google Cloud SDK..."
brew install --cask google-cloud-sdk

# Verify installation
echo "✅ Verifying installation..."
if command -v gcloud &> /dev/null; then
    echo "✅ Google Cloud CLI installed successfully!"
    gcloud version
else
    echo "❌ Installation failed. Please try manual installation from:"
    echo "   https://cloud.google.com/sdk/docs/install"
    exit 1
fi

echo ""
echo "📋 Next Steps:"
echo "1. Run: gcloud init"
echo "2. Select or create a new project"
echo "3. Run: ./setup_production.sh"
echo ""
echo "🎉 Ready to deploy LyntX to production!"