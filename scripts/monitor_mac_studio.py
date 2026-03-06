#!/usr/bin/env python3
"""
Mac Studio RAM Monitor
Checks Apple's Mac Studio page for configuration changes
"""

import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime

CONFIG_FILE = "mac_studio_state.json"
LOG_FILE = "monitor_log.txt"
APPLE_URL = "https://www.apple.com/mac-studio/"

def log(message):
    """Append to log file"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")
    print(message)

def fetch_current_config():
    """Scrape Apple's Mac Studio page for current RAM options"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
        resp = requests.get(APPLE_URL, headers=headers, timeout=15)
        resp.raise_for_status()
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        text = soup.get_text()
        
        config = {
            "m4_max_options": [],
            "m3_ultra_options": [],
            "max_ram_gb": None,
            "has_512gb": "512GB" in text and "unified memory" in text,
            "max_ram_text": None,
            "wait_time_notice": None,
            "price_256gb": None,
            "timestamp": datetime.now().isoformat()
        }
        
        # Look for memory configuration in specs
        # Apple's page structure: "36GB to 256GB unified memory"
        # or "96GB, 256GB" etc.
        import re
        
        # Find M3 Ultra memory mentions
        m3_ultra_section = None
        for h2 in soup.find_all(['h2', 'h3']):
            if 'M3 Ultra' in h2.get_text():
                m3_ultra_section = h2.parent
                break
        
        if m3_ultra_section:
            section_text = m3_ultra_section.get_text()
            # Extract GB values
            gb_matches = re.findall(r'(\d+)GB', section_text)
            config["m3_ultra_options"] = [int(gb) for gb in gb_matches]
            if config["m3_ultra_options"]:
                config["max_ram_gb"] = max(config["m3_ultra_options"])
        
        # Check for wait time mentions
        if "May" in text and "256GB" in text:
            config["wait_time_notice"] = "into May 2026"
        
        # Dump full text for manual review if needed
        with open("last_page_dump.txt", 'w', encoding='utf-8') as f:
            f.write(text[:100000])  # First 100k chars
            
        log(f"Fetched config: max RAM = {config['max_ram_gb']}GB, has 512GB = {config['has_512gb']}")
        return config
        
    except Exception as e:
        log(f"ERROR fetching config: {e}")
        return None

def load_previous_state():
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        log("No previous state found, creating new")
        return None

def save_state(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

def compare_and_alert(current, previous):
    """Alert if significant changes detected"""
    if not previous:
        log("Initial state saved")
        return []
    
    changes = []
    
    # Check 512GB availability
    if current["has_512gb"] != previous["has_512gb"]:
        if current["has_512gb"]:
            changes.append("✅ 512GB option RETURNED!")
        else:
            changes.append("❌ 512GB option removed (if previously present)")
    
    # Check max RAM
    if current["max_ram_gb"] != previous["max_ram_gb"]:
        old = previous["max_ram_gb"] or "None"
        changes.append(f"Max RAM changed: {old}GB → {current['max_ram_gb']}GB")
    
    # Check wait times (keyword heuristic)
    if current.get("wait_time_notice") != previous.get("wait_time_notice"):
        if current["wait_time_notice"]:
            changes.append(f"Wait time update: {current['wait_time_notice']}")
    
    if changes:
        log("CHANGES DETECTED:")
        for change in changes:
            log(f"  - {change}")
        return changes
    else:
        log("No changes detected")
        return []

def generate_summary(config, changes):
    """Generate human-readable summary"""
    summary = f"📊 Mac Studio Monitor Update — {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    
    if changes:
        summary += "🚨 **CHANGES DETECTED:**\n"
        for change in changes:
            summary += f"- {change}\n"
    else:
        summary += "✅ No significant changes from previous check.\n"
    
    summary += "\n**Current State:**\n"
    summary += f"- Max RAM: {config['max_ram_gb']}GB\n"
    summary += f"- 512GB Available: {'Yes' if config['has_512gb'] else 'No'}\n"
    if config.get('wait_time_notice'):
        summary += f"- Wait time: {config['wait_time_notice']}\n"
    
    summary += f"\n[Source: Apple.com Mac Studio page]({APPLE_URL})"
    
    return summary

if __name__ == "__main__":
    log("=== Monitor started ===")
    current = fetch_current_config()
    
    if current:
        previous = load_previous_state()
        changes = compare_and_alert(current, previous)
        save_state(current)
        
        # Generate summary for posting
        summary = generate_summary(current, changes)
        print("\n" + "="*50)
        print(summary)
        print("="*50 + "\n")
        
        # Save summary for cron job to read and post
        with open("latest_summary.txt", 'w', encoding='utf-8') as f:
            f.write(summary)
        
        # Exit code for cron: 0 = success, 1 = changes (so cron posts)
        if changes:
            exit(0)  # Changes detected, cron will post
        else:
            exit(0)  # No changes, cron can skip posting
    else:
        log("Failed to fetch config")
        exit(1)