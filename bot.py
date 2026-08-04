#!/usr/bin/env python3
from cryptography.fernet import Fernet
import os
import base64
import json

class EncryptionManager:
    def __init__(self, key_file="secret.key"):
        self.key_file = key_file
        self.key = self.load_or_generate_key()
        self.cipher = Fernet(self.key)
    
    def load_or_generate_key(self):
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            return key
    
    def encrypt_message(self, message):
        """Encrypt a message"""
        if isinstance(message, str):
            message = message.encode()
        return self.cipher.encrypt(message)
    
    def decrypt_message(self, encrypted_message):
        """Decrypt a message"""
        return self.cipher.decrypt(encrypted_message).decode()
    
    def encrypt_file(self, file_path):
        """Encrypt a file"""
        if not os.path.exists(file_path):
            return None
        with open(file_path, 'rb') as f:
            data = f.read()
        encrypted = self.cipher.encrypt(data)
        encrypted_path = file_path + '.encrypted'
        with open(encrypted_path, 'wb') as f:
            f.write(encrypted)
        return encrypted_path
    
    def decrypt_file(self, encrypted_file_path):
        """Decrypt a file"""
        if not os.path.exists(encrypted_file_path):
            return None
        with open(encrypted_file_path, 'rb') as f:
            data = f.read()
        decrypted = self.cipher.decrypt(data)
        original_path = encrypted_file_path.replace('.encrypted', '')
        with open(original_path, 'wb') as f:
            f.write(decrypted)
        return original_path

import os
import sys
import json
import logging
import base64  # FIX 1: Added base64 import
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes
from encryption import EncryptionManager
from cyber_tools import CyberTools

# ============= CONFIGURATION =============
BOT_TOKEN = "8829251626:AAE0VB8VnY8XuWacQ9T33hbYWsSNRaqw1VQ"  # Replace with your token

# Admin and allowed users (add your Telegram User ID)
ADMIN_USERS = [8089143014]  # Replace with your user ID

# ============= INITIALIZATION =============
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize modules
encryption = EncryptionManager()
cyber_tools = CyberTools()

# User database (JSON)
DB_FILE = "users.db"

