import asyncio, sys
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq

from dotenv import load_dotenv
load_dotenv()

allowed_directory = r"C:\Users\kpatel\Desktop\mcp-hello" # provide the path of directory 
file_to_modify = r"C:\Users\kpatel\Desktop\mcp-hello\weatherserver.py" # provide the complete path of file that we want to review

async def create_mcp_client():
    
    client = MultiServerMCPClient({
            "code-reviewer": {
                "command": "python",
                "args": ["server.py"],  
                "transport": "stdio"
            },
            "filesystem": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-filesystem",
                allowed_directory
            ],
            "transport": "stdio"
        }
        }
    )

    tools = await client.get_tools()

    print("-"*80)
    print("Successfully loaded tools from the Node.js MCP server.")
    print("Available tools:", [tool.name for tool in tools])
    print("-"*80)

    return client, tools

async def main():
    try:
        print("Step 1: Initializing MCP client...")
        client, tools = await create_mcp_client()

        print("Step 2: Initializing AI model (Groq)...")
        model = ChatGroq(
            model="openai/gpt-oss-20b",
            timeout=120,  # 2 minute timeout
            max_retries=2
        )

        # model = ChatOllama(
        #     model="qwen3:8b"
        # )
        
        print("Step 3: Creating agent...")
        agent = create_react_agent(model, tools)

        print("Step 4: Sending code review request to agent...")
        print("This may take 30-60 seconds, please wait...\n")
        
        # Use asyncio.wait_for with timeout
        result = await asyncio.wait_for(
            agent.ainvoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": f"""
You must follow these steps exactly:
1. First, read the full content of the file at the path '{file_to_modify}' using the 'filesystem.read_text_file' tool.
2. Second, use the code-reviewer.detect_security_issues tool to check for security issues.
3. After that, summarize the key issues
""",
                        }
                    ]
                }
            ),
            timeout=300  # 5 minute timeout for the entire operation
        )
        
        print("\n" + "="*80)
        print("CODE REVIEW COMPLETED SUCCESSFULLY")
        print("="*80 + "\n")
        print(result["messages"][-1].content)
        
    except asyncio.TimeoutError:
        print("\nERROR: Operation timed out after 5 minutes")
        print("Possible causes:")
        print("  - Groq API is slow to respond")
        print("  - Server process crashed")
        print("  - Network connection issue")
        sys.exit(1)
        
    except Exception as e:
        print(f"\nERROR: {type(e).__name__}: {str(e)}")
        print("\nFull traceback:")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
