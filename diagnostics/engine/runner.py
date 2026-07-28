from diagnostics.engine.diagnostics import browser
from diagnostics.engine.diagnostics import go2rtc_stream
from diagnostics.engine.diagnostics import go2rtc_api


def run_diagnostics(camera, browser_reachable):
    """
    Run all applicable diagnostics for a camera.

    Returns:
        list[DiagnosticResult]
    """

    results = []

    #
    # Browser connectivity.
    #
    browser_result = browser.run(browser_reachable)

    results.append(browser_result)

    #
    # Can Django reach the configured go2rtc_stream api?
    #
    api_result = go2rtc_api.run(camera)

    results.append(api_result)

    #
    # If Django cannot reach go2rtc_stream, there is no point
    # in executing stream diagnostics.
    #
    if api_result.status != "reachable":

        return results

    #
    # If the browser cannot reach go2rtc_stream, we've learned
    # something valuable:
    #
    #   Browser ❌
    #   Django  ✅
    #
    # This strongly suggests a client-side networking issue,
    # so there is no point querying stream health.
    #
    if browser_result.status != "reachable":

        return results

    #
    # Stream diagnostic.
    #
    go2rtc_stream_result = go2rtc_stream.run(camera)

    results.append(go2rtc_stream_result)

    #
    # Future diagnostics...
    #

    return results
