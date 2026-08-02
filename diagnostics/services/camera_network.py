from icmplib import ping

from diagnostics.services import service_result


PING_COUNT = 2
PING_TIMEOUT = 1


def ping_camera(camera):
    """
    Determine whether the Django host can reach the camera via ICMP.
    """

    camera_ip = camera.lan_ip

    result = ping(
        camera_ip,
        count=PING_COUNT,
        timeout=PING_TIMEOUT,
        privileged=False,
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
        success=False,
        status="unreachable",
        message="Camera did not respond to ICMP.",
        camera_ip=camera_ip,
        packets_sent=result.packets_sent,
        packets_received=result.packets_received,
        packet_loss=result.packet_loss,
    )