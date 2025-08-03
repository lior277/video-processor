import logging
import os
import sys
from pathlib import Path
from typing import Dict, Any

from pipeline.async_video_pipeline import AsyncVideoPipeline

sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

logger = logging.getLogger(__name__)


class VideoProcessingService:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.pipeline = AsyncVideoPipeline(config)

    async def run(self):
        try:
            await self.pipeline.connect()

            video_input_dir = self.config['folders']['input']
            if not Path(video_input_dir).exists():
                logger.error(f"Input directory does not exist: {video_input_dir}")
                return

            while True:

                await self.pipeline.process_directory(video_input_dir)

        finally:
            await self.pipeline.close()
