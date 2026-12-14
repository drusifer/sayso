"""Convert immutable projection containers to Qt's QML value containers."""


def qml_value(value):
    if isinstance(value, dict):
        return {key: qml_value(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [qml_value(item) for item in value]
    return value
