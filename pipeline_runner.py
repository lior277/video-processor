import os
import logging
import yaml

from pipeline.video_processing_service import VideoProcessingService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_config() -> dict:
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # Adjusted path to look in ./src/config/
    config_path = os.path.join(current_dir, "src", "config", "config.yaml")

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found at {config_path}")

    with open(config_path, "r") as f:
        return yaml.safe_load(f)


async def load_config_and_run():
    config = load_config()
    service = VideoProcessingService(config)
    await service.run()
