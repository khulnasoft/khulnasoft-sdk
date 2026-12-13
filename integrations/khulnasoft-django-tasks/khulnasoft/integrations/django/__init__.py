"""Django task integration for Khulnasoft Queue Service."""

from ._backend import (
    KhulnasoftQueuesBackend,
    install_khulnasoft_django_task_integration,
)
from .version import __version__

__all__ = [
    "KhulnasoftQueuesBackend",
    "__version__",
    "install_khulnasoft_django_task_integration",
]
