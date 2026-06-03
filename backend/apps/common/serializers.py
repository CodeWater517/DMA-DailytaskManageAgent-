from rest_framework import serializers


def blank_to_none(value):
    if value is None:
        return None
    if isinstance(value, str) and value.strip() == "":
        return None
    if isinstance(value, str):
        return value.strip()
    return value


class NullableTrimmedCharField(serializers.CharField):
    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        return blank_to_none(value)
