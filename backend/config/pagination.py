"""How every long list is cut into pages. DRF calls it for each list view that names it."""

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class StandardPagination(PageNumberPagination):
    """?page=2 picks the page, ?size=5 its length (at most 50). A page that is not there is 404."""

    page_size = 20
    page_size_query_param = "size"
    max_page_size = 50

    def get_paginated_response(self, data):
        return Response(
            {
                "count": self.page.paginator.count,
                "page": self.page.number,
                "pages": self.page.paginator.num_pages,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )

    def get_paginated_response_schema(self, schema):
        found = super().get_paginated_response_schema(schema)
        found["properties"] |= {"page": {"type": "integer"}, "pages": {"type": "integer"}}
        return found


class AuditPagination(StandardPagination):
    page_size = 50
