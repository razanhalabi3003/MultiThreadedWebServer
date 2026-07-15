import socket
import threading

from request_handler import handle_client


HOST = "127.0.0.1"
PORT = 8080
BACKLOG = 20


def start_server():
    """
    Creates the TCP server socket and handles every client
    connection in a separate thread.
    """

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Allows restarting the server without waiting for the port to be released.
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_socket.bind((HOST, PORT))
    server_socket.listen(BACKLOG)

    print("=" * 55)
    print("Multi-Threaded HTTP/1.0 Web Server")
    print(f"Server is running at: http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop the server")
    print("=" * 55)

    try:
        while True:
            client_socket, client_address = server_socket.accept()

            print(
                f"New connection from "
                f"{client_address[0]}:{client_address[1]}"
            )

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address),
                daemon=True
            )

            client_thread.start()

    except KeyboardInterrupt:
        print("\nServer stopped by the user.")

    finally:
        server_socket.close()


if __name__ == "__main__":
    start_server()