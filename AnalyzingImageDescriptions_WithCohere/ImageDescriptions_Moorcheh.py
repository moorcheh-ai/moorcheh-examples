"""
Image descriptions to Moorcheh text namespace using Cohere Command A Vision,
with semantic search over those descriptions.
Docs: https://docs.moorcheh.ai
"""

import os
import base64
import argparse
import cohere
from dotenv import load_dotenv
from moorcheh_sdk import MoorchehClient

load_dotenv()

COHERE_API_KEY = os.environ.get("COHERE_API_KEY", "your-cohere-api-key")
MOORCHEH_API_KEY = os.environ.get("MOORCHEH_API_KEY", "your-moorcheh-api-key")
VISION_MODEL = "command-a-vision-07-2025"
DEFAULT_NAMESPACE = "image-descriptions"
DEFAULT_QUERY = "what is in that image"

DESCRIPTION_PROMPT = (
    "Provide a detailed analysis of this image. "
    "Describe the scene and setting, main subjects and objects, colors and lighting, "
    "mood or atmosphere, and any notable details. Write several sentences so the description is useful for search."
)
CHUNK_TITLE = "image analyses"


def image_to_base64_data_url(image_path: str) -> str:
    """Convert an image file to a base64 data URL for Cohere."""
    _, file_extension = os.path.splitext(image_path)
    file_type = file_extension.lstrip(".").lower() or "jpeg"
    with open(image_path, "rb") as f:
        enc_img = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/{file_type};base64,{enc_img}"


def get_image_description(co_client: cohere.ClientV2, image_path: str) -> str:
    """Get a detailed text analysis of the image using Cohere Command A Vision."""
    data_url = image_to_base64_data_url(image_path)
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": DESCRIPTION_PROMPT},
                {"type": "image_url", "image_url": {"url": data_url}},
            ],
        }
    ]
    res = co_client.chat(model=VISION_MODEL, messages=messages)
    if not res or not getattr(res, "message", None):
        return ""
    content = getattr(res.message, "content", None) or []
    text_parts = [getattr(c, "text", "") for c in content if getattr(c, "text", None)]
    return " ".join(text_parts).strip()


def index_images(
    image_paths: list[str],
    text_namespace: str = DEFAULT_NAMESPACE,
    *,
    create_namespace: bool = False,
    cohere_api_key: str | None = None,
    moorcheh_api_key: str | None = None,
) -> dict:
    """
    For each image: get description (Cohere Command A Vision), then upload that text
    to a Moorcheh text namespace for semantic search.
    """
    co_key = cohere_api_key or COHERE_API_KEY
    mo_key = moorcheh_api_key or MOORCHEH_API_KEY

    co_client = cohere.ClientV2(api_key=co_key)
    documents = []

    for path in image_paths:
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Image not found: {path}")
        desc = get_image_description(co_client, path)
        if not desc:
            desc = "(no description)"
        doc_id = os.path.basename(path) or f"image_{len(documents)}"
        text_with_title = f"{CHUNK_TITLE}\n\n{desc}"
        documents.append({
            "id": doc_id,
            "text": text_with_title,
            "title": CHUNK_TITLE,
            "source": path,
        })

    with MoorchehClient(api_key=mo_key) as client:
        if create_namespace:
            try:
                client.namespaces.create(
                    namespace_name=text_namespace,
                    type="text",
                )
                print(f"Created text namespace: {text_namespace}")
            except Exception as e:
                if "already exists" not in str(e).lower() and "Conflict" not in str(type(e).__name__):
                    raise
        result = client.documents.upload(
            namespace_name=text_namespace,
            documents=documents,
        )
    return result


def search_namespace(
    query_text: str,
    namespace_name: str = DEFAULT_NAMESPACE,
    top_k: int = 10,
    moorcheh_api_key: str | None = None,
) -> dict:
    """Search the Moorcheh text namespace (image descriptions) by text query."""
    mo_key = moorcheh_api_key or MOORCHEH_API_KEY
    with MoorchehClient(api_key=mo_key) as client:
        return client.similarity_search.query(
            namespaces=[namespace_name],
            query=query_text,
            top_k=top_k,
        )


def main():
    parser = argparse.ArgumentParser(
        description="Index images with Cohere Vision and search descriptions with Moorcheh"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # upload: image paths -> Cohere Vision -> Moorcheh text namespace
    upload_parser = subparsers.add_parser("upload", help="Describe images with Cohere and upload to Moorcheh")
    upload_parser.add_argument("image_paths", nargs="+", help="Paths to image files")
    upload_parser.add_argument("--namespace", default=DEFAULT_NAMESPACE, help=f"Moorcheh text namespace (default: {DEFAULT_NAMESPACE})")
    upload_parser.add_argument("--create-namespace", action="store_true", help="Create the text namespace if it does not exist")

    # search: text query -> Moorcheh similarity search
    search_parser = subparsers.add_parser("search", help="Search image descriptions by text query")
    search_parser.add_argument("--text", default=DEFAULT_QUERY, metavar="QUERY", help=f"Text query (default: {DEFAULT_QUERY!r})")
    search_parser.add_argument("--namespace", default=DEFAULT_NAMESPACE, help=f"Moorcheh text namespace (default: {DEFAULT_NAMESPACE})")
    search_parser.add_argument("--top-k", type=int, default=10, help="Number of results (default: 10)")

    args = parser.parse_args()

    if args.command == "upload":
        result = index_images(
            args.image_paths,
            text_namespace=args.namespace,
            create_namespace=args.create_namespace,
        )
        print(f"Upload result: {result}")
        print("You can search with: python ImageDescriptions_Moorcheh.py search --text 'your query'")
    else:
        out = search_namespace(
            query_text=args.text,
            namespace_name=args.namespace,
            top_k=args.top_k,
        )
        results = out.get("results", [])
        print(f"Query: {args.text!r}")
        print(f"Found {len(results)} result(s) (execution_time: {out.get('execution_time', 0):.3f}s)\n")
        for i, r in enumerate(results, 1):
            print(f"  {i}. id={r.get('id')}  score={r.get('score', 0):.4f}")
            if r.get("metadata"):
                print(f"     metadata: {r['metadata']}")
            if r.get("text"):
                print(f"     text:\n     {r['text']}")
            print()


if __name__ == "__main__":
    main()
