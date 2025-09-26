#!/usr/bin/env python3
"""
Build script for creating standalone executables from MCP Python applications.

This script uses PyInstaller to package Python applications with all dependencies
into standalone executables that can run on openSUSE 15 without Python installation.

Usage:
    python3 build_executables.py

Output:
    dist/mcpservice1 - Full MCP server executable
    dist/mcpservice_simple1 - Simplified MCP server executable
    dist/mcpclient1 - MCP client executable

Requirements:
    - PyInstaller: pip install pyinstaller
    - All project dependencies already installed
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(cmd, description):
    """Run a command and show progress"""
    print(f"\n🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True,
                              capture_output=True, text=True)
        print(f"✅ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        print(f"Error: {e.stderr}")
        return False

def clean_build_dirs():
    """Clean previous build artifacts"""
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            print(f"🧹 Cleaning {dir_name}/ directory...")
            shutil.rmtree(dir_name)

def install_pyinstaller():
    """Install PyInstaller if not available"""
    try:
        import PyInstaller
        print("✅ PyInstaller already installed")
        return True
    except ImportError:
        print("🔧 Installing PyInstaller...")
        return run_command("python3 -m pip install pyinstaller --break-system-packages",
                         "Install PyInstaller")

def build_executables():
    """Build all executables using PyInstaller spec files"""
    specs = [
        ('mcpservice1.spec', 'mcpservice1 (Full MCP Server)'),
        ('mcpservice_simple1.spec', 'mcpservice_simple1 (Simple MCP Server)'),
        ('mcpclient1.spec', 'mcpclient1 (MCP Client)')
    ]

    success_count = 0
    for spec_file, description in specs:
        if os.path.exists(spec_file):
            if run_command(f"pyinstaller {spec_file} --clean", f"Build {description}"):
                success_count += 1
        else:
            print(f"❌ Spec file {spec_file} not found")

    return success_count == len(specs)

def show_results():
    """Show build results and file sizes"""
    print("\n" + "="*60)
    print("🎉 BUILD COMPLETE!")
    print("="*60)

    if os.path.exists('dist'):
        print("\n📦 Generated Executables:")
        for item in sorted(os.listdir('dist')):
            path = os.path.join('dist', item)
            if os.path.isfile(path) and os.access(path, os.X_OK):
                size = os.path.getsize(path) / (1024 * 1024)  # MB
                print(f"   ✅ {item:<20} ({size:.1f} MB)")

    print(f"\n🚀 Usage:")
    print(f"   ./dist/mcpservice_simple1    # Start simple MCP server")
    print(f"   ./dist/mcpservice1           # Start full MCP server")
    print(f"   ./dist/mcpclient1 --help     # Show client help")
    print(f"   ./dist/mcpclient1 --interactive  # Interactive mode")

    print(f"\n📋 Deployment:")
    print(f"   - Copy executables to target openSUSE 15 system")
    print(f"   - No Python installation required")
    print(f"   - All dependencies included")
    print(f"   - Compatible with 64-bit x86_64 architecture")

def main():
    """Main build process"""
    print("🏗️  MCP Applications - Executable Builder")
    print("=" * 50)

    # Check if we're in the right directory
    if not os.path.exists('mcpservice1') or not os.path.exists('mcpclient1'):
        print("❌ Error: Please run this script from the project root directory")
        print("   Expected directories: mcpservice1/, mcpclient1/")
        sys.exit(1)

    # Install PyInstaller if needed
    if not install_pyinstaller():
        print("❌ Failed to install PyInstaller")
        sys.exit(1)

    # Clean previous builds
    clean_build_dirs()

    # Build all executables
    if build_executables():
        show_results()
        print("\n🎯 All executables built successfully!")
    else:
        print("\n❌ Some builds failed. Check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()