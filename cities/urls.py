from django.urls import path
from . import views
handler404 = "cities.views.not_found"
urlpatterns = [
    path("", views.home, name="home"),
    path("browse", views.browse, name="browse"),
    path("atlas", views.atlas, name="atlas"),
    path("names", views.names, name="names"),
    path("about", views.about, name="about"),
    path("404", views.not_found_page, name="not_found_page"),
    path("data/cities.json", views.cities_json, name="cities_json"),
    path("data/world-cities.csv", views.cities_csv, name="cities_csv"),
]
