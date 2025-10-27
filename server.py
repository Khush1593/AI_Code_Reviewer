# code_reviewer_server.py
from mcp.server.fastmcp import FastMCP
import os
import logging
import sys

# Setup logging to BOTH stderr and file
log_file = os.path.join(os.path.dirname(__file__), "server_execution.log")

# Create file handler
file_handler = logging.FileHandler(log_file, mode='a')
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
))

# Create stderr handler  
stderr_handler = logging.StreamHandler(sys.stderr)
stderr_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
))
# Fix encoding for Windows
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Configure root logger
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
logger.addHandler(file_handler)
logger.addHandler(stderr_handler)

logging.info("="*80)
logging.info("Server started - ready to process requests")
logging.info("="*80)

server = FastMCP("code-reviewer")

@server.tool()
def list_files(directory: str = ".", extension: str = "py") -> dict:
    """List Python files in a directory recursively."""
    logging.info(f"list_files tool CALLED with directory={directory}, extension={extension}")
    file_list = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(f".{extension}"):
                file_list.append(os.path.join(root, file))
    logging.info(f"Found {len(file_list)} files")
    return {"files": file_list}

@server.tool()
def read_file(path: str) -> dict:
    """Read a file's content."""
    logging.info(f"read_file tool CALLED with path={path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        logging.info(f"Successfully read file, content length: {len(content)} characters")
        return {"content": content}
    except Exception as e:
        logging.error(f"Error reading file: {str(e)}")
        return {"error": str(e)}

@server.tool()
def analyze_code_ai(code: str) -> dict:
    """
    Return plain text. The LLM using this tool should analyze performance, security,
    and suggest improvements. Example prompt guidance:
    
    - Identify inefficient loops or repeated operations
    - Look for insecure patterns like eval(), subprocess without sanitization
    - Suggest Pythonic improvements
    - Suggest performance refactors
    """
    logging.info("analyze_code_ai tool CALLED")
    logging.debug(f"Input code length: {len(code)} characters")
    return {
        "analysis_request": (
            "Please analyze the following Python code for performance and security issues. "
            "Give suggestions like a code reviewer:\n\n" + code
        )
    }

@server.tool()
def detect_security_issues(code: str) -> dict:
    """Detect security vulnerabilities using bandit."""
    import subprocess
    import tempfile
    import os
    import time
    import shutil
    
    temp_code_file = None
    temp_output_file = None
    
    try:
        logging.info("detect_security_issues tool CALLED")
        logging.debug(f"Input code length: {len(code)} characters")
        
        # Check if bandit exists
        bandit_path = shutil.which("bandit")
        if not bandit_path:
            logging.error("Bandit not found in PATH")
            return {"error": "Bandit not installed"}
        
        # Create temporary files
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            temp_code_file = f.name
        
        temp_output_file = temp_code_file.replace('.py', '_output.json')
        
        logging.info(f"Running bandit on {temp_code_file}...")
        start_time = time.time()
        
        # Run bandit with output redirected to file
        with open(temp_output_file, 'w') as outf:
            process = subprocess.Popen(
                [bandit_path, temp_code_file, "-f", "json"],
                stdout=outf,
                stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL
            )
            
            try:
                _, stderr = process.communicate(timeout=15)
                elapsed = time.time() - start_time
                logging.info(f"Bandit completed in {elapsed:.2f}s (return code: {process.returncode})")
                
                if stderr:
                    logging.debug(f"Bandit stderr: {stderr}")
            
            except subprocess.TimeoutExpired:
                process.kill()
                logging.error("Bandit timed out after 15 seconds")
                return {"error": "Bandit analysis timed out"}
        
        # Read output
        if os.path.exists(temp_output_file):
            with open(temp_output_file, 'r') as f:
                result = f.read()
            logging.debug(f"Security report generated ({len(result)} bytes)")
            return {"security_report": result}
        else:
            return {"error": "Bandit failed to generate output"}
    
    except Exception as e:
        logging.error(f"Error in detect_security_issues: {e}", exc_info=True)
        return {"error": str(e)}
    
    finally:
        # Cleanup
        for fpath in [temp_code_file, temp_output_file]:
            if fpath and os.path.exists(fpath):
                try:
                    os.remove(fpath)
                except:
                    pass

if __name__ == "__main__":
    server.run(transport="stdio")