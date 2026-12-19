"""job-dedup: find duplicate job postings across CSV exports."""
from .core import normalize, dedupe, read_rows

__all__ = ["normalize", "dedupe", "read_rows"]
