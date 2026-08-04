#!/usr/bin/env python3
import subprocess
import os
import json
from datetime import datetime

class CyberTools:
    def __init__(self, tools_path="./cyber_tools"):
        self.tools_path = tools_path
        self.tools = {
            "nmap": {
                "install": "sudo apt install nmap -y",
                "command": "nmap -sV {target}",
                "description": "Network scanner"
            },
            "sqlmap": {
                "install": "sudo apt install sqlmap -y",
                "command": "sqlmap -u {target} --batch",
                "description": "SQL injection tool"
            },
            "nikto": {
                "install": "sudo apt install nikto -y",
                "command": "nikto -h {target}",
                "description": "Web server scanner"
            },
            "hydra": {
                "install": "sudo apt install hydra -y",
                "command": "hydra -l admin -P wordlist.txt {target} ssh",
                "description": "Password cracker"
            },
            "metasploit": {
                "install": "sudo apt install metasploit-framework -y",
                "command": "msfconsole -q -x 'use {module}; run'",
                "description": "Exploitation framework"
            },
            "ping": {
                "install": "ping is installed by default",
                "command": "ping -c 4 {target}",
                "description": "Ping a host"
            },
            "whois": {
                "install": "sudo apt install whois -y",
                "command": "whois {target}",
                "description": "WHOIS lookup"
            },
            "dig": {
                "install": "sudo apt install dnsutils -y",
                "command": "dig {target}",
                "description": "DNS lookup"
            }
        }
        self.create_tools_directory()
    
    def create_tools_directory(self):
        if not os.path.exists(self.tools_path):
            os.makedirs(self.tools_path)
    
    def list_tools(self):
        """List all available tools"""
        result = "📚 **Available Cyber Tools:**\n\n"
        for name, info in self.tools.items():
            result += f"🔹 **{name}**: {info['description']}\n"
            result += f"   Command: `{info['command']}`\n\n"
        return result
    
    def run_tool(self, tool_name, target=None):
        """Run a specific tool"""
        if tool_name not in self.tools:
            return f"❌ Tool '{tool_name}' not found\n\nAvailable tools: {', '.join(self.tools.keys())}"
        
        tool_info = self.tools[tool_name]
        
        # Check if tool is installed
        if tool_name == "ping":
            # ping is always available
            pass
        else:
            check_cmd = f"which {tool_name}"
            check_result = subprocess.run(check_cmd, shell=True, capture_output=True, text=True)
            
            if check_result.returncode != 0:
                return f"⚠️ **{tool_name} is not installed**\n\nInstall with:\n`{tool_info['install']}`"
        
        # Build command
        command = tool_info['command']
        if target:
            command = command.replace('{target}', target)
        else:
            # If no target, use localhost
            command = command.replace('{target}', 'localhost')
        
        # Run the tool
        try:
            print(f"▶️ Running: {command}")
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=300)
            
            output = f"🔧 **Tool: {tool_name}**\n"
            output += f"📋 Command: `{command}`\n"
            output += f"{'='*50}\n"
            
            if result.stdout:
                # Limit output to 4000 characters
                stdout = result.stdout[:4000]
                output += f"✅ **Output:**\n```\n{stdout}\n```"
            if result.stderr:
                stderr = result.stderr[:1000]
                output += f"\n⚠️ **Errors:**\n```\n{stderr}\n```"
            
            if not result.stdout and not result.stderr:
                output += "✅ Command completed with no output"
            
            # Log the activity
            self.log_activity(tool_name, target, result.returncode)
            
            return output
        except subprocess.TimeoutExpired:
            return f"⏰ Tool '{tool_name}' timed out after 5 minutes"
        except Exception as e:
            return f"❌ Error running tool: {str(e)}"
    
    def log_activity(self, tool_name, target, status):
        """Log tool usage"""
        log_dir = "./logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "tool": tool_name,
            "target": target,
            "status": status
        }
        
        log_file = f"{log_dir}/tool_usage.json"
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        logs.append(log_entry)
        
        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    
    def get_tool_info(self, tool_name):
        """Get information about a specific tool"""
        if tool_name in self.tools:
            return self.tools[tool_name]
        return None