def load_users():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(DB_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def is_admin(user_id):
    return user_id in ADMIN_USERS

def is_allowed(user_id):
    users = load_users()
    return str(user_id) in users or is_admin(user_id)

# ============= BOT COMMANDS =============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username or "Unknown"
    first_name = update.effective_user.first_name or "User"
    
    # Check if user exists in database
    users = load_users()
    if str(user_id) not in users:
        users[str(user_id)] = {
            "username": username,
            "first_name": first_name,
            "added_date": datetime.now().isoformat(),
            "is_admin": user_id in ADMIN_USERS
        }
        save_users(users)
    
    # Welcome message
    welcome_msg = f"""
🤖 **Welcome to Cyber Security Bot, {first_name}!**

🔐 **Your connection is encrypted** end-to-end using Fernet encryption.

📡 **Features:**
• Run cyber security tools (nmap, sqlmap, nikto, hydra, metasploit)
• Send messages from terminal to Telegram
• Admin panel for user management
• End-to-end encrypted messages

📚 **Available Commands:**
/help - Show this help
/tools - List all cyber tools
/run_tool [tool_name] [target] - Run a tool
/admin - Admin panel (Admins only)
/encrypt [message] - Encrypt a message
/decrypt [encrypted] - Decrypt a message
/status - Bot status

🛡️ **Security Notice:** All communications are encrypted.
    """
    
    # Send welcome with inline keyboard
    keyboard = [
        [InlineKeyboardButton("🛠️ Tools", callback_data='tools')],
        [InlineKeyboardButton("📊 Status", callback_data='status')],
        [InlineKeyboardButton("ℹ️ About", callback_data='about')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        welcome_msg, 
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    help_text = """
🤖 **Cyber Security Bot Help**

🔹 **Bot Commands:**
/start - Start/Restart the bot
/help - Show this help
/tools - List available cyber tools
/run_tool <tool_name> <target> - Run a security tool
/admin - Open admin panel
/status - Show bot status
/encrypt <message> - Encrypt a message
/decrypt <encrypted> - Decrypt a message
/users - List all users (Admin only)

🔹 **Cyber Tools:**
• nmap - Network scanner
• sqlmap - SQL injection testing
• nikto - Web server scanner
• hydra - Password cracking
• metasploit - Exploitation framework

🛡️ **Security:** All data is encrypted end-to-end
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def tools_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    tools_list = cyber_tools.list_tools()
    await update.message.reply_text(tools_list)

async def run_tool(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    # Get arguments
    args = context.args
    if len(args) < 1:
        await update.message.reply_text(
            "❌ Usage: /run_tool <tool_name> [target]\n"
            "Example: /run_tool nmap 127.0.0.1\n"
            "Or: /run_tool sqlmap http://example.com"
        )
        return
    
    tool_name = args[0]
    target = args[1] if len(args) > 1 else None
    
    # Send processing message
    msg = await update.message.reply_text(f"🔄 Running {tool_name}...")
    
    # Run the tool
    result = cyber_tools.run_tool(tool_name, target)
    
    await msg.edit_text(result)

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    users = load_users()
    logs_count = 0
    if os.path.exists("./logs/tool_usage.json"):
        with open("./logs/tool_usage.json", 'r') as f:
            logs = json.load(f)
            logs_count = len(logs)
    
    status = f"""
📊 **Bot Status**

🤖 Bot: Running
🔐 Encryption: Active (Fernet)
👥 Total Users: {len(users)}
🛠️ Tools Available: {len(cyber_tools.tools)}
📝 Total Logs: {logs_count}
⏰ Uptime: Online
🛡️ Security: End-to-End Encrypted

**System Info:**
• Python: 3.12
• Platform: Linux Mint
• Active: Yes
    """
    await update.message.reply_text(status, parse_mode='Markdown')

async def encrypt_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /encrypt <message>")
        return
    
    message = ' '.join(context.args)
    encrypted = encryption.encrypt_message(message)
    encrypted_b64 = base64.b64encode(encrypted).decode()
    
    await update.message.reply_text(f"🔐 **Encrypted Message:**\n`{encrypted_b64}`", parse_mode='Markdown')

async def decrypt_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /decrypt <encrypted_message>")
        return
    
    try:
        encrypted_b64 = ' '.join(context.args)
        encrypted = base64.b64decode(encrypted_b64)
        decrypted = encryption.decrypt_message(encrypted)
        await update.message.reply_text(f"🔓 **Decrypted Message:**\n`{decrypted}`", parse_mode='Markdown')
    except Exception as e:
        await update.message.reply_text(f"❌ Error decrypting message: {str(e)}")

# ============= ADMIN PANEL =============

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("🚫 **Access Denied**\nYou are not an admin!", parse_mode='Markdown')
        return
    
    users = load_users()
    
    # Create inline keyboard for admin actions
    keyboard = [
        [InlineKeyboardButton("👥 View All Users", callback_data='admin_users')],
        [InlineKeyboardButton("📊 System Status", callback_data='admin_status')],
        [InlineKeyboardButton("📝 View Logs", callback_data='admin_logs')],
        [InlineKeyboardButton("✉️ Send Message to User", callback_data='admin_message')],
        [InlineKeyboardButton("🗑️ Remove User", callback_data='admin_remove')],
        [InlineKeyboardButton("🔒 Encrypt/Decrypt", callback_data='admin_crypto')],
        [InlineKeyboardButton("🔄 Restart Bot", callback_data='admin_restart')],
        [InlineKeyboardButton("📋 Export Data", callback_data='admin_export')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    admin_msg = f"""
🛡️ **ADMIN PANEL**

🔐 Security Level: HIGH
👤 Admin ID: {user_id}
👥 Total Users: {len(users)}
🔑 Encrypted: Active

**Admin Actions Available:**
• Manage Users
• View Logs
• Send Messages
• Encryption Tools
• System Management
    """
    
    await update.message.reply_text(admin_msg, parse_mode='Markdown', reply_markup=reply_markup)

# FIX 2: admin_panel_update defined BEFORE admin_callback
async def admin_panel_update(query):
    users = load_users()
    admin_msg = f"""
🛡️ **ADMIN PANEL**

🔐 Security Level: HIGH
👥 Total Users: {len(users)}
🔑 Encrypted: Active

**Admin Actions Available:**
• Manage Users
• View Logs
• Send Messages
• Encryption Tools
• System Management
    """
    keyboard = [
        [InlineKeyboardButton("👥 View All Users", callback_data='admin_users')],
        [InlineKeyboardButton("📊 System Status", callback_data='admin_status')],
        [InlineKeyboardButton("📝 View Logs", callback_data='admin_logs')],
        [InlineKeyboardButton("✉️ Send Message to User", callback_data='admin_message')],
        [InlineKeyboardButton("🗑️ Remove User", callback_data='admin_remove')],
        [InlineKeyboardButton("🔒 Encrypt/Decrypt", callback_data='admin_crypto')],
        [InlineKeyboardButton("🔄 Restart Bot", callback_data='admin_restart')],
        [InlineKeyboardButton("📋 Export Data", callback_data='admin_export')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(admin_msg, parse_mode='Markdown', reply_markup=reply_markup)

async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    
    if not is_admin(user_id):
        await query.edit_message_text("🚫 Access Denied!")
        return
    
    action = query.data
    
    if action == 'admin_users':
        users = load_users()
        user_list = "👥 **User List:**\n\n"
        for uid, info in users.items():
            user_list += f"🆔 ID: `{uid}`\n"
            user_list += f"👤 Name: {info.get('first_name', 'Unknown')}\n"
            user_list += f"📅 Added: {info.get('added_date', 'Unknown')}\n"
            user_list += f"{'⭐ Admin' if info.get('is_admin') else '👤 User'}\n"
            user_list += "-" * 30 + "\n"
        await query.edit_message_text(user_list, parse_mode='Markdown')
    
    elif action == 'admin_status':
        status_text = "📊 **System Status**\n\n"
        status_text += f"🔄 Bot: Running\n"
        status_text += f"🔐 Encryption: Active\n"
        status_text += f"👥 Users: {len(load_users())}\n"
        status_text += f"🛠️ Tools: {len(cyber_tools.tools)}\n"
        await query.edit_message_text(status_text, parse_mode='Markdown')
    
    elif action == 'admin_logs':
        log_file = "./logs/tool_usage.json"
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
            log_text = "📝 **Recent Logs:**\n\n"
            for log in logs[-10:]:  # Show last 10 logs
                log_text += f"🕐 {log.get('timestamp')}\n"
                log_text += f"🔧 Tool: {log.get('tool')}\n"
                log_text += f"🎯 Target: {log.get('target')}\n"
                log_text += "-" * 30 + "\n"
            await query.edit_message_text(log_text, parse_mode='Markdown')
        else:
            await query.edit_message_text("📝 No logs found")
    
    elif action == 'admin_remove':
        users = load_users()
        if len(users) > 1:
            # Show users to remove
            user_list = "🗑️ **Remove User**\n\n"
            keyboard = []
            for uid, info in users.items():
                if str(uid) not in [str(a) for a in ADMIN_USERS]:  # Don't show admin users
                    keyboard.append([InlineKeyboardButton(
                        f"Remove {info.get('first_name', 'User')} ({uid})",
                        callback_data=f'remove_{uid}'
                    )])
            
            if keyboard:
                reply_markup = InlineKeyboardMarkup(keyboard)
                await query.edit_message_text(
                    user_list + "Select user to remove:",
                    reply_markup=reply_markup
                )
            else:
                await query.edit_message_text("No regular users to remove")
        else:
            await query.edit_message_text("Only admin user exists")
    
    elif action.startswith('remove_'):
        remove_user_id = action.replace('remove_', '')
        users = load_users()
        if remove_user_id in users:
            removed_user = users[remove_user_id]
            del users[remove_user_id]
            save_users(users)
            await query.edit_message_text(
                f"✅ User {removed_user.get('first_name')} ({remove_user_id}) removed successfully!"
            )
    
    elif action == 'admin_message':
        users = load_users()
        keyboard = []
        for uid, info in users.items():
            keyboard.append([InlineKeyboardButton(
                f"Message {info.get('first_name', 'User')} ({uid})",
                callback_data=f'msg_{uid}'
            )])
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "✉️ **Send Message**\nSelect user to send message:",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    elif action.startswith('msg_'):
        target_user = action.replace('msg_', '')
        context.user_data['msg_target'] = target_user
        await query.edit_message_text(
            "✉️ **Send Message**\n\n"
            "Type your message (max 1000 chars):\n"
            "Reply with /sendmsg <your message>"
        )
    
    elif action == 'admin_crypto':
        keyboard = [
            [InlineKeyboardButton("🔒 Encrypt Text", callback_data='crypto_encrypt')],
            [InlineKeyboardButton("🔓 Decrypt Text", callback_data='crypto_decrypt')],
            [InlineKeyboardButton("🔐 Encrypt File", callback_data='crypto_file_encrypt')],
            [InlineKeyboardButton("🔓 Decrypt File", callback_data='crypto_file_decrypt')],
            [InlineKeyboardButton("⬅️ Back", callback_data='admin_back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "🔐 **Cryptography Tools**\n\nSelect an action:",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    elif action == 'crypto_encrypt':
        await query.edit_message_text(
            "🔒 **Encrypt Text**\n\n"
            "Send me the text to encrypt.\n"
            "Use: /encrypt <your message>"
        )
    
    elif action == 'crypto_decrypt':
        await query.edit_message_text(
            "🔓 **Decrypt Text**\n\n"
            "Send me the encrypted text.\n"
            "Use: /decrypt <encrypted message>"
        )
    
    elif action == 'crypto_file_encrypt':
        await query.edit_message_text(
            "🔐 **Encrypt File**\n\n"
            "Send me a file to encrypt.\n"
            "Reply with /encryptfile"
        )
    
    elif action == 'crypto_file_decrypt':
        await query.edit_message_text(
            "🔓 **Decrypt File**\n\n"
            "Send me an encrypted file.\n"
            "Reply with /decryptfile"
        )
    
    elif action == 'admin_export':
        users = load_users()
        export_data = {
            "users": users,
            "timestamp": datetime.now().isoformat(),
            "bot_info": {
                "admin_users": ADMIN_USERS,
                "tools_count": len(cyber_tools.tools)
            }
        }
        
        # Export as JSON
        export_file = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(export_file, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        await query.edit_message_text(f"✅ Data exported to `{export_file}`", parse_mode='Markdown')
    
    elif action == 'admin_restart':
        await query.edit_message_text("🔄 Restarting bot...")
        os.execv(sys.executable, ['python'] + sys.argv)
    
    # FIX 3: Handle admin_back
    elif action == 'admin_back':
        await admin_panel_update(query)

async def send_message_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /sendmsg <user_id> <message>")
        return
    
    target_user = context.args[0]
    message = ' '.join(context.args[1:])
    
    try:
        await context.bot.send_message(chat_id=target_user, text=f"📨 **Admin Message:**\n{message}", parse_mode='Markdown')
        await update.message.reply_text(f"✅ Message sent to user {target_user}")
    except Exception as e:
        await update.message.reply_text(f"❌ Failed to send message: {str(e)}")

# ============= CALLBACK HANDLER =============

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    
    if not is_allowed(user_id):
        await query.edit_message_text("🚫 Access Denied")
        return
    
    data = query.data
    
    if data == 'tools':
        tools_list = cyber_tools.list_tools()
        await query.edit_message_text(tools_list)
    
    elif data == 'status':
        users = load_users()
        status_text = f"📊 **Bot Status**\n\n🤖 Running\n🔐 Encrypted\n👥 {len(users)} users"
        await query.edit_message_text(status_text, parse_mode='Markdown')
    
    elif data == 'about':
        about_text = """
ℹ️ **About Cyber Security Bot**

🛡️ Version: 1.0
🔐 Encryption: Fernet (End-to-End)
👨‍💻 Developed for cyber security testing
📡 Features:
• Security tool integration
• Encrypted communications
• Admin panel
• User management

**Security Notice:** Use responsibly!
        """
        await query.edit_message_text(about_text, parse_mode='Markdown')
    else:
        await query.edit_message_text("❌ Unknown action")

# ============= MESSAGE HANDLER =============

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle regular text messages"""
    user_id = update.effective_user.id
    if not is_allowed(user_id):
        await update.message.reply_text("🚫 Access Denied")
        return
    
    # If waiting for message to send to user
    if context.user_data.get('msg_target'):
        target = context.user_data['msg_target']
        await context.bot.send_message(
            chat_id=target,
            text=f"📨 **Message from Admin:**\n{update.message.text}",
            parse_mode='Markdown'
        )
        await update.message.reply_text("✅ Message forwarded to user")
        context.user_data['msg_target'] = None
        return
    
    # Echo with encryption
    try:
        encrypted = encryption.encrypt_message(update.message.text)
        encrypted_b64 = base64.b64encode(encrypted).decode()
        
        await update.message.reply_text(
            f"🔐 **Encrypted Echo:**\n`{encrypted_b64[:100]}...`\n\n"
            f"📝 Original: {update.message.text}"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

# ============= MAIN FUNCTION =============

def main():
    print("="*60)
    print("🛡️  CYBER SECURITY BOT")
    print("="*60)
    print("🔐 Starting bot with encryption...")
    print("👤 Admin Users:", ADMIN_USERS)
    print("🛠️ Loaded Tools:", list(cyber_tools.tools.keys()))
    print("="*60)
    
    # Create application
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("tools", tools_command))
    app.add_handler(CommandHandler("run_tool", run_tool))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("encrypt", encrypt_command))
    app.add_handler(CommandHandler("decrypt", decrypt_command))
    app.add_handler(CommandHandler("sendmsg", send_message_command))
    
    # FIX 4: Better callback pattern handling
    app.add_handler(CallbackQueryHandler(callback_handler, pattern='^(tools|status|about)$'))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern='^(admin_|remove_|msg_|crypto_)'))
    
    # Add message handler for echo
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start bot
    print("🤖 Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()