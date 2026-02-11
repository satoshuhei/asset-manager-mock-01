import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .forms import GraphSaveForm, LegoGraphSaveForm
from .services.asset_graph_service import AssetGraphService


@require_GET
def graph_view(request):
    return render(request, "assets/graph.html")


@require_GET
def lego_view(request):
    return render(request, "assets/lego_graph.html")


@require_GET
def graph_load(request):
    data = AssetGraphService.load_graph()
    return JsonResponse(data)


@require_GET
def lego_load(request):
    data = AssetGraphService.load_lego_graph()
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
def lego_save(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"message": "JSON形式が不正です。"}, status=400)

    form = LegoGraphSaveForm(payload)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    AssetGraphService.save_lego_graph(
        nodes=form.cleaned_data["nodes"],
        slots=form.cleaned_data["slots"],
        links=form.cleaned_data["links"],
    )

    return JsonResponse({"message": "保存しました。"})
