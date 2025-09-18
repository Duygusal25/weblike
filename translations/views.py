from django.shortcuts import render, redirect, get_object_or_404 
from rest_framework import viewsets
from .models import Project, Translation
from .serializers import ProjectSerializer, TranslationSerializer
from collections import defaultdict
from rest_framework.response import Response
from rest_framework.decorators import api_view


@api_view(["GET"])
def translate_api(request):
    source_text = request.query_params.get("text")
    source_lang = request.query_params.get("source_lang", "tr")
    target_lang = request.query_params.get("target_lang", "en")

    if not source_text:
        return Response({"error": "text parametresi gerekli"}, status=400)

    try:
        translation = Translation.objects.get(
            source_text=source_text,
            source_lang=source_lang,
            target_lang=target_lang
        )
        return Response({
            "source_text": translation.source_text,
            "translated_text": translation.translated_text,
            "source_lang": translation.source_lang,
            "target_lang": translation.target_lang,
            "project": translation.project.id
        })
    except Translation.DoesNotExist:
        return Response({"error": "Kelime bulunamadı"}, status=404)

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

class TranslationViewSet(viewsets.ModelViewSet):
    queryset = Translation.objects.all()
    serializer_class = TranslationSerializer


def project_list(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")
        Project.objects.create(name=name, description=description)
        return redirect("project_list")

    projects = Project.objects.all()
    return render(request, "project_list.html", {"projects": projects})


# Proje detay sayfası (çeviriler listesi)
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    translations = Translation.objects.filter(project=project).order_by("target_lang", "source_text")

    grouped = defaultdict(list)
    for t in translations:
        grouped[t.target_lang].append(t)

    groups = [{"code": lang, "items": items} for lang, items in grouped.items()]
    groups.sort(key=lambda g: (g["code"] or "").lower())

    context = {
        "project": project,
        "groups": groups,
        "has_translations": translations.exists(),
    }
    return render(request, "grouped_list.html", context)

# Yeni çeviri ekleme
def add_translation(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if request.method == "POST":
        source_lang = request.POST.get("source_lang")
        target_lang = request.POST.get("target_lang")
        source_text = request.POST.get("source_text")
        translated_text = request.POST.get("translated_text")

        Translation.objects.create(
            project=project,
            source_lang=source_lang,
            target_lang=target_lang,
            source_text=source_text,
            translated_text=translated_text
        )
        return redirect("project_detail", project_id=project.id)

    return render(request, "add_translation.html", {"project": project})    

# Çeviri silme
def delete_translation(request, project_id, translation_id):
    project = get_object_or_404(Project, id=project_id)
    translation = get_object_or_404(Translation, id=translation_id, project=project)
    translation.delete()
    return redirect("project_detail", project_id=project.id)


# Çeviri düzenleme
def edit_translation(request, project_id, translation_id):
    project = get_object_or_404(Project, id=project_id)
    translation = get_object_or_404(Translation, id=translation_id, project=project)

    if request.method == "POST":
        translation.source_lang = request.POST.get("source_lang")
        translation.target_lang = request.POST.get("target_lang")
        translation.source_text = request.POST.get("source_text")
        translation.translated_text = request.POST.get("translated_text")
        translation.save()
        return redirect("project_detail", project_id=project.id)

    return render(request, "edit_translation.html", {
        "project": project,
        "translation": translation
    })


def translation_list(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    # Bu projeye ait tüm çeviriler
    translations = Translation.objects.filter(project=project).order_by("target_lang", "source_text")

    # Dillere göre grupla (ör: "tr": [t1, t2], "en": [t3, t4] ...)
    grouped = defaultdict(list)
    for t in translations:
        grouped[t.target_lang].append(t)

    # Şablonda rahat kullanmak için listeye dönüştürelim
    groups = [{"code": lang, "items": items} for lang, items in grouped.items()]
    # (İsteğe bağlı) alfabetik sırala
    groups.sort(key=lambda g: (g["code"] or "").lower())

    context = {
        "project": project,
        "groups": groups,               # dillere göre gruplar
        "has_translations": translations.exists(),  # tamamen boş mu?
    }
    return render(request, "translations/grouped_list.html", context)