import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .forms import ConfigurationSaveForm, GraphSaveForm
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
def configuration_edit_view(request, configuration_id):
    initial_data = AssetGraphService.load_configuration_edit(configuration_id)
    return render(
        request,
        "assets/configuration_edit.html",
        {"initial_data": initial_data},
    )


@require_GET
def configuration_edit_load(request, configuration_id):
    data = AssetGraphService.load_configuration_edit(configuration_id)
    return JsonResponse(data)


@require_POST
def configuration_edit_save(request, configuration_id):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"message": "JSON形式が不正です。"}, status=400)

    user = request.user if getattr(request.user, "is_authenticated", False) else None
    form = ConfigurationSaveForm(payload, user=user)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)

    AssetGraphService.save_configuration_edit(
        configuration_id=configuration_id, slots=form.cleaned_data["slots"]
    )

    return JsonResponse({"message": "保存しました。"})
