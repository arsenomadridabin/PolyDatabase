from django.urls import path, re_path
from . import views

app_name = 'polymer_database'

urlpatterns = [
    path('', views.PolymerListView.as_view(), name='polymer_list'),
    path('<int:pk>/', views.PolymerDetailView.as_view(), name='polymer_detail'),
    re_path(r'^doi/(?P<doi>.+)/$', views.PolymerByDOIView.as_view(), name='polymer_by_doi'),
]
