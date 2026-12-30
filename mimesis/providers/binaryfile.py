"""Binary data provider."""

import typing as t

from mimesis.constants import DATADIR
from mimesis.enums import (
    AudioFile,
    CompressedFile,
    DocumentFile,
    ImageFile,
    VideoFile,
)
from mimesis.providers.base import BaseProvider


__all__ = ["BinaryFile"]


class BinaryFile(BaseProvider):
    """Class for generating binary data."""

    def __init__(self, *args: t.Any, **kwargs: t.Any) -> None:
        """Initialize attributes.

        :param locale: Current locale.
        :param seed: Seed.
        """
        super().__init__(*args, **kwargs)

    class Meta:
        name = "binaryfile"

    def _read_file(
        self,
        *,
        file_type: AudioFile
        | CompressedFile
        | DocumentFile
        | ImageFile
        | VideoFile
        | None,
        enum: type[AudioFile | CompressedFile | DocumentFile | ImageFile | VideoFile],
    ) -> bytes:
        ext = self.validate_enum(file_type, enum)
        file_path = DATADIR / "bin" / f"sample.{ext}"

        with file_path.open("rb") as file:
            return file.read()

    def video(self, *, file_type: VideoFile | None = VideoFile.MP4) -> bytes:
        """Generates a video file of the given format and returns it as bytes.

        .. note:: This method accepts keyword-only arguments.

        :param file_type: File extension.
        :return: File as a sequence of bytes.
        :raises NonEnumerableError: If ``file_type`` is not a valid
            :class:`~mimesis.enums.VideoFile`.
        """
        return self._read_file(file_type=file_type, enum=VideoFile)

    def audio(self, *, file_type: AudioFile | None = AudioFile.MP3) -> bytes:
        """Generates an audio file of the given format and returns it as bytes.

        .. note:: This method accepts keyword-only arguments.

        :param file_type: File extension.
        :return: File as a sequence of bytes.
        :raises NonEnumerableError: If ``file_type`` is not a valid
            :class:`~mimesis.enums.AudioFile`.
        """
        return self._read_file(file_type=file_type, enum=AudioFile)

    def document(self, *, file_type: DocumentFile | None = DocumentFile.PDF) -> bytes:
        """Generates a document of the given format and returns it as bytes.

        .. note:: This method accepts keyword-only arguments.

        :param file_type: File extension.
        :return: File as a sequence of bytes.
        :raises NonEnumerableError: If ``file_type`` is not a valid
            :class:`~mimesis.enums.DocumentFile`.
        """
        return self._read_file(file_type=file_type, enum=DocumentFile)

    def image(self, *, file_type: ImageFile | None = ImageFile.PNG) -> bytes:
        """Generates an image of the given format and returns it as bytes.

        .. note:: This method accepts keyword-only arguments.

        :param file_type: File extension.
        :return: File as a sequence of bytes.
        :raises NonEnumerableError: If ``file_type`` is not a valid
            :class:`~mimesis.enums.ImageFile`.
        """
        return self._read_file(file_type=file_type, enum=ImageFile)

    def compressed(
        self, *, file_type: CompressedFile | None = CompressedFile.ZIP
    ) -> bytes:
        """Generates a compressed file of the given format and returns it as bytes.

        .. note:: This method accepts keyword-only arguments.

        :param file_type: File extension.
        :return: File as a sequence of bytes.
        :raises NonEnumerableError: If ``file_type`` is not a valid
            :class:`~mimesis.enums.CompressedFile`.
        """
        return self._read_file(file_type=file_type, enum=CompressedFile)
