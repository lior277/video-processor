import asyncio
from typing import Dict, List, Any, Optional
from pathlib import Path
import os
import zipfile
import time
import logging

from db.async_database_manager import AsyncDatabaseManager
from pipeline.pose_extractor import PoseExtractor
from pipeline.video_corruption_checker import VideoCorruptionChecker
from pipeline.video_metadata_extractor import VideoMetadataExtractor

logger = logging.getLogger(__name__)

class AsyncVideoPipeline:
    def __init__(self, config: Dict[str, Any]):
        self.config = config

        db_config = self.config.get("database", {})
        self.db_manager = AsyncDatabaseManager(db_config)
        self.metadata_extractor = VideoMetadataExtractor()
        self.corruption_checker = VideoCorruptionChecker()

        pose_cfg = config.get('pose_extractor', {})
        self.pose_extractor = PoseExtractor(
            skip_interval=pose_cfg.get('skip_interval', 10),
            model_path=pose_cfg.get('model_path', 'yolov8n-pose.pt')
        )

        self._ensure_directories()

    def _ensure_directories(self) -> None:
        for folder_path in self.config['folders'].values():
            Path(folder_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"Ensured directory: {folder_path}")

    async def connect(self):
        await self.db_manager.connect()

    def _find_video_files(self, directory: str) -> List[str]:
        seen = set()
        video_files = []
        for ext in self.config['supported_extensions']:
            for pattern in [f"*{ext}", f"*{ext.upper()}"]:
                for path in Path(directory).glob(pattern):
                    path_str = str(path.resolve())
                    if path_str not in seen and path.is_file():
                        seen.add(path_str)
                        video_files.append(path_str)
        return video_files

    async def process_directory(self, directory: str) -> None:
        video_files = await asyncio.to_thread(self._find_video_files, directory)

        if not video_files:
            logger.info("No video files found to process")
            return

        logger.info(f"Found {len(video_files)} video(s) to process")

        await asyncio.gather(*(self.process_video(video) for video in video_files))

        if self.config.get("archival", {}).get("enabled", False):
            await self.archive_old_files(self.config["archival"].get("days_old", 7))

        logger.info("finished processing directory")

    async def process_video(self, video_path: str) -> None:
        logger.info(f"Processing video: {video_path}")

        metadata = await self.extract_metadata(video_path)
        corruption_result = await self.check_corruption(video_path)

        pose_file_path = None
        if not corruption_result['is_corrupted']:
            pose_file_path = await asyncio.to_thread(
                self.pose_extractor.extract_poses,
                video_path,
                self.config['folders']['pose_data']
            )

        video_data = {
            **metadata,
            'is_corrupted': corruption_result['is_corrupted'],
            'pose_file_path': pose_file_path
        }

        saved_filename = await self.save_results(video_data)
        if saved_filename:
            await asyncio.to_thread(self._move_processed_video, video_path)
            logger.info(f"Successfully processed: {metadata['filename']}")
        else:
            logger.error(f"Failed to save results for: {metadata['filename']}")

    async def extract_metadata(self, video_path: str) -> Dict[str, Any]:
        logger.info(f"Extracting metadata for: {video_path}")
        return await asyncio.to_thread(self.metadata_extractor.extract, video_path)

    async def check_corruption(self, video_path: str) -> Dict[str, Any]:
        logger.info(f"Checking for corruption: {video_path}")
        return await asyncio.to_thread(self.corruption_checker.check, video_path)

    async def save_results(self, video_data: Dict[str, Any]) -> Optional[str]:
        logger.info(f"Saving results for: {video_data.get('filename')}")
        return await self.db_manager.save_video_result(video_data)

    def _move_processed_video(self, video_path: str) -> None:
        filename = os.path.basename(video_path)
        destination = os.path.join(self.config['folders']['processed'], filename)
        try:
            os.replace(video_path, destination)
            logger.info(f"Moved video to: {destination}")
        except Exception as e:
            logger.error(f"Failed to move video: {e}")

    async def get_stats(self) -> Dict[str, int]:
        return await self.db_manager.get_processing_stats()

    async def close(self) -> None:
        await self.db_manager.close()
        logger.info("Pipeline closed")

    async def archive_old_files(self, days_old: int = 7) -> None:
        cutoff = time.time() - (days_old * 86400)
        archive_dir = os.path.join(self.config['folders']['processed'], 'archive')
        await asyncio.to_thread(Path(archive_dir).mkdir, exist_ok=True)

        for subdir in ['processed', 'pose_data']:
            target_folder = self.config['folders'].get(subdir)
            if not target_folder:
                continue

            for file_path in Path(target_folder).glob("*"):
                if file_path.is_file() and file_path.stat().st_mtime < cutoff:
                    zip_path = os.path.join(archive_dir, f"{file_path.stem}.zip")
                    try:
                        await asyncio.to_thread(AsyncVideoPipeline._archive_and_delete, file_path, zip_path)
                        logger.info(f"Archived and deleted: {file_path}")
                    except Exception as e:
                        logger.error(f"Failed to archive {file_path}: {e}")

    @staticmethod
    def _archive_and_delete(file_path: Path, zip_path: str) -> None:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(file_path, arcname=file_path.name)
        file_path.unlink()
