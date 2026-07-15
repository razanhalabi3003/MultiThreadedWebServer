from utils import (
    build_error_response,
    build_http_response,
    get_content_type,
    resolve_requested_path
)


BUFFER_SIZE = 1024
MAX_HEADER_SIZE = 16 * 1024


def receive_http_headers(client_socket):
    """
    Reads data from the TCP stream until the required
    HTTP header terminator is received.

    The function does not assume that the entire request
    arrives in one recv() call.
    """

    request_data = b""

    while b"\r\n\r\n" not in request_data:
        chunk = client_socket.recv(BUFFER_SIZE)

        if not chunk:
            break

        request_data += chunk

        if len(request_data) > MAX_HEADER_SIZE:
            raise ValueError("HTTP request headers are too large.")

    return request_data


def parse_request(request_data):
    """
    Parses the HTTP request line and extracts:
    method, target and HTTP version.
    """

    if not request_data:
        raise ValueError("The request is empty.")

    try:
        request_text = request_data.decode("iso-8859-1")
    except UnicodeDecodeError as error:
        raise ValueError("The request cannot be decoded.") from error

    header_end = request_text.find("\r\n\r\n")

    if header_end == -1:
        raise ValueError(
            "The request headers do not end with CRLF CRLF."
        )

    header_text = request_text[:header_end]
    header_lines = header_text.split("\r\n")

    if not header_lines or not header_lines[0].strip():
        raise ValueError("The HTTP request line is missing.")

    request_line = header_lines[0]
    request_parts = request_line.split()

    if len(request_parts) != 3:
        raise ValueError("The HTTP request line is malformed.")

    method, request_target, http_version = request_parts

    if http_version not in ("HTTP/1.0", "HTTP/1.1"):
        raise ValueError("The HTTP version is not supported.")

    if not request_target.startswith("/"):
        raise ValueError("The requested path must begin with a slash.")

    return method, request_target, http_version


def serve_static_file(request_target):
    """
    Locates the requested static file and creates the HTTP response.
    """

    file_path, error_status, error_message = resolve_requested_path(
        request_target
    )

    if error_status is not None:
        return build_error_response(error_status, error_message)

    try:
        with open(file_path, "rb") as requested_file:
            file_content = requested_file.read()

    except OSError:
        return build_error_response(
            500,
            "The server could not read the requested file."
        )

    content_type = get_content_type(file_path)

    return build_http_response(
        status_code=200,
        body=file_content,
        content_type=content_type
    )


def handle_client(client_socket, client_address):
    """
    Handles one client connection.

    Every call runs in a separate thread.
    """

    try:
        client_socket.settimeout(10)

        request_data = receive_http_headers(client_socket)

        method, request_target, http_version = parse_request(
            request_data
        )

        print(
            f"{client_address[0]}:{client_address[1]} "
            f"- {method} {request_target} {http_version}"
        )

        if method != "GET":
            response = build_error_response(
                405,
                "This server supports only the GET method."
            )
        else:
            response = serve_static_file(request_target)

        client_socket.sendall(response)

    except ValueError as error:
        print(
            f"Bad request from "
            f"{client_address[0]}:{client_address[1]}: {error}"
        )

        try:
            response = build_error_response(
                400,
                str(error)
            )

            client_socket.sendall(response)

        except OSError:
            pass

    except TimeoutError:
        try:
            response = build_error_response(
                400,
                "The client did not complete the request in time."
            )

            client_socket.sendall(response)

        except OSError:
            pass

    except OSError as error:
        print(
            f"Connection error with "
            f"{client_address[0]}:{client_address[1]}: {error}"
        )

    except Exception as error:
        print(
            f"Unexpected server error for "
            f"{client_address[0]}:{client_address[1]}: {error}"
        )

        try:
            response = build_error_response(
                500,
                "An unexpected server error occurred."
            )

            client_socket.sendall(response)

        except OSError:
            pass

    finally:
        client_socket.close()

        print(
            f"Connection closed: "
            f"{client_address[0]}:{client_address[1]}"
        )