"""Environment setup for S3-compatible EOReader sources."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


_SHORELINERX_AWS_VARIABLES = {
    "SHORELINERX_AWS_S3_ENDPOINT": "AWS_S3_ENDPOINT",
    "SHORELINERX_AWS_S3_REGION": "AWS_REGION",
    "SHORELINERX_AWS_DEFAULT_REGION": "AWS_DEFAULT_REGION",
    "SHORELINERX_AWS_ACCESS_KEY_ID": "AWS_ACCESS_KEY_ID",
    "SHORELINERX_AWS_SECRET_ACCESS_KEY": "AWS_SECRET_ACCESS_KEY",
    "SHORELINERX_AWS_SESSION_TOKEN": "AWS_SESSION_TOKEN",
    "SHORELINERX_AWS_VIRTUAL_HOSTED_STYLE": "AWS_VIRTUAL_HOSTED_STYLE",
    "SHORELINERX_AWS_VIRTUAL_HOSTING": "AWS_VIRTUAL_HOSTING",
}


def configure_environment() -> None:
    """Load ``.env`` and expose compatible ShorelinerX AWS variables.

    Standard ``AWS_*`` variables always take precedence. This preserves a
    caller's explicit shell configuration while allowing the same dotenv file
    to be shared with ShorelinerX.
    """
    load_dotenv(dotenv_path=Path.cwd() / ".env")
    for shorelinerx_name, aws_name in _SHORELINERX_AWS_VARIABLES.items():
        value = os.environ.get(shorelinerx_name)
        if value:
            os.environ.setdefault(aws_name, value)
