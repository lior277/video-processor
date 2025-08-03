import pytest
import tempfile
import shutil
from pipeline.async_video_pipeline import VideoPipeline
import yaml

@pytest.fixture(scope="session")
def config():
    with open("config.yaml") as f:
        return yaml.safe_load(f)

@pytest.fixture
def temp_video_dirs(config):
    temp_to_process = tempfile.mkdtemp()
    temp_processed = tempfile.mkdtemp()
    temp_pose = tempfile.mkdtemp()

    config["folders"]["to_be_processed"] = temp_to_process
    config["folders"]["processed"] = temp_processed
    config["folders"]["pose_data"] = temp_pose

    yield config

    shutil.rmtree(temp_to_process)
    shutil.rmtree(temp_processed)
    shutil.rmtree(temp_pose)

@pytest.fixture
def pipeline(temp_video_dirs):
    return VideoPipeline(temp_video_dirs)
