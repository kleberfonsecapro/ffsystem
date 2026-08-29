import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ShoppingList",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200, verbose_name="nome")),
                ("status", models.CharField(choices=[("em_andamento", "Em andamento"), ("concluida", "Concluída")], default="em_andamento", max_length=20, verbose_name="status")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="criada em")),
                ("concluded_at", models.DateTimeField(blank=True, null=True, verbose_name="concluída em")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="shopping_lists", to=settings.AUTH_USER_MODEL, verbose_name="usuário")),
            ],
            options={
                "verbose_name": "lista de compras",
                "verbose_name_plural": "listas de compras",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="ShoppingItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255, verbose_name="nome")),
                ("quantity", models.PositiveIntegerField(default=1, verbose_name="quantidade")),
                ("price", models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name="preço unitário")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="criado em")),
                ("shopping_list", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="shopping.shoppinglist", verbose_name="lista")),
            ],
            options={
                "verbose_name": "item de compra",
                "verbose_name_plural": "itens de compra",
                "ordering": ["created_at"],
            },
        ),
    ]