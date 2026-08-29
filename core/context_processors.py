def device(request):
    """Expõe o dispositivo detectado (core.device.DeviceMiddleware) aos templates."""
    is_mobile = getattr(request, "is_mobile", False)
    return {
        "device": "mobile" if is_mobile else "desktop",
        "is_mobile": is_mobile,
        "is_desktop": not is_mobile,
    }