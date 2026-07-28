def service_result(
    *,
    success,
    status,
    message=None,
    **metadata,
):
    """
    Build a normalized response returned by a diagnostics service.

    All services should return the same top-level structure:

        {
            "success": bool,
            "status": str,
            "message": str | None,
            "metadata": {...},
        }
    """

    return {
        "success": success,
        "status": status,
        "message": message,
        "metadata": metadata,
    }
