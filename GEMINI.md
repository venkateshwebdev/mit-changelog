# GEMINI.md

## Project Overview

This project, LogAI, is a comprehensive Python-based library for log analytics and intelligence. It provides a unified framework for various log analysis tasks, including log summarization, log clustering, and anomaly detection. The project also includes a web-based GUI for interactive analysis and visualization of log data.

The backend is built with Python and utilizes libraries such as Dash, Plotly, scikit-learn, PyTorch, and Transformers. The frontend is a React application that uses Ant Design for UI components and Recharts for charting.

## Building and Running

### Python Library

To install the core `logai` library and its dependencies, you can use pip:

```bash
pip install .
```

To install optional dependencies for deep learning, GUI, or development, use the following commands:

```bash
# For deep learning features
pip install ".[deep-learning]"

# For the GUI portal
pip install ".[gui]"

# For development (including testing and documentation)
pip install ".[dev]"

# To install all dependencies
pip install ".[all]"
```

### GUI Application

The GUI is a Dash application located in the `gui` directory. To run it:

```bash
export PYTHONPATH='.'
python gui/application.py
```

The application will be available at `http://localhost:8050/`.

### Frontend Application

The frontend is a React application located in the `frontend` directory. To run it:

```bash
cd frontend
npm install
npm start
```

The frontend application will be available at `http://localhost:3001/` and will proxy API requests to the backend at `http://localhost:5000/`.

### Testing

The project uses `pytest` for unit testing. To run the tests, execute the following script:

```bash
./run_unittests.sh
```

## Development Conventions

### Code Style and Linting

The project uses `black` for code formatting and `flake8` for linting. The following scripts can be used to run them on the changed files in the current branch:

```bash
# To run black
./run_black.sh

# To run flake8
./run_flake8.sh
```

### Documentation

The documentation is built using Sphinx and is located in the `docs` directory. To build the documentation:

```bash
cd docs
make html
```

The generated documentation will be in `docs/build/html`.

### Contribution Guidelines

Contributions are welcome in the following areas:

*   **Algorithms:** Adding new algorithms for information extraction and analytics.
*   **Data Connectors:** Implementing connectors for different log formats and platforms.
*   **Log Preprocessing:** Adding new preprocessing functions.

When adding new algorithms, their parameters should be wrapped in a `dataclass`. Unit tests should be provided for new functionality.
