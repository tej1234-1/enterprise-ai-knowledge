
export const APP_MODE =
  process.env.NEXT_PUBLIC_APP_MODE === "cloud"
    ? "cloud"
    : "local";

export const IS_CLOUD = APP_MODE === "cloud";

export const API_URL = (
  process.env.NEXT_PUBLIC_API_URL ||
  "http://127.0.0.1:1334/api/v1"
).replace(/\/+$/, "");

if (
  IS_CLOUD &&
  (
    !process.env.NEXT_PUBLIC_API_URL ||
    !API_URL.startsWith("https://")
  )
) {
  throw new Error(
    "Cloud mode requires an HTTPS backend API URL."
  );
}

export const MAX_FILE_SIZE_MB = IS_CLOUD ? 5 : 20;

export const MAX_FILE_SIZE =
  MAX_FILE_SIZE_MB * 1024 * 1024;

export const AI_LABEL = IS_CLOUD
  ? "Cloud AI"
  : "Local AI";

export const AI_PROVIDER_LABEL = IS_CLOUD
  ? "Groq service"
  : "Ollama service";

export const EMBEDDING_PROVIDER_LABEL = IS_CLOUD
  ? "Gemini"
  : "Sentence Transformers";

export const AI_DESCRIPTION = IS_CLOUD
  ? "Cloud-powered AI"
  : "Private local AI";

export const BACKEND_CONNECTION_ERROR = IS_CLOUD
  ? "Unable to connect to the AI service. Please try again shortly."
  : "Unable to connect to the backend. Check that FastAPI is running.";
