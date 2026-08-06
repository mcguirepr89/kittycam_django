from diagnostics.engine.diagnostics import browser
from diagnostics.engine.diagnostics import camera_network
from diagnostics.engine.diagnostics import go2rtc_api
from diagnostics.engine.diagnostics import go2rtc_stream


def run_diagnostics(camera, browser_reachable):
    """
    Run all applicable diagnostics for a camera.

    Returns:
        list[DiagnosticResult]
    """

    results = []

    #
    # 1. Browser reachability.
    #
    browser_result = browser.run(browser_reachable)
    results.append(browser_result)

    #
    # 2. Can Django reach go2rtc?
    #
    api_result = go2rtc_api.run(camera)
    results.append(api_result)

    #
    # If Django cannot reach go2rtc there is no point
    # attempting stream diagnostics.
    #
    if api_result.status != "reachable":
        return results

    #
    # If the browser cannot reach go2rtc but Django can,
    # we've already learned something valuable:
    #
    #   Browser ❌
    #   Django  ✅
    #
    # That's enough evidence for the diagnosis layer.
    #
    if browser_result.status != "reachable":
        return results

    #
    # 3. Stream health.
    #
    stream_result = go2rtc_stream.run(camera)
    results.append(stream_result)

    #
    # Healthy stream means we're finished.
    #
    if stream_result.status == "healthy":
        return results

    #
    # 4. If the stream is unhealthy, determine whether the
    # camera itself is reachable.
    #
    network_result = camera_network.run(camera)
    results.append(network_result)

    return results