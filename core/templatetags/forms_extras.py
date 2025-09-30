from django import template

register = template.Library()

@register.filter(name="add_class")
def add_class(field, css):
    return field.as_widget(attrs={"class": css})

@register.filter(name="dict_get")
def dict_get(d, key):
    """Возвращает d.get(key) в шаблоне."""
    if isinstance(d, dict):
        return d.get(key)
    return None