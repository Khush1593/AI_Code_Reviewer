# 🛡️ Code Reviewer MCP Demo

## Overview

This project demonstrates how to build a **multi-server MCP (Model Context Protocol) agent system** for automated code review and security analysis. It combines:

- **Official Node.js MCP server** for filesystem operations
- **Custom Python MCP server** for AI-powered code security analysis
- **LangChain agent orchestration** with Groq LLM

## Features

- **Multi-server MCP integration:** Connects to both Node.js and Python MCP servers.
- **Agent workflow:** Reads code, analyzes security, and summarizes findings.
- **Security scanning:** Uses Bandit to detect vulnerabilities in Python code.
- **Logging:** Tracks all operations for debugging and audit.
- **Error handling:** Graceful handling of timeouts and exceptions.

## Skills Demonstrated

- MCP protocol usage and multi-server orchestration
- Integration of external security tools (Bandit)
- Building custom MCP tools in Python
- LangChain agent design and prompt engineering
- Asynchronous Python programming
- Robust error handling and logging

## File Structure

```
.
├── client.py           # MCP client and agent orchestration
├── server.py           # Custom Python MCP server with Bandit integration
├── requirements.txt    # Python dependencies
├── .gitignore          # Ignore venv, logs, .env, etc.
```

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/code-reviewer-mcp-demo.git
cd code-reviewer-mcp-demo
```

### 2. Install dependencies

```bash
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

### 3. Set up Bandit

```bash
pip install bandit
```

### 4. Run the MCP servers

- **Node.js server:** (filesystem)
  ```bash
  npx -y @modelcontextprotocol/server-filesystem <your-directory>
  ```
- **Python server:** (code reviewer)
  ```bash
  python server.py
  ```

### 5. Run the client

```bash
python client.py
```

## Example Output

```
Step 1: Initializing MCP client...
Step 2: Initializing AI model (Groq)...
Step 3: Creating agent...
Step 4: Sending code review request to agent...
CODE REVIEW COMPLETED SUCCESSFULLY

Security Review Summary:
1. File read successfully
2. Security scan completed (Bandit)
3. No vulnerabilities found
```

![Sample Output](image.png)

## How It Works

1. **Client** connects to both MCP servers.
2. **Agent** reads the target file using the Node.js filesystem server.
3. **Agent** sends the code to the Python server for security analysis.
4. **Python server** saves code to a temp file, runs Bandit, and returns results.
5. **Agent** summarizes findings and displays them.

## Extending the Project

- Add more tools to `server.py` (e.g., code style checks, linting).
- Integrate other LLMs or agent frameworks.
- Support more file types or languages.

## Notes

- Paths are hardcoded for demonstration. Update them as needed.
- Ensure Bandit is installed and available in your environment.
- For production, use environment variables and secure API key management.

## Connect & Build Together

Let's connect and build together! Feel free to reach out on [LinkedIn](https://www.linkedin.com/in/khush-patel-2a022026b/).

## License

MIT

---

**Showcase your MCP, agent, and security automation skills with this project!**

