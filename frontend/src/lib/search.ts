
import { apiFetch } from "@/lib/api";

import type {
  SearchRequest,
  SearchResponse,
} from "@/types/search";

export async function semanticSearch(
  request: SearchRequest
): Promise<SearchResponse> {
  return apiFetch<SearchResponse>(
    "/search",
    {
      method: "POST",
      body: JSON.stringify(request),
    }
  );
}
