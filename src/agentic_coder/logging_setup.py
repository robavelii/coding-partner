import logging
import os
from typing import Optional

try:
	from rich.logging import RichHandler  # type: ignore
	_RICH_AVAILABLE = True
except Exception:
	_RICH_AVAILABLE = False


def setup_logging(level: Optional[str] = None) -> None:
	log_level = (level or os.getenv("AGENTIC_CODER_LOG", "INFO")).upper()
	numeric_level = getattr(logging, log_level, logging.INFO)
	handlers = []
	if _RICH_AVAILABLE:
		handlers.append(RichHandler(rich_tracebacks=True, markup=True, show_time=True, show_level=True))
	else:
		handlers.append(logging.StreamHandler())
	logging.basicConfig(
		level=numeric_level,
		format="%(asctime)s %(levelname)s %(name)s - %(message)s",
		handlers=handlers,
	)
