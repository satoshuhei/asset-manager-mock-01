from django.urls import path

from . import views

urlpatterns = [
    path("graph/", views.graph_view, name="asset_graph"),
    path("graph/load/", views.graph_load, name="asset_graph_load"),
    path("graph/save/", views.graph_save, name="asset_graph_save"),
    path(
        "configurations/<int:configuration_id>/edit/",
        views.configuration_edit_view,
        name="configuration_edit",
    ),
    path(
        "api/configurations/<int:configuration_id>/edit/",
        views.configuration_edit_load,
        name="configuration_edit_load",
    ),
    path(
        "api/configurations/<int:configuration_id>/save/",
        views.configuration_edit_save,
        name="configuration_edit_save",
    ),
]
