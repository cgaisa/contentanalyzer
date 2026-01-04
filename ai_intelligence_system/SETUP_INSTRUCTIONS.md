# Setup and Testing Instructions

## Step 1: Install Dependencies

Open a terminal in the project root (`ai_intelligence_system`) and run:

```bash
pip install -r requirements.txt
```

**Note:** If you're using a virtual environment (recommended), activate it first:
```bash
# Create virtual environment (if not exists)
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Then install dependencies
pip install -r requirements.txt
```

## Step 2: Install Playwright Browser (if needed)

For social media extraction (X.com/Twitter), you need Playwright's Chromium:

```bash
playwright install chromium
```

## Step 3: Set Up Environment Variables

Create a `.env` file in the `ai_intelligence_system` directory with your OpenAI API key:

```
OPENAI_API_KEY=sk-proj-your-key-here
```

## Step 4: Install Jupyter (if not installed)

```bash
pip install jupyter notebook
```

## Step 5: Open the Notebook

Navigate to the notebooks directory and start Jupyter:

```bash
cd notebooks
jupyter notebook
```

Or from the project root:

```bash
jupyter notebook notebooks/main_pipeline.ipynb
```

This will open Jupyter in your browser.

## Step 6: Test the Code

In the notebook, run cells in order:

1. **Cell 5** - Sets up the project path (should print the project root)
2. **Cell 7** - Imports all necessary modules
3. **Cell 9** - Tests research extraction with an arXiv PDF
4. **Cell 10** - Tests HTML research extraction

### Expected Results:

- **Cell 5**: Should print the project root path
- **Cell 7**: Should import without errors
- **Cell 9**: Should extract content from the arXiv paper and show:
  - First 600 characters of content
  - Metadata (authors, venue, title, etc.)
  - Judgment scores
  - Tier mapping result

## Troubleshooting

### Import Errors
- Make sure you're running from the correct directory
- Check that all dependencies are installed: `pip list`
- Verify the project structure matches the imports

### OpenAI API Errors
- Check that `.env` file exists and contains `OPENAI_API_KEY`
- Verify the API key is valid
- Check your OpenAI account has credits

### Playwright Errors
- Run `playwright install chromium` if you see browser-related errors
- For social media extraction, Playwright is required

### Module Not Found
- Ensure Cell 5 runs first (sets up the path)
- Check that you're in the `notebooks` directory when starting Jupyter


