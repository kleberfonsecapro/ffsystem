from django.urls import path
from . import views

app_name = "shopping"

urlpatterns = [
    path("", views.shopping_list, name="list"),
    path("new/", views.shopping_create, name="create"),
    path("<int:pk>/", views.shopping_detail, name="detail"),
    path("<int:pk>/delete/", views.shopping_delete, name="delete"),
    path("item/add/", views.shopping_add_item, name="add_item"),
    path("item/<int:item_pk>/set-price/", views.shopping_set_price, name="set_price"),
    path("item/<int:item_pk>/increase/", views.shopping_increase, name="increase"),
    path("item/<int:item_pk>/decrease/", views.shopping_decrease, name="decrease"),
    path("item/<int:item_pk>/delete/", views.shopping_delete_item, name="delete_item"),
    path("<int:pk>/conclude/", views.shopping_conclude, name="conclude"),
]