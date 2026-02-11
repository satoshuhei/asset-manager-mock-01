from django.urls import path

from . import views

urlpatterns = [
    path("graph/", views.graph_view, name="asset_graph"),
    path("graph/load/", views.graph_load, name="asset_graph_load"),
    path("graph/save/", views.graph_save, name="asset_graph_save"),
    path("bucket/", views.bucket_view, name="asset_bucket"),
    path("bucket/load/", views.bucket_load, name="asset_bucket_load"),
    path("bucket/save/", views.bucket_save, name="asset_bucket_save"),
    path("slot/", views.slot_view, name="asset_slot"),
    path("slot/load/", views.slot_load, name="asset_slot_load"),
    path("slot/save/", views.slot_save, name="asset_slot_save"),
]
