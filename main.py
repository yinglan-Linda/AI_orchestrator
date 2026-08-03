from pathlib import Path
from dotenv import load_dotenv
# load environment variables from .env file first
load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from orchestrator.orchestrator import Orchestrator
import logging
from datetime import datetime
 
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename=f'orchestrator_{datetime.now().strftime("%Y%m%d")}.log',
    filemode='a'
)

def main():
    """Entry point for the AI Orchestrator."""
    orchestrator = Orchestrator()
    orchestrator.run()

if __name__ == "__main__":
    main()