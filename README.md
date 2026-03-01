## Job Hunter – Streamlit MVP

This is a starter **job hunter** web app built with **Python + Streamlit**.  
It helps you:

- Paste job descriptions and extract key information
- Track job applications in a simple table
- Generate basic interview preparation prompts

### Prerequisites

- Python 3.9+ installed
- Recommended: a virtual environment (e.g. `python -m venv .venv`)

### Setup

```bash
cd "my first cursor project"

# (Optional) create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # on macOS / Linux
# .venv\Scripts\activate   # on Windows (PowerShell / cmd)

# Install dependencies
pip install -r requirements.txt
```

### Run the app

```bash
streamlit run app.py
```

Then open the URL shown in the terminal (usually `http://localhost:8501`).

### Project structure

```text
my first cursor project
  app.py               # Streamlit entry point
  requirements.txt     # Python dependencies
  src/
    job_parsing.py     # Basic job description analysis helpers
    ai_helpers.py      # Simple helper functions for prep
    tracking_store.py  # Load/save application tracking data
  data/                # Application data (created at runtime)
  README.md
```

You can extend this app over time by:

- Improving analysis with real AI models (OpenAI, etc.)
- Adding richer application status tracking and filters
- Integrating with job board APIs or LinkedIn exports

