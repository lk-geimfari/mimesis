import pytest

from mimesis.enums import (
    AudioFile,
    CompressedFile,
    DocumentFile,
    Gender,
    ImageFile,
    VideoFile,
)
from mimesis.exceptions import NonEnumerableError
from mimesis.providers.binaryfile import BinaryFile


class TestBinaryFile:
    @pytest.fixture
    def binary(self):
        return BinaryFile()

    @pytest.mark.parametrize(
        "method_name, extension, signature",
        [
            ("video", VideoFile.MP4, b"ftypisom"),
            ("video", VideoFile.MOV, b"ftypqt  "),
            ("audio", AudioFile.MP3, b"ID3"),
            ("audio", AudioFile.AAC, b"\xff\xf1"),
            ("image", ImageFile.PNG, b"\x89PNG\r\n\x1a\n"),
            ("image", ImageFile.JPG, b"\xff\xd8\xff"),
            ("image", ImageFile.GIF, b"GIF8"),
            ("document", DocumentFile.DOCX, b"PK\x03\x04"),
            ("document", DocumentFile.XLSX, b"PK\x03\x04"),
            ("document", DocumentFile.PPTX, b"PK\x03\x04"),
            ("document", DocumentFile.PDF, b"%PDF-"),
            ("compressed", CompressedFile.ZIP, b"PK\x03\x04"),
            ("compressed", CompressedFile.GZIP, b"\x1f\x8b"),
        ],
    )
    def test_all_methods(self, binary, method_name, extension, signature):
        method = getattr(binary, method_name)
        with pytest.raises(TypeError):
            method(extension)

        content = method(file_type=extension)
        assert isinstance(content, bytes)
        offset = 4 if method_name == "video" else 0
        assert content.startswith(signature, offset)

    @pytest.mark.parametrize(
        "method_name, wrong_file_type",
        [
            ("video", ImageFile.PNG),
            ("video", "mp4"),
            ("video", Gender.MALE),
            ("audio", DocumentFile.PDF),
            ("audio", "mp3"),
            ("document", CompressedFile.ZIP),
            ("document", "pdf"),
            ("image", VideoFile.MP4),
            ("image", "png"),
            ("image", Gender.FEMALE),
            ("compressed", AudioFile.MP3),
            ("compressed", "zip"),
        ],
    )
    def test_invalid_file_type_raises(self, binary, method_name, wrong_file_type):
        method = getattr(binary, method_name)
        with pytest.raises(NonEnumerableError):
            method(file_type=wrong_file_type)

    @pytest.mark.parametrize(
        "method_name, signatures, offset",
        [
            ("video", (b"ftypisom", b"ftypqt  "), 4),
            ("audio", (b"ID3", b"\xff\xf1"), 0),
            ("image", (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF8"), 0),
            ("document", (b"PK\x03\x04", b"%PDF-"), 0),
            ("compressed", (b"PK\x03\x04", b"\x1f\x8b"), 0),
        ],
    )
    def test_none_selects_random_file_type(self, method_name, signatures, offset):
        b1 = BinaryFile(seed=42)
        b2 = BinaryFile(seed=42)
        content_1 = getattr(b1, method_name)(file_type=None)
        content_2 = getattr(b2, method_name)(file_type=None)
        assert isinstance(content_1, bytes)
        assert content_1 == content_2
        assert any(content_1.startswith(sig, offset) for sig in signatures)
