def test_process_video_with_mock(pipeline, tmp_path):
    fake_video = tmp_path / "mock_video.mp4"
    fake_video.write_bytes(b"fake content")  # simulate a file

    result = pipeline.process_video(str(fake_video))
    assert "filename" in result
    assert "processed_at" in result
