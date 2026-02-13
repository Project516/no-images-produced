# No Images Produced

A toolset for scraping and downloading media files (PDFs, Videos, etc.) from the Department of Justice [Epstein Library](https://www.justice.gov/epstein) that might be hidden or difficult to access. Specifically targets documents related to the term "no images produced".

## Features

- **Python Scraper (`scrape_epstein.py`)**:
  - Automates searching the DOJ Epstein Library for the specific term **"no images produced"** (query is hardcoded).
  - Handles dynamic content loading with Playwright.
  - Extracts direct links to PDFs and other media.
  - Asynchronously downloads files for speed.
  - Automatically retries and handles network errors.

## Installation

### Prerequisites

- Python 3.8 or higher

### Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/no-images-produced.git
    cd no-images-produced
    ```

2.  **Create a virtual environment (optional but recommended):**
    ```bash
    # Windows
    python -m venv .venv
    .venv\Scripts\activate

    # macOS/Linux
    python3 -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Install Playwright browsers:**
    ```bash
    playwright install
    ```

## Usage

Run the script to search for "no images produced" and download results.

```bash
python scrape_epstein.py --output found_urls.txt --dir downloads
```

**Arguments:**
- `--output`: File to save found URLs to (default: `found_urls.txt`).
- `--dir`: Directory to save downloaded files (default: `downloads`).

## Development

- **`experiments/`**: Contains experimental and debug scripts used during development.
- **`scrape_epstein.py`**: Main scraper logic.

## License

[MIT](LICENSE)
