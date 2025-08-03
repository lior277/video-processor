import asyncio
import os
import logging
import yaml

from pipeline.video_processing_service import VideoProcessingService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_config() -> dict:
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # Try ./config/config.yaml
    config_path = os.path.join(current_dir, "config", "config.yaml")
    if not os.path.exists(config_path):
        # Fallback: ../config.yaml
        fallback_path = os.path.join(os.path.dirname(current_dir), "config.yaml")
        if os.path.exists(fallback_path):
            logger.warning(f"Using fallback config path: {fallback_path}")
            config_path = fallback_path
        else:
            raise FileNotFoundError("Configuration file not found in either path.")

    with open(config_path, "r") as f:
        return yaml.safe_load(f)


async def main():
    config = load_config()
    service = VideoProcessingService(config)
    await service.run()


if __name__ == "__main__":
    asyncio.run(main())
