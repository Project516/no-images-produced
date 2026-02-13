# No Images Produced

A toolset for scraping and downloading media files (PDFs, Videos, etc.) from the Department of Justice [Epstein Library](https://www.justice.gov/epstein) that might be hidden or difficult to access.

## Features

- **Python Scraper (`scrape_epstein.py`)**:
  - Automates searching the DOJ Epstein Library.
  - Handles dynamic content loading with Playwright.
  - Extracts direct links to PDFs and other media.
  - Asynchronously downloads files for speed.
  - Automatically retries and handles network errors.

- **Userscript (`userscript.js`)**:
  - Injectable script for Tampermonkey/Greasemonkey.
  - Adds a control panel to the DOJ website.
  - Reveals hidden file links directly in the browser.
  - Allows batch downloading of media files.

## Installation

### Prerequisites

- Python 3.8 or higher
- [Tampermonkey](https://www.tampermonkey.net/) (for the userscript)

### Python Scraper Setup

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

### Python Scraper

Run the script to search for specific terms and download results.

```bash
python scrape_epstein.py --query "no images produced" --output found_urls.txt --dir downloads
```

**Arguments:**
- `--query`: The search term to use on the DOJ site (default: "no images produced").
- `--output`: File to save found URLs to (default: `found_urls.txt`).
- `--dir`: Directory to save downloaded files (default: `downloads`).

### Userscript

1.  Install the [Tampermonkey](https://www.tampermonkey.net/) extension for your browser.
2.  Open the dashboard and create a new script.
3.  Copy the contents of `userscript.js` from this repository.
4.  Paste it into the Tampermonkey editor and save.
5.  Visit [https://www.justice.gov/epstein](https://www.justice.gov/epstein) to see the new control panel.

## Development

- **`experiments/`**: Contains experimental and debug scripts used during development.
- **`scrape_epstein.py`**: Main scraper logic.
