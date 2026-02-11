import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .forms import BucketGraphSaveForm, GraphSaveForm, SlotGraphSaveForm
from .services.asset_graph_service import AssetGraphService


@require_GET
def graph_view(request):
    return render(request, "assets/graph.html")


@require_GET
def bucket_view(request):
    return render(request, "assets/bucket_graph.html")


@require_GET
def slot_view(request):
    return render(request, "assets/slot_graph.html")


@require_GET
def graph_load(request):
    data = AssetGraphService.load_graph()
    return JsonResponse(data)


@require_GET
def bucket_load(request):
    data = AssetGraphService.load_bucket_graph()
    return JsonResponse(data)


@require_GET
def slot_load(request):
    data = AssetGraphService.load_slot_graph()
    return JsonResponse(data)


@require_POST
def graph_save(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"message": "JSON形式が不正です。"}, status=400)

    form = GraphSaveForm(payload)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    AssetGraphService.save_graph(
        nodes=form.cleaned_data["nodes"],
        links=form.cleaned_data["links"],
    )

    return JsonResponse({"message": "保存しました。"})


@require_POST
def bucket_save(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"message": "JSON形式が不正です。"}, status=400)

    form = BucketGraphSaveForm(payload)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    AssetGraphService.save_bucket_graph(
        nodes=form.cleaned_data["nodes"],
        buckets=form.cleaned_data["buckets"],
        links=form.cleaned_data["links"],
    )

    return JsonResponse({"message": "保存しました。"})


@require_POST
def slot_save(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"message": "JSON形式が不正です。"}, status=400)

    form = SlotGraphSaveForm(payload)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    AssetGraphService.save_slot_graph(
        nodes=form.cleaned_data["nodes"],
        slots=form.cleaned_data["slots"],
        placements=form.cleaned_data["placements"],
    )

    return JsonResponse({"message": "保存しました。"})
