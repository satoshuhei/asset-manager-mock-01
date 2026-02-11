from django.urls import path

from . import views

urlpatterns = [
    path("graph/", views.graph_view, name="asset_graph"),
    path("graph/load/", views.graph_load, name="asset_graph_load"),
    path("graph/save/", views.graph_save, name="asset_graph_save"),
    path("slot-magnet/", views.slot_magnet_view, name="asset_slot_magnet"),
    path("slot-magnet/load/", views.slot_magnet_load, name="asset_slot_magnet_load"),
    path("slot-magnet/save/", views.slot_magnet_save, name="asset_slot_magnet_save"),
]
