# 🧠 Athena: Your Private AI Assistant

> **ELI5**: Athena is like having ChatGPT, but it runs on your own computer, keeps your data private, and can actually *do things* for you (not just chat).

![Athena Demo](docs/demo.gif)
*Athena understanding natural language and intelligently managing files*

## 🌟 What Makes Athena Special?

### For Business People:
- **Completely Private**: No data sent to the cloud - everything runs on your machine
- **Actually Useful**: Can manage your files, emails, calendar (not just answer questions)
- **Cost-Free**: No monthly subscriptions or API costs after setup
- **Extensible**: Easy to add new capabilities as your needs grow

### For Technical People:
- **Local LLM**: Powered by Ollama (Llama 3.2 3B)
- **Modular Architecture**: Clean separation between AI brain and tool servers
- **MCP-Style Protocol**: Standardized communication between components
- **Production Ready**: Error handling, logging, graceful degradation

## 🎯 What Can Athena Do Right Now?

```
You: "What files do I have?"
Athena: I found 3 files: test.txt (35 bytes), notes.txt (67 bytes), and meeting.txt (42 bytes)

You: "Read my meeting notes"
Athena: Here's what I found in meeting.txt: "Project meeting tomorrow at 2pm"

You: "Show me my text documents"
Athena: Here are your text files: test.txt, notes.txt, meeting.txt
```

**Current Capabilities:**
- 📁 **File Management**: List, read, and analyze files intelligently
- 🧠 **Natural Language**: Understands conversational requests, not just commands
- 🔒 **Privacy-First**: All processing happens locally on your machine
- 💬 **Context Aware**: Remembers your conversation and provides relevant responses

**Coming Soon:**
- 📧 Email integration and management
- 📅 Calendar scheduling and planning
- 🗂️ Advanced document analysis and search
- 🤖 Proactive assistance and planning

## 🚀 Quick Start

### Prerequisites
- Windows 10/11 (Mac/Linux support coming soon)
- Python 3.8+ 
- 8GB+ RAM (for local AI model)

