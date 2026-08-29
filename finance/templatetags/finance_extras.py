from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key, {"income": 0, "expense": 0})


@register.filter
def brl(value):
    """Formata valor como moeda brasileira: 1234.5 -> R$ 1.234,50"""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return value
    formatted = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"
