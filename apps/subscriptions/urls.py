from django.urls import path

from . import views

urlpatterns = [
    path("confirm/<str:token>/", views.confirm, name="subscribe-confirm"),
    path("unsubscribe/<str:token>/", views.unsubscribe, name="subscribe-unsubscribe"),
    path("done/", views.done, name="subscribe-done"),
]
