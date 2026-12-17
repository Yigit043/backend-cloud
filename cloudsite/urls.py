from django.urls import path

from imagetools import views

urlpatterns = [
    path("", views.info, name="info"),
    path("version", views.version, name="version"),
    path("get/resolution", views.get_resolution, name="get_resolution"),
    path("get/resolution/", views.get_resolution),
    path("convert/grayscale", views.convert_grayscale, name="convert_grayscale"),
    path("convert/grayscale/", views.convert_grayscale),
]
