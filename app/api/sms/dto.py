"""
DTO objects for SMS endpoint
"""
from typing import List

from pydantic import BaseModel, validator


class SmsRequestDto(BaseModel):
    """
    SMS Request Payload DTO
    """

    sender: str | None
    recipient: str
    message: str

    @validator("message")
    def message_must_be_valid(cls, m: str):  # pylint: disable=no-self-argument
        """
        Validates message
        """
        if len(m) == 0:
            raise ValueError("must not be empty")
        return m


class SmsResponseDto(BaseModel):
    """
    SMS Response DTO
    """

    message: str


class BulkSmsRequestDto(BaseModel):
    """
    SMS Request Payload DTO
    """

    recipients: List[str]
    message: str

    @validator("message")
    def message_must_be_valid(cls, m: str):  # pylint: disable=no-self-argument
        """
        Validates message
        """
        if len(m) == 0:
            raise ValueError("must not be empty")
        return m
