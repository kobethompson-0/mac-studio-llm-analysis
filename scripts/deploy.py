#!/usr/bin/env python3
"""
Deploy Mac Studio LLM Analysis to GitHub Pages
Usage: python deploy.py [--commit "message"] [--push]
"""

import os
import sys
import subprocess
from datetime import datetime

REPO_NAME = "mac-studio-llm-analysis"

def run_cmd(cmd):
    """Run shell command and return output"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: {cmd}")
        print(result.stderr)
        sys.exit(1)
    return result.stdout.strip()

def check_git():
    """Check if git is configured"""
    try:
        run_cmd("git --version")
    except:
        print("ERROR: git not found. Install git first.")
        sys.exit(1)

def init_repo():
    """Initialize git repo if not already"""
    if not os.path.exists(".git"):
        print("Initializing git repository...")
        run_cmd("git init")
        run_cmd("git branch -M main")
        print("✓ Git initialized")
    else:
        print("✓ Git repository already exists")

def add_remote(remote_url):
    """Add or update remote origin"""
    try:
        existing = run_cmd("git remote get-url origin")
        print(f"Remote already set: {existing}")
        update = input("Update remote? (y/N): ")
        if update.lower() == 'y':
            run_cmd(f"git remote set-url origin {remote_url}")
    except:
        run_cmd(f"git remote add origin {remote_url}")
    print(f"✓ Remote set to {remote_url}")

def commit_changes(commit_msg):
    """Add all files and commit"""
    print("Staging files...")
    run_cmd("git add .")
    run_cmd(f'git commit -m "{commit_msg}"')
    print("✓ Committed")

def push():
    """Push to GitHub"""
    print("Pushing to GitHub...")
    try:
        output = run_cmd("git push -u origin main")
        print(output)
        print("✓ Pushed successfully")
    except Exception as e:
        print(f"Push failed: {e}")
        print("Make sure you have:")
        print("  1. Created the repo on GitHub")
        print("  2. Set up SSH keys or PAT")
        sys.exit(1)

def enable_pages():
    """Instructions to enable GitHub Pages"""
    print("\n" + "="*50)
    print("NEXT: Enable GitHub Pages")
    print("="*50)
    print("1. Go to: https://github.com/yourusername/" + REPO_NAME + "/settings/pages")
    print("2. Source: 'Deploy from a branch'")
    print("3. Branch: main, folder: /root")
    print("4. Click Save")
    print(f"5. Your site will be: https://yourusername.github.io/{REPO_NAME}/")
    print("="*50)

def main():
    print("="*50)
    print("Mac Studio LLM Analysis — Deploy Script")
    print("="*50)
    
    check_git()
    init_repo()
    
    # Get remote URL
    print("\nEnter your GitHub repository URL:")
    print("  (e.g., https://github.com/yourusername/mac-studio-llm-analysis.git)")
    remote_url = input("URL: ").strip()
    if not remote_url:
        print("ERROR: URL required")
        sys.exit(1)
    
    add_remote(remote_url)
    
    # Commit
    default_msg = f"Update: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    print(f"\nCommit message (default: '{default_msg}'):")
    commit_msg = input("> ").strip() or default_msg
    commit_changes(commit_msg)
    
    # Push
    push_now = input("\nPush to GitHub now? (y/N): ").strip().lower()
    if push_now == 'y':
        push()
        enable_pages()
        print("\n✅ Deploy complete!")
        print("Share your link: https://yourusername.github.io/mac-studio-llm-analysis/")
    else:
        print("\nFiles committed locally. Push later with: git push")

if __name__ == "__main__":
    main()