#!/usr/bin/env python3
"""
Email Trigger Configuration and Control
Manage when and how often alert emails are sent

Usage:
  python3 email_trigger_control.py

Environment Variables:
  EMAIL_TRIGGER_MODE: ALWAYS | COOLDOWN_60 | COOLDOWN_300 | COOLDOWN_3600 | MANUAL
    - ALWAYS: Send every alert (default: COOLDOWN_60)
    - COOLDOWN_60: Max 1 email per 60 seconds
    - COOLDOWN_300: Max 1 email per 5 minutes
    - COOLDOWN_3600: Max 1 email per hour
    - MANUAL: Disable auto-sending
"""

import os
import json
from datetime import datetime

class EmailTriggerConfig:
    """Email trigger configuration manager"""
    
    MODES = {
        'ALWAYS': {'cooldown': 0, 'description': 'Send every alert (no cooldown)'},
        'COOLDOWN_60': {'cooldown': 60, 'description': 'Max 1 email per 60 seconds'},
        'COOLDOWN_300': {'cooldown': 300, 'description': 'Max 1 email per 5 minutes'},
        'COOLDOWN_3600': {'cooldown': 3600, 'description': 'Max 1 email per 1 hour'},
        'MANUAL': {'cooldown': float('inf'), 'description': 'Disable auto-sending (manual only)'},
    }
    
    def __init__(self):
        self.current_mode = os.getenv("EMAIL_TRIGGER_MODE", "COOLDOWN_60").upper()
        if self.current_mode not in self.MODES:
            print(f"⚠️ Invalid EMAIL_TRIGGER_MODE: {self.current_mode}, using COOLDOWN_60")
            self.current_mode = "COOLDOWN_60"
    
    def get_config(self):
        """Get current configuration"""
        mode_info = self.MODES[self.current_mode]
        return {
            'mode': self.current_mode,
            'cooldown_seconds': mode_info['cooldown'],
            'description': mode_info['description']
        }
    
    def print_status(self):
        """Print current status"""
        print("\n" + "="*80)
        print("📧 EMAIL TRIGGER CONFIGURATION")
        print("="*80)
        
        config = self.get_config()
        print(f"\n✅ Current Mode: {config['mode']}")
        print(f"   {config['description']}")
        print(f"   Cooldown: {config['cooldown_seconds']}s")
        
        print("\n📋 Available Modes:")
        for mode, info in self.MODES.items():
            marker = "✓" if mode == self.current_mode else " "
            print(f"  [{marker}] {mode:<15} - {info['description']} ({info['cooldown']}s)")
        
        print("\n🔧 To Change Mode, Set Environment Variable:")
        print("   export EMAIL_TRIGGER_MODE=COOLDOWN_300")
        print("   export EMAIL_TRIGGER_MODE=ALWAYS")
        print("   export EMAIL_TRIGGER_MODE=MANUAL")
        
        print("\n💡 Recommendations:")
        print("  • Development:  ALWAYS (quick feedback)")
        print("  • Testing:      COOLDOWN_60 (reduce spam)")
        print("  • Production:   COOLDOWN_300 or COOLDOWN_3600 (minimize alerts)")
        print("  • Manual mode:  Use /api/send-alert-now endpoint")
        
        print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    config = EmailTriggerConfig()
    config.print_status()
