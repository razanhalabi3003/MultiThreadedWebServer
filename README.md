# Multi-Threaded Web Server

This project is a custom multi-threaded HTTP/1.0 web server written in Python.

The server was built using low-level TCP sockets without using high-level frameworks such as Flask, FastAPI, Express, or Django.

## Features

- TCP socket initialization
- Manual HTTP request parsing
- Partial stream reading until `\r\n\r\n`
- Support for the GET method
- Serving static HTML, CSS, and image files
- Multi-threaded client handling
- Directory traversal protection
- Access control for approved subdirectories
- HTTP status codes:
  - 200 OK
  - 400 Bad Request
  - 403 Forbidden
  - 404 Not Found
  - 405 Method Not Allowed
  - 500 Internal Server Error

## Project Structure

```text
MultiThreadedWebServer/
├── server.py
├── request_handler.py
├── utils.py
├── static/
│   ├── index.html
│   ├── about/
│   │   └── about.html
│   ├── contact/
│   │   └── contact.html
│   ├── css/
│   │   └── style.css
│   ├── docs/
│   │   └── info.html
│   └── images/
│       └── logo.svg
├── README.md
└── .gitignore
