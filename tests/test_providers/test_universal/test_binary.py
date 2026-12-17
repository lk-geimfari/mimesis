import pytest

from mimesis.enums import (
    AudioFile,
    CompressedFile,
    DocumentFile,
    ImageFile,
    VideoFile,
)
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
