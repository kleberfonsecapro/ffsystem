from django.http import HttpResponseNotAllowed, JsonResponse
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


def _xhr(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


def _parse_price(raw):
    """Converte '15', '15,50' ou '15.50' em Decimal; lança ValueError se inválido."""
    from decimal import Decimal, InvalidOperation
    value = (raw or "").strip().replace(",", ".")
    if not value:
        raise ValueError
    try:
        price = Decimal(value)
    except InvalidOperation:
        raise ValueError
    if price < 0:
        raise ValueError
    return price


def _shop_payload(shopping, item=None):
    data = {
        "total": float(shopping.total),
        "priced_count": shopping.priced_count,
        "items_count": shopping.items.count(),
    }
    if item is not None:
        data["item"] = {
            "pk": item.pk,
            "quantity": item.quantity,
            "price": float(item.price) if item.price is not None else None,
            "subtotal": float(item.subtotal),
        }
    return JsonResponse(data)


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
    try:
        item.price = _parse_price(request.POST.get("price"))
    except ValueError:
        if _xhr(request):
            return JsonResponse({"error": "Preço inválido."}, status=400)
        messages.error(request, "Preço inválido.")
        return redirect("shopping:detail", pk=item.shopping_list.pk)
    item.save(update_fields=["price"])
    if _xhr(request):
        return _shop_payload(item.shopping_list, item)
    return redirect("shopping:detail", pk=item.shopping_list.pk)


@login_required
def shopping_increase(request, item_pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    item = _get_own_item(item_pk, request.user)
    raw_price = request.POST.get("price")
    if raw_price not in (None, ""):
        try:
            item.price = _parse_price(raw_price)
        except ValueError:
            if _xhr(request):
                return JsonResponse({"error": "Preço inválido."}, status=400)
            messages.error(request, "Preço inválido.")
            return redirect("shopping:detail", pk=item.shopping_list.pk)
    item.quantity += 1
    item.save()
    if _xhr(request):
        return _shop_payload(item.shopping_list, item)
    return redirect("shopping:detail", pk=item.shopping_list.pk)


@login_required
def shopping_decrease(request, item_pk):
    if not _mobile(request):
        return HttpResponseNotAllowed(["POST"])
    item = _get_own_item(item_pk, request.user)
    raw_price = request.POST.get("price")
    if raw_price not in (None, ""):
        try:
            item.price = _parse_price(raw_price)
        except ValueError:
            if _xhr(request):
                return JsonResponse({"error": "Preço inválido."}, status=400)
            messages.error(request, "Preço inválido.")
            return redirect("shopping:detail", pk=item.shopping_list.pk)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    if _xhr(request):
        return _shop_payload(item.shopping_list, item)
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