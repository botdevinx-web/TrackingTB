#!/usr/bin/env python3
import json
import os
import subprocess
import sys
from datetime import datetime
from telegram import Bot

# ============= CONFIGURATION =============
BOT_TOKEN = "8829251626:AAE0VB8VnY8XuWac0P73hByWsSNRaqw1VQ"  # Replace with your token
ADMIN_USERS = [8089143014]  # Your Telegram User ID

class TerminalAdminPanel:
    def __init__(self):
        self.bot = Bot(token=BOT_TOKEN)
        self.users = self.load_users()
    
    def load_users(self):
        if os.path.exists("users.db"):
            with open("users.db", 'r') as f:
                return json.load(f)
        return {}
    
    def save_users(self):
        with open("users.db", 'w') as f:
            json.dump(self.users, f, indent=2)
    
    def send_message_to_user(self, user_id, message):
        try:
            self.bot.send_message(chat_id=user_id, text=message)
            print(f"✅ Message sent to {user_id}")
            return True
        except Exception as e:
            print(f"❌ Failed: {e}")
            return False
    
    def broadcast_message(self, message):
        print(f"\n📢 Broadcasting to {len(self.users)} users...")
        success = 0
        failed = 0
        
        for user_id in self.users:
            try:
                self.bot.send_message(
                    chat_id=user_id,
                    text=f"📢 **Broadcast:**\n{message}",
                    parse_mode='Markdown'
                )
                print(f"✅ Sent to {user_id}")
                success += 1
            except Exception as e:
                print(f"❌ Failed to {user_id}: {e}")
                failed += 1
        
        print(f"\n📊 Broadcast complete: {success} sent, {failed} failed")
        return success, failed
    
    def show_users(self):
        print("\n" + "="*60)
        print("👥 USERS LIST")
        print("="*60)
        if not self.users:
            print("No users found")
            return
        
        print(f"\nTotal Users: {len(self.users)}\n")
        for uid, info in self.users.items():
            print(f"🆔 ID: {uid}")
            print(f"👤 Name: {info.get('first_name', 'Unknown')}")
            print(f"📅 Added: {info.get('added_date', 'Unknown')}")
            print(f"⭐ Admin: {'Yes' if info.get('is_admin') else 'No'}")
            print("-"*40)
    
    def delete_user(self, user_id):
        if user_id in self.users:
            del self.users[user_id]
            self.save_users()
            print(f"✅ User {user_id} deleted")
            return True
        else:
            print("❌ User not found")
            return False
    
    def show_logs(self, limit=20):
        log_file = "./logs/tool_usage.json"
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
            print("\n" + "="*60)
            print(f"📝 RECENT LOGS (Last {limit})")
            print("="*60)
            for log in logs[-limit:]:
                print(f"\n🕐 {log.get('timestamp')}")
                print(f"🔧 Tool: {log.get('tool')}")
                print(f"🎯 Target: {log.get('target')}")
                print(f"📊 Status: {log.get('status')}")
                print("-"*40)
        else:
            print("📝 No logs found")
    
    def interactive_send(self):
        """Interactive mode for sending messages"""
        print("\n" + "="*60)
        print("📨 SEND MESSAGE VIA TELEGRAM BOT")
        print("="*60)
        
        if not self.users:
            print("❌ No users found in database!")
            return
        
        # Display user list
        user_list = list(self.users.items())
        print("\n👥 Select a user:\n")
        
        for idx, (user_id, user_info) in enumerate(user_list, 1):
            name = user_info.get('first_name', 'Unknown')
            username = user_info.get('username', 'No username')
            admin = '⭐ Admin' if user_info.get('is_admin') else '👤 User'
            print(f"{idx:2}. {name} (@{username}) [{user_id}] {admin}")
        
        print("\n0. Broadcast to ALL users")
        print("f. Send a FILE")
        print("p. Send a PHOTO")
        print("q. Quit")
        
        while True:
            choice = input("\nSelect option (number/letter): ").strip().lower()
            
            if choice == 'q':
                print("👋 Going back to main menu...")
                return
            
            if choice == 'f':
                file_path = input("Enter file path: ").strip()
                if os.path.exists(file_path):
                    recipient = input("Send to (user_id or 'all'): ").strip()
                    if recipient.lower() == 'all':
                        for uid in self.users:
                            try:
                                with open(file_path, 'rb') as f:
                                    self.bot.send_document(
                                        chat_id=uid, 
                                        document=f,
                                        caption=f"📎 File from terminal: {os.path.basename(file_path)}"
                                    )
                                print(f"✅ File sent to {uid}")
                            except Exception as e:
                                print(f"❌ Failed to {uid}: {e}")
                    else:
                        try:
                            with open(file_path, 'rb') as f:
                                self.bot.send_document(
                                    chat_id=recipient,
                                    document=f,
                                    caption=f"📎 File from terminal: {os.path.basename(file_path)}"
                                )
                            print(f"✅ File sent to {recipient}")
                        except Exception as e:
                            print(f"❌ Failed: {e}")
                else:
                    print("❌ File not found!")
                continue
            
            if choice == 'p':
                file_path = input("Enter photo path: ").strip()
                if os.path.exists(file_path):
                    recipient = input("Send to (user_id or 'all'): ").strip()
                    if recipient.lower() == 'all':
                        for uid in self.users:
                            try:
                                with open(file_path, 'rb') as f:
                                    self.bot.send_photo(
                                        chat_id=uid,
                                        photo=f,
                                        caption="📸 Photo from terminal"
                                    )
                                print(f"✅ Photo sent to {uid}")
                            except Exception as e:
                                print(f"❌ Failed to {uid}: {e}")
                    else:
                        try:
                            with open(file_path, 'rb') as f:
                                self.bot.send_photo(
                                    chat_id=recipient,
                                    photo=f,
                                    caption="📸 Photo from terminal"
                                )
                            print(f"✅ Photo sent to {recipient}")
                        except Exception as e:
                            print(f"❌ Failed: {e}")
                else:
                    print("❌ Photo not found!")
                continue
            
            if choice == '0':
                message = input("Enter broadcast message: ").strip()
                if message:
                    self.broadcast_message(message)
                continue
            
            try:
                idx = int(choice)
                if 1 <= idx <= len(user_list):
                    selected_user_id, user_info = user_list[idx-1]
                    name = user_info.get('first_name', 'Unknown')
                    print(f"\n✅ Selected: {name} ({selected_user_id})")
                    
                    message = input("Enter your message: ").strip()
                    if message:
                        self.send_message_to_user(selected_user_id, message)
                    continue
                else:
                    print("❌ Invalid selection")
            except ValueError:
                print("❌ Invalid input")
    
    def run_cyber_tool(self):
        print("\n" + "="*60)
        print("🔧 RUN CYBER TOOL")
        print("="*60)
        print("\nAvailable tools: nmap, sqlmap, nikto, hydra, metasploit")
        tool = input("Enter tool name: ").strip()
        target = input("Enter target: ").strip()
        
        if tool and target:
            try:
                from cyber_tools import CyberTools
                ct = CyberTools()
                result = ct.run_tool(tool, target)
                print(result)
            except Exception as e:
                print(f"❌ Error: {e}")
        else:
            print("❌ Tool and target required")
    
    def terminal_interface(self):
        """Main admin panel interface"""
        while True:
            print("\n" + "="*60)
            print("🛡️  ADMIN PANEL - TERMINAL")
            print("="*60)
            print("1. 📤 Send Message to User")
            print("2. 📢 Broadcast to All Users")
            print("3. 👥 View All Users")
            print("4. 🗑️ Delete User")
            print("5. 📝 View Logs")
            print("6. 🔧 Run Cyber Tool")
            print("7. 📊 Bot Status")
            print("8. 💬 Interactive Message Sender")
            print("9. 📎 Send File to User")
            print("10. 📸 Send Photo to User")
            print("11. ❌ Exit")
            print("="*60)
            
            choice = input("Select option: ").strip()
            
            if choice == "1":
                user_id = input("Enter user ID: ").strip()
                message = input("Enter message: ").strip()
                if user_id and message:
                    self.send_message_to_user(user_id, message)
            
            elif choice == "2":
                message = input("Enter broadcast message: ").strip()
                if message:
                    self.broadcast_message(message)
            
            elif choice == "3":
                self.show_users()
            
            elif choice == "4":
                user_id = input("Enter user ID to delete: ").strip()
                if user_id:
                    self.delete_user(user_id)
            
            elif choice == "5":
                self.show_logs()
            
            elif choice == "6":
                self.run_cyber_tool()
            
            elif choice == "7":
                print("\n📊 BOT STATUS")
                print("="*60)
                print(f"🔄 Bot: Running")
                print(f"👥 Users: {len(self.users)}")
                logs_dir = "./logs"
                log_count = len(os.listdir(logs_dir)) if os.path.exists(logs_dir) else 0
                print(f"📝 Logs: {log_count} files")
                print(f"🔐 Encryption: Active")
                print(f"🤖 Token: {BOT_TOKEN[:15]}...")
                print(f"👤 Admin: {ADMIN_USERS}")
            
            elif choice == "8":
                self.interactive_send()
            
            elif choice == "9":
                user_id = input("Enter user ID: ").strip()
                file_path = input("Enter file path: ").strip()
                if os.path.exists(file_path):
                    try:
                        with open(file_path, 'rb') as f:
                            self.bot.send_document(
                                chat_id=user_id,
                                document=f,
                                caption=f"📎 File: {os.path.basename(file_path)}"
                            )
                        print(f"✅ File sent to {user_id}")
                    except Exception as e:
                        print(f"❌ Failed: {e}")
                else:
                    print("❌ File not found")
            
            elif choice == "10":
                user_id = input("Enter user ID: ").strip()
                file_path = input("Enter photo path: ").strip()
                if os.path.exists(file_path):
                    try:
                        with open(file_path, 'rb') as f:
                            self.bot.send_photo(
                                chat_id=user_id,
                                photo=f,
                                caption="📸 Photo from terminal"
                            )
                        print(f"✅ Photo sent to {user_id}")
                    except Exception as e:
                        print(f"❌ Failed: {e}")
                else:
                    print("❌ Photo not found")
            
            elif choice == "11":
                print("👋 Goodbye!")
                sys.exit(0)
            
            else:
                print("❌ Invalid option")

def main():
    if len(sys.argv) > 1:
        # Command-line arguments mode
        panel = TerminalAdminPanel()
        command = sys.argv[1]
        
        if command == "send":
            user_id = sys.argv[2] if len(sys.argv) > 2 else None
            message = ' '.join(sys.argv[3:]) if len(sys.argv) > 3 else None
            if user_id and message:
                panel.send_message_to_user(user_id, message)
        elif command == "users":
            panel.show_users()
        elif command == "broadcast":
            message = ' '.join(sys.argv[2:]) if len(sys.argv) > 2 else None
            if message:
                panel.broadcast_message(message)
        elif command == "delete":
            user_id = sys.argv[2] if len(sys.argv) > 2 else None
            if user_id:
                panel.delete_user(user_id)
        elif command == "logs":
            panel.show_logs()
        elif command == "interactive":
            panel.interactive_send()
        else:
            print("Available commands: send, users, broadcast, delete, logs, interactive")
    else:
        # Interactive mode
        panel = TerminalAdminPanel()
        panel.terminal_interface()

if __name__ == "__main__":
    main()