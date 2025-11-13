from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return ''

@register.filter
def divide(value, arg):
    try:
        return float(value) / float(arg)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0

@register.filter
def regroup_by(value, key):
    """
    Regroups a list of dictionaries by a key and returns a dictionary
    with the count of each unique value
    """
    result = {}
    for item in value:
        item_value = getattr(item, key, None)
        if item_value:
            if item_value not in result:
                result[item_value] = 0
            result[item_value] += 1
    return result