# Video Processing Pipeline

A robust, modular video processing pipeline that monitors directories for new videos, extracts metadata, checks for corruption, and stores results in PostgreSQL. Built following SOLID, DRY, and KISS principles.

## Features

- **Automatic video monitoring** - Continuously scans directories for new videos
- **Metadata extraction** - Extracts duration, resolution, codec, frame rate, and file size
- **Corruption detection** - Validates video integrity using multiple methods
- **Pose extraction** - Placeholder for YOLOv11n pose detection (ready for integration)
- **PostgreSQL storage** - Stores all processing results with conflict resolution
- **Automatic file organization** - Moves processed videos to designated folders
- **Comprehensive logging** - Detailed logs for debugging and monitoring
- **Clean architecture** - Modular design following SOLID principles
- **Unit tests** - Test suite for pipeline components

## Architecture

The pipeline follows clean architecture principles with clear separation of concerns:

```
video_processor/
├── venv/                       # Virtual environment
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── config.yaml         # Configuration file
│   ├── db/
│   │   ├── __init__.py
│   │   ├── database_util.py    # Database utilities
│   │   └── schema.sql.py       # Database schema
│   └── pipeline/
│       ├── __init__.py
│       ├── pose_extractor.py           # Pose extraction module
│       ├── video_corruption_checker.py # Corruption checking module
│       ├── video_metadata_extractor.py # Metadata extraction module
│       └── video_pipeline.py           # Main pipeline orchestrator
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Test configuration
│   └── test_pipeline.py        # Pipeline tests
├── main.py                     # Entry point
├── README.md                   # This file
└── requirements.txt            # Python dependencies
```

### Design Principles

1. **SOLID Principles**
   - **Single Responsibility**: Each class has one clear purpose
   - **Open/Closed**: Classes are open for extension, closed for modification
   - **Liskov Substitution**: Components are interchangeable
   - **Interface Segregation**: Focused, specific interfaces
   - **Dependency Inversion**: Depends on abstractions, not concrete implementations

2. **DRY (Don't Repeat Yourself)**
   - Shared configuration management
   - Reusable components
   - No code duplication

3. **KISS (Keep It Simple, Stupid)**
   - Clear, readable code
   - Simple method signatures
   - Intuitive class names

## Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- FFmpeg installed and in PATH
- Windows OS (configured for Windows paths)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd video_processor
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg

Download from https://ffmpeg.org/download.html and add to system PATH.

### 5. Setup PostgreSQL

1. Install PostgreSQL from https://www.postgresql.org/download/
2. Create the database:

```sql
CREATE DATABASE video_processing;
```

3. Update `src/config/config.yaml` with your database credentials

### 6. Configure the Pipeline

Edit `src/config/config.yaml` to match your setup:

```yaml
database:
  host: localhost
  port: 5432
  database: video_processing
  user: postgres
  password: postpass  # Change this!

folders:
  to_be_processed: C:\video_files\to_be_processed
  processed: C:\video_files\processed
  pose_data: C:\video_files\processed\pose_data

scan_interval_sec: 60
```

## Usage

### Running the Pipeline

There are several ways to run the pipeline from the project root directory:

#### Option 1: Direct Python execution (Recommended)
```bash
cd C:\Users\User\PycharmProjects\video_processor
python src/main.py
```

#### Option 2: Run as Python module
```bash
cd C:\Users\User\PycharmProjects\video_processor
python -m src.main
```

#### Option 3: Create a runner script
Create a file `run.py` in the project root:

```python
#!/usr/bin/env python
"""Runner script for video processor."""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main import main

if __name__ == "__main__":
    main()
```

Then run:
```bash
python run.py
```

The pipeline will:
1. Create necessary directories if they don't exist
2. Create the database table if needed
3. Start monitoring the `to_be_processed` folder
4. Process any videos found
5. Continue scanning every 60 seconds

### Processing Flow

For each video file found:

1. **Extract Metadata** - Duration, resolution, codec, frame rate, file size
2. **Check Corruption** - Validate using OpenCV and MoviePy
3. **Extract Poses** - If video is valid (currently simulated)
4. **Save to Database** - Store all results with timestamps
## Running Tests

Run the test suite to verify the installation:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_pipeline.py::test_metadata_extraction
```

## Extending the Pipeline

### Adding Real YOLOv11n Pose Detection

Replace the placeholder in `pose_extractor.py`:

```python
# Install additional dependencies
pip install ultralytics

# Update the _simulate_pose_extraction method with:
from ultralytics import YOLO

def _extract_real_poses(self, video_path: str) -> dict:
    model = YOLO('yolov11n-pose.pt')
    results = model(video_path)
    # Process results...
```

### Adding New Processing Steps

1. Create a new module in `src/pipeline/`
2. Follow Single Responsibility Principle
3. Add to `VideoPipeline` in `video_pipeline.py`
4. Update tests in `tests/`

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError**
   - Ensure you're running from the project root directory
   - Verify all `__init__.py` files exist in each directory
   - Use the correct run command (see Usage section)

2. **Database Connection Failed**
   - Check PostgreSQL is running
   - Verify credentials in `src/config/config.yaml`
   - Ensure database exists

2. **FFmpeg Not Found**
   - Install FFmpeg and add to PATH
   - Restart terminal after PATH update

3. **Module Import Errors**
   - Activate virtual environment: `venv\Scripts\activate`
   - Reinstall requirements: `pip install -r requirements.txt`
   - Ensure project structure matches the Architecture section

4. **Config File Not Found**
   - Verify `config.yaml` exists in `src/config/`
   - Check file path in error message

5. **Permission Denied**
   - Check folder permissions
   - Run as administrator if needed

## Logging

Logs are written to:
- Console output (INFO level)
- `video_pipeline.log` file (detailed)

## Performance Considerations

- Videos are processed sequentially
- Large videos may take time to analyze
- Database uses UPSERT to handle duplicates
- Adjust `scan_interval_sec` based on your needs

## License

[Your License Here]

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes following SOLID principles
4. Add tests for new functionality
5. Submit a pull request