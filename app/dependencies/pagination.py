"""
Pagination dependency — reusable query parameters for paginated endpoints.
"""

from fastapi import Query


class PaginationParams:
    """
    Dependency that extracts pagination query parameters.

    Usage:
        async def list_items(pagination: PaginationParams = Depends()):
    """

    def __init__(
        self,
        page: int = Query(1, ge=1, description="Page number (1-indexed)"),
        per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    ) -> None:
        self.page = page
        self.per_page = per_page
        self.skip = (page - 1) * per_page
