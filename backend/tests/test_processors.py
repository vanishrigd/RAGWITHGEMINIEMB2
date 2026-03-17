import pytest
from app.processors.text_processor import chunk_text
from app.processors.image_processor import validate_image, get_mime_type, batch_images
from app.processors.audio_processor import validate_audio
from app.processors.video_processor import validate_video, segment_video


def test_chunk_text_basic():
    text = "Hello world. " * 200
    chunks = chunk_text(text)
    assert len(chunks) >= 1
    assert all(isinstance(c, str) for c in chunks)


def test_chunk_text_long():
    text = "word " * 5000
    chunks = chunk_text(text)
    assert len(chunks) > 1


def test_validate_image_valid():
    validate_image("photo.png")
    validate_image("photo.jpg")
    validate_image("photo.jpeg")


def test_validate_image_invalid():
    with pytest.raises(ValueError):
        validate_image("photo.gif")


def test_image_mime_type():
    assert get_mime_type("img.png") == "image/png"
    assert get_mime_type("img.jpg") == "image/jpeg"


def test_batch_images_max_6():
    images = [(f"img{i}.jpg", b"data") for i in range(13)]
    batches = batch_images(images)
    assert len(batches) == 3
    assert len(batches[0]) == 6
    assert len(batches[1]) == 6
    assert len(batches[2]) == 1


def test_validate_audio_valid():
    validate_audio("audio.mp3")
    validate_audio("audio.wav")


def test_validate_audio_invalid():
    with pytest.raises(ValueError):
        validate_audio("audio.ogg")


def test_validate_video_valid():
    validate_video("clip.mp4")
    validate_video("clip.mov")


def test_validate_video_invalid():
    with pytest.raises(ValueError):
        validate_video("clip.avi")


def test_segment_video_small():
    data = b"x" * 1000
    segments = segment_video(data, "test.mp4")
    assert len(segments) == 1
    assert segments[0][0] == 0


def test_segment_video_large():
    data = b"x" * (60 * 1024 * 1024)  # 60 MB
    segments = segment_video(data, "test.mp4")
    assert len(segments) == 2
