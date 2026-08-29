from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.utils import timezone
from django.db import transaction

from django.contrib.auth.decorators import login_required
from finance.models import Transaction
from .models import ShoppingList, ShoppingItem


def _mobile(request):
    """Renderiza a versão mobile do módulo (indisponível no desktop por ora)."""
    return getattr(request, "is_mobile", False)


@login_required
def shopping_list(request):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    lists = ShoppingList.objects.filter(user=request.user)
    active = [l for l in lists if l.status == "em_andamento"]
    done = [l for l in lists if l.status == "concluida"]
    return render(request, "mobile/shopping/list.html", {
        "active_lists": active,
        "done_lists": done,
    })


@login_required
def shopping_create(request):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        if not name:
            messages.error(request, "Dê um nome à lista.")
            return redirect("shopping:list")
        ShoppingList.objects.create(user=request.user, name=name)
        messages.success(request, "Lista criada.")
        return redirect("shopping:list")
    return redirect("shopping:list")


@login_required
def shopping_detail(request, pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    shopping = get_object_or_404(ShoppingList, pk=pk, user=request.user)
    return render(request, "mobile/shopping/detail.html", {
        "shopping": shopping,
        "items": shopping.items.all(),
    })


@login_required
def shopping_add_item(request):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    list_id = request.POST.get("shopping_list_id")
    name = (request.POST.get("name") or "").strip()
    if not list_id or not name:
        messages.error(request, "Informe o nome do item.")
        return redirect("shopping:list")
    shopping = get_object_or_404(ShoppingList, pk=list_id, user=request.user)
    ShoppingItem.objects.create(shopping_list=shopping, name=name)
    messages.success(request, f"'{name}' adicionado.")
    return redirect("shopping:detail", pk=shopping.pk)


def _get_own_item(item_pk, user):
    return get_object_or_404(ShoppingItem, pk=item_pk, shopping_list__user=user)


@login_required
def shopping_set_price(request, item_pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    item = _get_own_item(item_pk, request.user)
    raw = (request.POST.get("price") or "").strip().replace(",", ".")
    try:
        price = float(raw)
        if price < 0:
            raise ValueError
    except ValueError:
        messages.error(request, "Preço inválido.")
        return redirect("shopping:detail", pk=item.shopping_list.pk)
    item.price = price
    item.save(update_fields=["price"])
    return redirect("shopping:detail", pk=item.shopping_list.pk)


@login_required
def shopping_increase(request, item_pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    item = _get_own_item(item_pk, request.user)
    item.quantity += 1
    item.save(update_fields=["quantity"])
    return redirect("shopping:detail", pk=item.shopping_list.pk)


@login_required
def shopping_decrease(request, item_pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    item = _get_own_item(item_pk, request.user)
    if item.quantity > 1:
        item.quantity -= 1
        item.save(update_fields=["quantity"])
    return redirect("shopping:detail", pk=item.shopping_list.pk)


@login_required
def shopping_delete_item(request, item_pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    item = _get_own_item(item_pk, request.user)
    shopping = item.shopping_list
    item.delete()
    messages.success(request, "Item removido.")
    return redirect("shopping:detail", pk=shopping.pk)


@login_required
def shopping_delete(request, pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    shopping = get_object_or_404(ShoppingList, pk=pk, user=request.user)
    shopping.delete()
    messages.success(request, "Lista excluída.")
    return redirect("shopping:list")


@login_required
def shopping_conclude(request, pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    shopping = get_object_or_404(ShoppingList, pk=pk, user=request.user)
    if shopping.status == "concluida":
        return redirect("shopping:detail", pk=shopping.pk)

    billed = shopping.priced_items.count() > 0
    with transaction.atomic():
        shopping.status = "concluida"
        shopping.concluded_at = timezone.now()
        shopping.save(update_fields=["status", "concluded_at"])
        if billed:
            Transaction.objects.create(
                user=request.user,
                description=f"Lista de compras: {shopping.name}",
                amount=shopping.total,
                date=timezone.localdate(),
                category="Alimentação",
                category_ref=None,
                type="despesa",
            )
    message = f"Lista '{shopping.name}' concluída."
    if billed:
        message += f" Total de R$ {shopping.total:.2f} lançado como despesa."
    messages.success(request, message)
    return redirect("shopping:list")