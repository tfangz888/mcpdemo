# GEMINI.md

This file provides a comprehensive overview of the MCP (Model Context Protocol) Server and Client demonstration project. It is intended to be used as a context for AI assistants like Gemini to understand the project's purpose, structure, and key commands.

## Project Overview

This is a Python-based project that demonstrates a client-server architecture using the "Model Context Protocol" (MCP). The project consists of a server that exposes MCP functionality through various communication protocols and a client that can interact with the server using these protocols.

The core technologies used in this project are:

*   **Python:** The programming language used for both the client and server.
*   **FastAPI:** A modern, fast (high-performance) web framework for building APIs with Python 3.7+ based on standard Python type hints.
*   **FastMCP:** A framework for building MCP applications.
*   **Uvicorn:** An ASGI server for running FastAPI applications.
*   **HTTPX:** A fully featured HTTP client for Python 3, which provides sync and async APIs, and support for both HTTP/1.1 and HTTP/2.
*   **PyInstaller:** A tool to package Python applications into standalone executables.

## Project Structure

The project is organized into the following directories and files:

*   `mcpservice1/`: Contains the server-side implementation.
    *   `server.py`: The main server implementation, which supports multiple communication modes (standard MCP, HTTP, SSE, Streamable HTTP).
    *   `server_simple.py`: A simplified version of the server.
*   `mcpclient1/`: Contains the client-side implementation.
    *   `client.py`: The client application, which can interact with the server in all supported modes.
*   `requirements.txt`: Lists the Python dependencies for the project.
*   `Dockerfile` and `docker-compose.yml`: Files for containerizing the application using Docker.
*   `build_executables.py`: A script for building standalone executables using PyInstaller.
*   `CLAUDE.md`: A detailed developer-focused overview of the project.
*   `DEPLOYMENT.md`: Documentation on how to package and deploy the application.
*   `docs/`: Contains additional documentation for the project.

## Building and Running

### Prerequisites

*   Python 3.7+
*   pip

### Installation

1.  Clone the repository.
2.  Install the required Python dependencies:

    ```bash
    pip install -r requirements.txt
    ```

### Running the Server

To start the MCP server, run the following command:

```bash
python mcpservice1/server.py
```

The server will be available at `http://localhost:8000`.

### Running the Client

The client can be run in various modes. Here are a few examples:

*   **Run automated tests:**

    ```bash
    python mcpclient1/client.py
    ```

*   **Run in interactive mode:**

    ```bash
    python mcpclient1/client.py --interactive
    ```

*   **Connect to a remote server:**

    ```bash
    python mcpclient1/client.py --server http://<remote-server-ip>:8000
    ```

### Building Executables

To build standalone executables for the client and server, run the following command:

```bash
python build_executables.py
```

The executables will be created in the `dist/` directory.

## Development Conventions

*   The project uses modern Python features, including type hints and `asyncio`.
*   The server is built using the FastAPI framework, which encourages a structured and modular approach to API development.
*   The client is designed to be flexible and extensible, with support for multiple communication modes and command-line arguments.
*   The project includes documentation in the `docs/` directory, as well as detailed developer-focused information in `CLAUDE.md` and deployment instructions in `DEPLOYMENT.md`.
