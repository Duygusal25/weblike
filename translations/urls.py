from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, TranslationViewSet, project_list, project_detail, add_translation, delete_translation, edit_translation, translate_api

router = DefaultRouter()
router.register(r"projects", ProjectViewSet, basename="project")
router.register(r"translations", TranslationViewSet, basename="translation")

urlpatterns = [
    path("api/", include(router.urls)),
    path("", project_list, name="project_list"),
    path("projects/<int:project_id>/", project_detail, name="project_detail"),
    path("projects/<int:project_id>/add-translation/", add_translation, name="add_translation"),
    path("projects/<int:project_id>/translations/<int:translation_id>/delete/", delete_translation, name="delete_translation"),
    path("projects/<int:project_id>/translations/<int:translation_id>/edit/", edit_translation, name="edit_translation"),
    path('api/translate/', translate_api),

]
