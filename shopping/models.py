from django.db import models
from django.contrib.auth.models import User


class ShoppingList(models.Model):
    STATUS_CHOICES = [
        ("em_andamento", "Em andamento"),
        ("concluida", "Concluída"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="shopping_lists", verbose_name="usuário")
    name = models.CharField(max_length=200, verbose_name="nome")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="em_andamento", verbose_name="status")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="criada em")
    concluded_at = models.DateTimeField(null=True, blank=True, verbose_name="concluída em")

    class Meta:
        verbose_name = "lista de compras"
        verbose_name_plural = "listas de compras"
        ordering = ["-created_at"]

    @property
    def priced_items(self):
        return self.items.filter(price__isnull=False)

    @property
    def priced_count(self):
        return self.priced_items.count()

    @property
    def total(self):
        return sum((item.price or 0) * item.quantity for item in self.priced_items)

    def __str__(self):
        return self.name


class ShoppingItem(models.Model):
    shopping_list = models.ForeignKey(ShoppingList, on_delete=models.CASCADE, related_name="items", verbose_name="lista")
    name = models.CharField(max_length=255, verbose_name="nome")
    quantity = models.PositiveIntegerField(default=1, verbose_name="quantidade")
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="preço unitário")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="criado em")

    class Meta:
        verbose_name = "item de compra"
        verbose_name_plural = "itens de compra"
        ordering = ["created_at"]

    @property
    def priced(self):
        return self.price is not None

    @property
    def subtotal(self):
        return (self.price or 0) * self.quantity

    def __str__(self):
        return self.name