# Chat with Spreadsheet

A Streamlit application that allows you to interact with your spreadsheet data through natural language.

![System Overview](docs/pie-chart.png)

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for fast Python package management.

### Prerequisites

- Python 3.9+
- uv package manager

### Install uv

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Install Project Dependencies

```bash
# Clone the repository
git clone https://github.com/rashidkisejjere0784/chat-with-excel.git
cd chat-with-spreadsheet

# Install dependencies using uv
uv sync
```

## Usage

Run the Streamlit application:

```bash
uv run streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`.

## Features

- Interactive chat interface for spreadsheet queries
- Natural language processing for data analysis
- Visual data representation
- Easy-to-use Streamlit interface

