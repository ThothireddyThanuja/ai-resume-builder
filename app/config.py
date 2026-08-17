from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
load_dotenv()
import os
import json
from pathlib import Path

def get_llm_configuration():
    gemini_api_key = os.getenv("GEMINI_API_KEY")

    gemini_primary_model = os.getenv("GEMINI_PRIMARY_MODEL")

    temperature = os.getenv("TEMPERATURE", 0)

    model = ChatGoogleGenerativeAI(
        model = gemini_primary_model,
        temperature = temperature,
        google_api_key = gemini_api_key
    )
    return model


def save_content_in_json(file_name, content):
    output_dir = Path("../outputs")
    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = os.path.join(output_dir, file_name)

    # Resume JSON
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            content.model_dump(),
            file,
            indent=2,
            ensure_ascii=False
        )
    return file_path