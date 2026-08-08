"""
Pagination utilities — helper functions for computing page metadata.
"""

import math


def compute_pagination_meta(total: int, page: int, per_page: int) -> dict:
    """Compute pagination metadata from total count and page params."""
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": math.ceil(total / per_page) if total > 0 else 0,
    }
