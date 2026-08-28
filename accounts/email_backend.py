"""Email backends for local development."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from django.conf import settings
from django.core.mail.backends.console import EmailBackend as ConsoleEmailBackend

URL_RE = re.compile(r"https?://[^\s\"'<>]+")


class ReadableConsoleEmailBackend(ConsoleEmailBackend):
    """
    Console email backend that prints clean, full URLs before the raw MIME.

    Django's default console output is quoted-printable encoded, which soft-wraps
    long confirmation links with ``=`` and breaks copy-paste from the terminal.
    """

    def write_message(self, message):
        stream = self.stream or sys.stdout
        stream.write("\n" + "=" * 72 + "\n")
        stream.write(f"To: {', '.join(message.to)}\n")
        stream.write(f"Subject: {message.subject}\n")

        parts = [message.body or ""]
        for content, mimetype in getattr(message, "alternatives", []) or []:
            if mimetype == "text/html" and content:
                parts.append(content)

        urls = []
        for part in parts:
            for match in URL_RE.findall(part):
                url = match.rstrip(").,;]")
                if url not in urls:
                    urls.append(url)

        if urls:
            stream.write(
                "\n>>> COPY THESE LINKS (whole line — ignore soft-wrapped MIME below) <<<\n"
            )
            link_file = Path(settings.BASE_DIR) / ".last_confirm_link.txt"
            for url in urls:
                stream.write(url + "\n")
                try:
                    if "/confirm-email/" in url or "/password/reset/key/" in url:
                        link_file.write_text(url + "\n", encoding="utf-8")
                        stream.write(f"(also saved to {link_file})\n")
                except Exception:
                    pass

        stream.write("=" * 72 + "\n\n")
        super().write_message(message)
