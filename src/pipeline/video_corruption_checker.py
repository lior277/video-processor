import cv2
import logging
from typing import Dict, Any
from moviepy.editor import VideoFileClip

logger = logging.getLogger(__name__)


class VideoCorruptionChecker:

    def check(self, video_path: str) -> Dict[str, Any]:
        result = {
            'is_corrupted': True,
            'corruption_check_success': False,
            'corruption_details': []
        }

        try:
            # Perform multiple corruption checks
            if not self._check_with_opencv(video_path, result['corruption_details']):
                return result

            if not self._check_with_moviepy(video_path, result['corruption_details']):
                return result

            # All checks passed
            result['is_corrupted'] = False
            result['corruption_check_success'] = True
            result['corruption_details'].append("All checks passed")

        except Exception as e:
            logger.error(f"Corruption check failed for {video_path}: {e}")
            result['corruption_details'].append(f"Check failed: {str(e)}")

        return result

    @staticmethod
    def _check_with_opencv(video_path: str, details: list) -> bool:
        cap = None
        try:
            cap = cv2.VideoCapture(video_path)

            if not cap.isOpened():
                details.append("OpenCV failed to open video")
                return False

            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if frame_count <= 0:
                details.append("Zero frames detected")
                return False

            # Try to read first frame
            ret, _ = cap.read()
            if not ret:
                details.append("Cannot read first frame")
                return False

            return True

        finally:
            if cap is not None:
                cap.release()

    @staticmethod
    def _check_with_moviepy(video_path: str, details: list) -> bool:
        try:
            with VideoFileClip(video_path) as clip:
                if clip.duration <= 0:
                    details.append("MoviePy reports invalid duration")
                    return False
            return True
        except Exception as e:
            details.append(f"MoviePy check failed: {str(e)}")
            return False