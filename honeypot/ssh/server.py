
import socket
import time
import paramiko

from paramiko import ServerInterface, AUTH_FAILED
from database.models import log_event


HOST = "127.0.0.1"
PORT = 2222


class HoneyTrapSSH(ServerInterface):

    def check_auth_password(self, username, password):
        """Record attempted username without storing password."""

        safe_username = "".join(
            c for c in username if c.isprintable()
        )[:64]

        print(f"[SSH ATTEMPT] Username: {safe_username}")

        log_event(
            source_ip=self.client_ip,
            event_type="SSH_AUTH_ATTEMPT",
            description=f"Username attempted: {safe_username}",
            risk_score=25
        )

        return AUTH_FAILED

    def get_allowed_auths(self, username):
        return "password"

    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED


def handle_client(client_socket, address, host_key):

    client_ip = address[0]
    print(f"[CONNECTION] Incoming connection from {client_ip}")

    transport = None

    try:
        transport = paramiko.Transport(client_socket)
        transport.add_server_key(host_key)

        handler = HoneyTrapSSH()
        handler.client_ip = client_ip

        transport.start_server(server=handler)

        # Wait briefly for authentication attempts.
        transport.accept(timeout=10)

    except Exception as error:
        print(f"[INFO] Connection ended: {type(error).__name__}")

    finally:
        if transport:
            transport.close()

        client_socket.close()
        print(f"[DISCONNECTED] {client_ip}")


def start_honeypot():

    host_key = paramiko.RSAKey.generate(2048)

    server_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server_socket.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server_socket.bind((HOST, PORT))
    server_socket.listen(5)

    print("=" * 45)
    print("       HONEYTRAP SSH HONEYPOT")
    print("=" * 45)
    print(f"Listening on {HOST}:{PORT}")
    print("Authentication: Always rejected")
    print("Shell access: Disabled")
    print("Press CTRL+C to stop")
    print("=" * 45)

    try:
        while True:
            client_socket, address = server_socket.accept()

            handle_client(client_socket, address, host_key)

    except KeyboardInterrupt:
        print("\n[STOPPED] SSH Honeypot shutting down.")

    finally:
        server_socket.close()


if __name__ == "__main__":
    start_honeypot()
