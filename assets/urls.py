from django.urls import path

from . import views

urlpatterns = [
    path("graph/", views.graph_view, name="asset_graph"),
    path("graph/load/", views.graph_load, name="asset_graph_load"),
    path("graph/save/", views.graph_save, name="asset_graph_save"),
    path("lego/", views.lego_view, name="asset_lego"),
    path("lego/load/", views.lego_load, name="asset_lego_load"),
    path("lego/save/", views.lego_save, name="asset_lego_save"),
]
