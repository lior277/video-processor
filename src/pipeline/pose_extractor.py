import os
import json
import cv2
import logging
from typing import Optional
from ultralytics import YOLO

logger = logging.getLogger(__name__)

class PoseExtractor:
    def __init__(self, skip_interval: int = 1, model_path: str = "yolov8n-pose.pt"):
        self.skip_interval = skip_interval
        self.model = YOLO(model_path)

    def extract_poses(self, video_path: str, output_dir: str) -> Optional[str]:
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError(f"Cannot open video: {video_path}")

            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            poses = []
            frame_idx = 0

            while frame_idx < frame_count:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                success, frame = cap.read()
                if not success:
                    logger.warning(f"Failed to read frame {frame_idx} in {video_path}")
                    frame_idx += self.skip_interval
                    continue

                results = self.model(frame)
                keypoints = getattr(results[0], "keypoints", None)

                if keypoints is None or keypoints.xy is None or len(keypoints.xy) == 0:
                    logger.debug(f"No keypoints detected at frame {frame_idx} in {video_path}")
                    frame_idx += self.skip_interval
                    continue

                try:
                    keypoints_array = keypoints.xy[0].cpu().numpy()
                    keypoints_dict = {
                        f"kp_{i}": {"x": float(x), "y": float(y)}
                        for i, (x, y) in enumerate(keypoints_array)
                    }
                    poses.append({"frame": frame_idx, "keypoints": keypoints_dict})
                except Exception as kp_err:
                    logger.warning(f"Keypoint parsing failed at frame {frame_idx}: {kp_err}")

                frame_idx += self.skip_interval

            cap.release()

            pose_data = {
                "video": os.path.basename(video_path),
                "model": "yolov8n-pose",
                "poses": poses
            }

            video_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = os.path.join(output_dir, f"{video_name}_pose.json")
            self._save_pose_data(pose_data, output_path)

            logger.info(f"Pose data saved to: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Pose extraction failed for {video_path}: {e}")
            return None

    @staticmethod
    def _save_pose_data(pose_data: dict, output_path: str) -> None:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(pose_data, f, indent=2)