### 1. Install Ollama (The AI Brain)
1. Go to [ollama.ai](https://ollama.ai) and download for Windows
2. Install and restart your computer
3. Open PowerShell and run:
```powershell
ollama pull llama3.2:3b
ollama run llama3.2:3b
# Type "Hello!" to test - you should get a response
# Type /bye to exit
```

### 2. Set Up Athena
```powershell
# Clone the repository
git clone https://github.com/[your-username]/athena-ai-assistant.git
cd athena-ai-assistant

# Create virtual environment
python -m venv venv
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create test data
mkdir data
"Hello, this is my first document!" | Out-File -FilePath data\test.txt -Encoding UTF8
"Project meeting tomorrow at 2pm" | Out-File -FilePath data\meeting.txt -Encoding UTF8

# Start Athena
python chat_athena.py
```

### 3. Start Chatting!
```
💬 You: what files do i have?
🤖 Athena: I found 2 files: test.txt and meeting.txt

💬 You: read my meeting file
🤖 Athena: Here's what I found: "Project meeting tomorrow at 2pm"
```

## 🏗️ Architecture Overview

### ELI5 Architecture:
Think of Athena like a smart office with different departments:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   🧠 AI Brain        │    │  📋 Main Athena     │    │ 📁 File Helper  │
│                       │    │    (Client)          │    │   (Server)      │
│ • Understands         │◄──►│ • Coordinates      │◄──►│ • Manages files │
│   what you want       │    │   everything         │    │ • Reads docs    │
│ • Plans actions       │    │ • Talks to you       │    │ • Lists folders │
└─────────────────┘    └─────────────────┘    └─────────────────┘
        │                               │                             │
        └───────────────────────┼───────────────────────┘
                                ▼
                    📧 Email Helper    📅 Calendar Helper
                     (Coming Soon)     (Coming Soon)
```

### Technical Architecture:

**AI Brain** (`ai_brain.py`):
- Local LLM (Llama 3.2 3B via Ollama)
- Query understanding and action planning
- Response synthesis and conversation memory

**Smart Client** (`smart_athena_client.py`):
- Orchestrates communication between AI brain and servers
- Handles user interaction and conversation flow
- Normalizes AI outputs for reliable server communication

**File Server** (`robust_file_server.py`):
- Safe file operations within designated directories
- Support for reading, listing, and analyzing files
- Security boundaries and error handling

**Communication Protocol**:
- JSON-based tool calling interface
- Async/await for responsive performance
- Graceful error handling and recovery

## 🔧 Development

### Project Structure
```
athena-ai-assistant/
├── ai_brain.py              # Local LLM integration and intelligence
├── smart_athena_client.py   # Main orchestrator and user interface
├── robust_file_server.py    # File management server
├── chat_athena.py          # Quick-start chat interface
├── data/                   # User documents (create your own)
├── docs/                   # Documentation and demos
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

### Key Design Principles

**1. Privacy First**
- All processing happens locally
- No data sent to external services
- User controls their own data completely

**2. Modular Design**
- Each server handles one domain (files, email, calendar)
- Easy to add new capabilities without changing core system
- Clean separation of concerns

**3. User-Centric**
- Natural language interface (not technical commands)
- Graceful error handling with helpful messages
- Context-aware conversations

**4. Production Ready**
- Comprehensive error handling and logging
- Security boundaries and input validation
- Performance monitoring and optimization

### Adding New Servers

Want to add email or calendar support? Here's how:

1. **Create a new server** (e.g., `email_server.py`):
```python
class EmailServer:
    def __init__(self):
        self.tools = {
            "send_email": self.send_email,
            "read_inbox": self.read_inbox
        }
    
    async def send_email(self, to: str, subject: str, body: str):
        # Implementation here
        pass
```

2. **Connect to Athena**:
```python
# In main()
email_server = EmailServer()
await athena.add_server("email", email_server)
```

3. **The AI automatically learns** how to use the new capabilities!

## 📊 Performance & Requirements

### System Requirements
- **Minimum**: 8GB RAM, 4GB free disk space
- **Recommended**: 16GB RAM, SSD storage
- **AI Model Size**: ~2GB (Llama 3.2 3B)

### Performance Benchmarks
- **Query Response Time**: < 2 seconds average
- **File Operations**: < 500ms for typical documents
- **Memory Usage**: ~4GB during operation
- **Startup Time**: ~10 seconds (loading AI model)

## 🛡️ Security & Privacy

### What Data Stays Local
- ✅ All your documents and files
- ✅ Conversation history and context
- ✅ AI model inference and responses
- ✅ Personal preferences and settings

### What Never Leaves Your Machine
- ❌ File contents or metadata
- ❌ Conversation logs
- ❌ Usage patterns or analytics
- ❌ Personal information of any kind

### Security Features
- **Sandboxed file access** - can only access designated directories
- **Input validation** - prevents malicious commands
- **No network calls** - except for initial setup
- **Local encryption** - conversation history encrypted at rest

## 🎯 Use Cases

### For Professionals
- **Document Management**: "Find all my contracts from last month"
- **Meeting Prep**: "What's my schedule tomorrow and what files do I need?"
- **Email Triage**: "Show me urgent emails from clients"
- **Report Generation**: "Summarize this quarter's project documents"

### For Students  
- **Research Organization**: "Find all my notes about machine learning"
- **Assignment Tracking**: "What assignments are due this week?"
- **Study Planning**: "What topics should I review for my exam?"

### For Personal Use
- **Photo Organization**: "Show me pictures from my vacation"
- **Financial Tracking**: "What were my expenses last month?"
- **Health Monitoring**: "Track my workout progress"

## 🚀 Roadmap

### Phase 1: Foundation ✅ (Current)
- [x] Local AI brain with conversation abilities
- [x] File management and document reading
- [x] Natural language query processing
- [x] Modular server architecture

### Phase 2: Productivity Integration (Next 4 weeks)
- [ ] Email server with intelligent filtering and responses
- [ ] Calendar integration with smart scheduling
- [ ] Document analysis and summarization
- [ ] Cross-platform support (Mac, Linux)

### Phase 3: Advanced Intelligence (8 weeks)
- [ ] Proactive assistance and suggestions
- [ ] Learning from user patterns and preferences
- [ ] Advanced reasoning and planning capabilities
- [ ] Integration with popular productivity tools

### Phase 4: Community & Ecosystem (12 weeks)
- [ ] Plugin marketplace for community-built servers
- [ ] GUI application for non-technical users
- [ ] Mobile companion app
- [ ] Enterprise deployment options

## 🤝 Contributing

We welcome contributions! Here's how you can help:

### For Non-Technical Contributors
- **Test and report bugs** - use Athena and tell us what breaks
- **Suggest features** - what would make Athena more useful for you?
- **Documentation** - help improve our ELI5 explanations
- **User stories** - share how you'd want to use Athena

### For Technical Contributors
- **New servers** - build email, calendar, or other integrations
- **Performance optimization** - make Athena faster and more efficient
- **Cross-platform support** - help us support Mac and Linux
- **Security audits** - help ensure user privacy and data safety

### Getting Started
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and test thoroughly
4. Submit a pull request with a clear description

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Ollama Team** - for making local LLM deployment accessible
- **Meta AI** - for the Llama model family
- **Anthropic** - for inspiration from Claude's helpful AI principles
- **Open Source Community** - for the tools and libraries that make this possible

## 📞 Support

**For Users:**
- 📖 Check our [Documentation](docs/)
- 🐛 Report bugs via [GitHub Issues](https://github.com/[username]/athena-ai-assistant/issues)
- 💬 Join our [Discord Community](https://discord.gg/athena-ai)

**For Developers:**
- 📚 See [Development Guide](docs/development.md)
- 🔧 Check [API Documentation](docs/api.md)
- 💡 Browse [Example Servers](examples/)

---

**Built with ❤️ by [Your Name]**  
*Bridging the gap between commercial vision and engineering reality*