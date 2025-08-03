import asyncio
import asyncpg
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AsyncDatabaseManager:
    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config  # store config in the instance
        self.max_connections = self.db_config.get("max_connections", 10)
        max_concurrent_queries = self.db_config.get("max_concurrent_queries", 3)
        self.semaphore = asyncio.Semaphore(max_concurrent_queries)
        self.pool = None

    async def connect(self) -> None:
        self.pool = await asyncpg.create_pool(
            user=self.db_config['user'],
            password=self.db_config['password'],
            database=self.db_config['database'],
            host=self.db_config['host'],
            port=self.db_config['port'],
            min_size=1,
            max_size=self.max_connections
        )
        await self._ensure_table_exists()
        logger.info("Database pool initialized")

    async def _ensure_table_exists(self) -> None:
        create_table_query = """
        CREATE TABLE IF NOT EXISTS video_processing_results (
            video_filename TEXT PRIMARY KEY,
            duration_seconds FLOAT,
            resolution TEXT,
            codec TEXT,
            frame_rate FLOAT,
            file_size_mb FLOAT,
            corrupted BOOLEAN,
            pose_file_path TEXT,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                await conn.execute(create_table_query)

    async def save_video_result(self, video_data: Dict[str, Any]) -> Optional[str]:
        insert_query = """
        INSERT INTO video_processing_results 
        (video_filename, duration_seconds, resolution, codec, frame_rate, 
         file_size_mb, corrupted, pose_file_path, processed_at)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
        ON CONFLICT (video_filename) DO UPDATE SET
            duration_seconds = EXCLUDED.duration_seconds,
            resolution = EXCLUDED.resolution,
            codec = EXCLUDED.codec,
            frame_rate = EXCLUDED.frame_rate,
            file_size_mb = EXCLUDED.file_size_mb,
            corrupted = EXCLUDED.corrupted,
            pose_file_path = EXCLUDED.pose_file_path,
            processed_at = EXCLUDED.processed_at
        RETURNING video_filename;
        """
        async with self.semaphore:
            try:
                async with self.pool.acquire() as conn:
                    return await conn.fetchval(
                        insert_query,
                        video_data.get('filename'),
                        video_data.get('duration', 0.0),
                        video_data.get('resolution', 'unknown'),
                        video_data.get('codec', 'unknown'),
                        video_data.get('frame_rate', 0.0),
                        video_data.get('file_size_mb', 0.0),
                        video_data.get('is_corrupted', False),
                        video_data.get('pose_file_path'),
                        datetime.now()
                    )
            except Exception as e:
                logger.error(f"Failed to save video result: {e}")
                return None

    async def get_processing_stats(self) -> Dict[str, int]:
        query = """
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN corrupted = false THEN 1 END) as valid,
            COUNT(CASE WHEN corrupted = true THEN 1 END) as corrupted
        FROM video_processing_results;
        """
        async with self.semaphore:
            try:
                async with self.pool.acquire() as conn:
                    row = await conn.fetchrow(query)
                    return {
                        'total': row['total'] or 0,
                        'valid': row['valid'] or 0,
                        'corrupted': row['corrupted'] or 0
                    }
            except Exception as e:
                logger.error(f"Failed to get stats: {e}")
                return {'total': 0, 'valid': 0, 'corrupted': 0}

    async def close(self) -> None:
        if self.pool:
            await self.pool.close()
            logger.info("Database pool closed")
