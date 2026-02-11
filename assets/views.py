import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .forms import GraphSaveForm, SlotMagnetSaveForm
from .services.asset_graph_service import AssetGraphService


@require_GET
def graph_view(request):
    return render(request, "assets/graph.html")


@require_GET
def graph_load(request):
    data = AssetGraphService.load_graph()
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


@require_GET
def slot_magnet_view(request):
    return render(request, "assets/slot_magnet.html")


@require_GET
def slot_magnet_load(request):
    data = AssetGraphService.load_slot_magnet()
    return JsonResponse(data)


@require_POST
def slot_magnet_save(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"message": "JSON形式が不正です。"}, status=400)

    user = request.user if getattr(request.user, "is_authenticated", False) else None
    form = SlotMagnetSaveForm(payload, user=user)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    AssetGraphService.save_slot_magnet(slots=form.cleaned_data["slots"])

    return JsonResponse({"message": "保存しました。"})
