import mimetypes
import os
from urllib.parse import unquote, urlsplit


BASE_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
STATIC_DIRECTORY = os.path.join(BASE_DIRECTORY, "static")

ALLOWED_DIRECTORIES = {
    "about",
    "contact",
    "css",
    "docs",
    "images"
}

STATUS_MESSAGES = {
    200: "OK",
    400: "Bad Request",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    500: "Internal Server Error"
}


def get_content_type(file_path):
    """
    Returns the correct MIME type for the requested file.
    """

    content_type, _ = mimetypes.guess_type(file_path)

    if content_type is None:
        return "application/octet-stream"

    if content_type.startswith("text/"):
        return f"{content_type}; charset=utf-8"

    return content_type


def create_error_page(status_code, message):
    """
    Creates a simple HTML page for an HTTP error response.
    """

    reason = STATUS_MESSAGES.get(status_code, "Error")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{status_code} {reason}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            background-color: #f4f6f8;
            text-align: center;
            padding-top: 80px;
        }}

        .error-box {{
            background-color: white;
            width: 500px;
            max-width: 80%;
            margin: auto;
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
        }}

        h1 {{
            font-size: 55px;
            margin-bottom: 10px;
        }}

        p {{
            font-size: 18px;
        }}

        a {{
            color: #3366cc;
        }}
    </style>
</head>
<body>
    <div class="error-box">
        <h1>{status_code}</h1>
        <h2>{reason}</h2>
        <p>{message}</p>
        <a href="/index.html">Return to the home page</a>
    </div>
</body>
</html>
"""

    return html.encode("utf-8")


def build_http_response(
    status_code,
    body=b"",
    content_type="text/html; charset=utf-8",
    extra_headers=None
):
    """
    Creates a complete HTTP/1.0 response.
    """

    reason = STATUS_MESSAGES.get(status_code, "Unknown Status")

    headers = [
        f"HTTP/1.0 {status_code} {reason}",
        f"Content-Length: {len(body)}",
        f"Content-Type: {content_type}",
        "Connection: close",
        "Server: Python-MultiThreaded-WebServer"
    ]

    if extra_headers:
        for header_name, header_value in extra_headers.items():
            headers.append(f"{header_name}: {header_value}")

    response_headers = "\r\n".join(headers)
    response = response_headers.encode("ascii") + b"\r\n\r\n" + body

    return response


def build_error_response(status_code, message):
    """
    Creates a complete HTTP error response.
    """

    body = create_error_page(status_code, message)

    return build_http_response(
        status_code=status_code,
        body=body,
        content_type="text/html; charset=utf-8"
    )


def resolve_requested_path(request_target):
    """
    Converts the URL path into a safe local file path.

    Returns:
        tuple:
            file_path, error_status, error_message
    """

    try:
        parsed_url = urlsplit(request_target)
        decoded_path = unquote(parsed_url.path)
    except Exception:
        return None, 400, "The requested URL is invalid."

    if "\x00" in decoded_path:
        return None, 400, "The request contains invalid characters."

    # Directory traversal protection.
    path_parts = [
        part for part in decoded_path.replace("\\", "/").split("/")
        if part
    ]

    if ".." in path_parts:
        return None, 403, "Directory traversal attempts are blocked."

    # The home page.
    if decoded_path in ("", "/"):
        decoded_path = "/index.html"
        path_parts = ["index.html"]

    # Only approved subdirectories may be accessed.
    if len(path_parts) > 1:
        first_directory = path_parts[0]

        if first_directory not in ALLOWED_DIRECTORIES:
            return (
                None,
                403,
                "Access to this directory is not permitted."
            )

    relative_path = decoded_path.lstrip("/").replace("/", os.sep)
    requested_file = os.path.abspath(
        os.path.join(STATIC_DIRECTORY, relative_path)
    )

    static_root = os.path.abspath(STATIC_DIRECTORY)

    try:
        common_path = os.path.commonpath(
            [static_root, requested_file]
        )
    except ValueError:
        return None, 403, "Access outside the static directory is blocked."

    if common_path != static_root:
        return None, 403, "Access outside the static directory is blocked."

    if not os.path.exists(requested_file):
        return None, 404, "The requested file does not exist."

    if not os.path.isfile(requested_file):
        return None, 404, "The requested resource is not a file."

    return requested_file, None, None