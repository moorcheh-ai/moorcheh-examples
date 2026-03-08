# Image Descriptions & Semantic Search with Cohere and Moorcheh

This example shows how to **describe images** using **Cohere Command A Vision**, upload those descriptions to a **Moorcheh text namespace**, and run **semantic search** over the descriptions — all following the same pattern as other Moorcheh examples.

## Key Features

- **Cohere Command A Vision** for detailed image analysis (scene, subjects, colors, mood)
- **Moorcheh** for storing descriptions and powering semantic search
- Single script with two commands: `upload` (images → descriptions → Moorcheh) and `search` (text query → Moorcheh)
- Environment-based config via `.env` (Cohere + Moorcheh API keys)

## Included in this example

- `ImageDescriptions_Moorcheh.py` – Combined upload and search script (CLI)
- `ImageDescriptions_Moorcheh.ipynb` – Notebook version of the same pipeline
- `requirements.txt` – Python dependencies (cohere, moorcheh-sdk, python-dotenv)
- `README.md` – This file

## Requirements

- Python 3.9+
- [Cohere API key](https://dashboard.cohere.com/) (for Command A Vision)
- [Moorcheh API key](https://www.moorcheh.ai) (for storage and search)

## Setup

```bash
cd AnalyzingImageDescriptions_WithCohere
pip install -r requirements.txt
```

### Environment variables

Set these in a `.env` file in this folder (or in the repo root):

| Variable            | Description                          |
|---------------------|--------------------------------------|
| `COHERE_API_KEY`    | Cohere API key (Command A Vision)    |
| `MOORCHEH_API_KEY`  | Moorcheh API key (storage & search) |

Example `.env`:

```
COHERE_API_KEY=your-cohere-api-key
MOORCHEH_API_KEY=your-moorcheh-api-key
```

## Running the pipeline

You can use either the **script** (below) or the **notebook**:

```bash
jupyter notebook ImageDescriptions_Moorcheh.ipynb
```

**Script — 1. Upload images** (describe with Cohere, upload to Moorcheh):

```bash
python ImageDescriptions_Moorcheh.py upload image1.jpg image2.png --namespace image-descriptions --create-namespace
```

**Script — 2. Search** by text query:

```bash
python ImageDescriptions_Moorcheh.py search --text "sunset over the ocean" --namespace image-descriptions --top-k 5
```

## Docs

- [Moorcheh](https://docs.moorcheh.ai)
- [Cohere Command A Vision](https://docs.cohere.com/docs/command-vision)
