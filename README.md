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
```

## Requirements

- Python 3.9 or newer
- No external libraries are required

## How to Run

1. Open the project folder in Visual Studio Code.

2. Open a terminal.

3. Run the server:

```bash
py server.py
```

4. Open your web browser and navigate to:

```
http://127.0.0.1:8080
```

## Available Pages

- Home Page  
  `http://127.0.0.1:8080/index.html`

- About Page  
  `http://127.0.0.1:8080/about/about.html`

- Contact Page  
  `http://127.0.0.1:8080/contact/contact.html`

- Server Information  
  `http://127.0.0.1:8080/docs/info.html`

## Error Handling

The server correctly handles:

- 200 OK
- 400 Bad Request
- 403 Forbidden
- 404 Not Found
- 405 Method Not Allowed
- 500 Internal Server Error

## Demo Video

**Demo video:**

https://drive.google.com/file/d/1qBXQx9ntdNOiRWwaqLFYlZ8_z3ADouwe/view?usp=sharing

## Author

- Razan Halabi