from icmplib import ping

from diagnostics.services import service_result


PING_COUNT = 2
PING_TIMEOUT = 1


def camera_network(camera):
    """
    Determine whether the Django host can reach the camera via ICMP.
    """

    camera_ip = camera.lan_ip

    try:

        result = ping(
            camera_ip,
            count=PING_COUNT,
            timeout=PING_TIMEOUT,
            privileged=False,
        )

    except Exception as exc:

        return service_result(
            success=False,
            status="diagnostic_failed",
            message=str(exc),
            camera_ip=camera_ip,
        )
    
    if result.is_alive:

        return service_result(
            success=True,
            status="reachable",
            camera_ip=camera_ip,
            packets_sent=result.packets_sent,
            packets_received=result.packets_received,
            packet_loss=result.packet_loss,
            avg_rtt=result.avg_rtt,
        )

    return service_result(
        success=True,
        status="unreachable",
        message="Camera did not respond to ICMP.",
        camera_ip=camera_ip,
        packets_sent=result.packets_sent,
        packets_received=result.packets_received,
        packet_loss=result.packet_loss,
    )