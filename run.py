import sys
import os
import asyncio
import logging

sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from common.logging_config import setup_logging
setup_logging()

logger = logging.getLogger(__name__)

from pipeline_runner import load_config_and_run

if __name__ == "__main__":
    asyncio.run(load_config_and_run())
