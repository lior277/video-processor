import os
import logging
from typing import Dict, Any
from moviepy.editor import VideoFileClip
from pymediainfo import MediaInfo

logger = logging.getLogger(__name__)


class VideoMetadataExtractor:
    def extract(self, video_path: str) -> Dict[str, Any]:
        metadata = self._initialize_metadata(video_path)

        try:
            self._extract_with_moviepy(video_path, metadata)
            self._extract_with_mediainfo(video_path, metadata)
            metadata['extraction_success'] = True
        except Exception as e:
            logger.error(f"Metadata extraction failed for {video_path}: {e}")
            metadata['extraction_success'] = False
            metadata['extraction_error'] = str(e)

        return metadata

    def _initialize_metadata(self, video_path: str) -> Dict[str, Any]:
        return {
            'filename': os.path.basename(video_path),
            'duration': 0.0,
            'resolution': 'unknown',
            'codec': 'unknown',
            'frame_rate': 0.0,
            'file_size_mb': self._get_file_size_mb(video_path),
            'extraction_success': False,
            'extraction_error': None
        }

    @staticmethod
    def _get_file_size_mb(video_path: str) -> float:
        try:
            return os.path.getsize(video_path) / (1024 * 1024)
        except OSError:
            return 0.0

    @staticmethod
    def _extract_with_moviepy(video_path: str, metadata: Dict[str, Any]) -> None:
        with VideoFileClip(video_path) as clip:
            metadata['duration'] = clip.duration
            metadata['frame_rate'] = clip.fps
            if clip.size:
                metadata['resolution'] = f"{clip.size[0]}x{clip.size[1]}"

    @staticmethod
    def _extract_with_mediainfo(video_path: str, metadata: Dict[str, Any]) -> None:
        media_info = MediaInfo.parse(video_path)
        for track in media_info.tracks:
            if track.track_type == "Video":
                metadata['codec'] = track.codec_id or track.format or 'unknown'
                break