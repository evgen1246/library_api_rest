# Тут фильтры для API

import django_filters

from .models import Book


class BookFilter(django_filters.FilterSet):
    """
    Фильтры для книг:
    - ?genre=<id> - по ID жанра
    - ?genre_name=... - по названию жанра
    - ?year_min=1800 - год изданий >=
    - ?year_max=1900 - год изданий <=
    - ?available=true - только доступные
    - ?author=<id> - по ID автора
    """

    genre = django_filters.NumberFilter(field_name="genre__id")
    genre_name = django_filters.CharFilter(
        field_name="genre__name", lookup_expr="iexact"
    )
    year_min = django_filters.NumberFilter(
        field_name="publication_year", lookup_expr="gte"
    )
    year_max = django_filters.NumberFilter(
        field_name="publication_year", lookup_expr="lte"
    )
    available = django_filters.BooleanFilter(method="filter_available")
    author = django_filters.NumberFilter(field_name="authors__id")

    class Meta:
        model = Book
        fields = ["genre", "genre_name", "year_min", "year_max", "available", "author"]

    def filter_available(self, queryset, name, value):
        if value is True:
            return queryset.filter(total_copies__gt=0)
        if value is False:
            return queryset.filter(total_copies=0)
        return queryset
