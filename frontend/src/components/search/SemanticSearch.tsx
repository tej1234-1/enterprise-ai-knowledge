
"use client";

import {
  useEffect,
  useState,
  type FormEvent,
} from "react";

import {
  Search,
  LoaderCircle,
  AlertCircle,
  SlidersHorizontal,
  Database,
  RotateCcw,
} from "lucide-react";

import CitationCard from
  "@/components/citations/CitationCard";

import { semanticSearch } from "@/lib/search";

import {
  loadManagedDocuments,
} from "@/lib/documents";

import type {
  ManagedDocument,
} from "@/types/documents";

import type {
  SearchResponse,
  SearchResult,
} from "@/types/search";

import type {
  CitationSource,
} from "@/types/chat";


function toCitation(
  result: SearchResult,
  index: number
): CitationSource {
  const fileUrl =
    `/api/v1/documents/${result.document_id}/file`;

  return {
    ...result,

    source_id: `S${index + 1}`,

    excerpt: result.content.slice(0, 350),

    file_url: fileUrl,

    page_url:
      result.page_number !== null
        ? `${fileUrl}#page=${result.page_number}`
        : null,
  };
}


export default function SemanticSearch() {

  // Search settings

  const [query, setQuery] =
    useState("");

  const [documentId, setDocumentId] =
    useState("");

  const [topK, setTopK] =
    useState(5);

  const [minSimilarity, setMinSimilarity] =
    useState(0.25);


  // Available documents

  const [documents, setDocuments] =
    useState<ManagedDocument[]>([]);


  // Loading and error states

  const [loading, setLoading] =
    useState(false);

  const [initialLoading, setInitialLoading] =
    useState(true);

  const [error, setError] =
    useState("");


  // Search response

  const [response, setResponse] =
    useState<SearchResponse | null>(null);


  // Load AI-ready documents

  useEffect(() => {
    let active = true;

    loadManagedDocuments()
      .then((result) => {
        if (!active) {
          return;
        }

        const readyDocuments = result.filter(
          (document) =>
            document.status === "completed" &&
            document.embedding?.is_ready === true &&
            document.embedding.total_chunks > 0
        );

        setDocuments(readyDocuments);
      })
      .catch((error: unknown) => {
        if (active) {
          setError(
            error instanceof Error
              ? error.message
              : "Unable to load documents."
          );
        }
      })
      .finally(() => {
        if (active) {
          setInitialLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);


  // Execute semantic search

  async function handleSearch(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    const text = query.trim();

    if (
      text.length < 2 ||
      loading ||
      initialLoading
    ) {
      return;
    }

    setLoading(true);
    setError("");
    setResponse(null);

    try {
      const result = await semanticSearch({
        query: text,

        top_k: topK,

        min_similarity: minSimilarity,

        document_id: documentId
          ? Number(documentId)
          : null,
      });

      setResponse(result);

    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Semantic search failed."
      );

    } finally {
      setLoading(false);
    }
  }


  // Reset search settings

  function resetSearch() {
    setQuery("");
    setDocumentId("");
    setTopK(5);
    setMinSimilarity(0.25);
    setResponse(null);
    setError("");
  }


  return (
    <div className="mx-auto w-full
      max-w-6xl p-5 md:p-8">

      {/* Page header */}

      <div className="mb-8">

        <div className="mb-4 inline-flex
          rounded-xl bg-indigo-500/10 p-3">

          <Search
            size={27}
            className="text-indigo-400"
          />

        </div>

        <h1 className="text-3xl font-bold
          tracking-tight text-white">

          Semantic search

        </h1>

        <p className="mt-2 text-sm
          leading-6 text-slate-400">

          Find relevant passages across your
          knowledge base using semantic similarity.

        </p>

      </div>


      {/* Search form */}

      <form
        onSubmit={handleSearch}
        className="rounded-2xl border
          border-slate-800 bg-[#111827] p-5"
      >

        {/* Search input */}

        <div className="flex items-center
          gap-3 rounded-xl border
          border-slate-700 bg-[#0b101a] p-3
          focus-within:border-indigo-500">

          <Search
            size={21}
            className="shrink-0 text-slate-500"
          />

          <input
            type="text"
            value={query}
            maxLength={1000}
            minLength={2}
            required
            disabled={loading}
            aria-label="Semantic search query"
            onChange={(event) =>
              setQuery(event.target.value)
            }
            placeholder="Search for a topic, concept or question..."
            className="min-w-0 flex-1
              bg-transparent text-sm
              text-slate-100 outline-none
              placeholder:text-slate-600"
          />

          <button
            type="submit"
            disabled={
              loading ||
              initialLoading ||
              query.trim().length < 2
            }
            className="flex shrink-0 items-center
              gap-2 rounded-lg bg-indigo-600
              px-4 py-2.5 text-sm font-semibold
              text-white hover:bg-indigo-500
              disabled:cursor-not-allowed
              disabled:opacity-50"
          >

            {loading && (
              <LoaderCircle
                size={16}
                className="animate-spin"
              />
            )}

            Search

          </button>

        </div>


        {/* Search settings header */}

        <div className="mt-5 flex
          items-center justify-between gap-3">

          <div className="flex items-center
            gap-2 text-xs font-medium
            text-slate-400">

            <SlidersHorizontal size={16} />

            Search settings

          </div>

          <button
            type="button"
            onClick={resetSearch}
            disabled={loading || initialLoading}
            className="flex items-center
              gap-1.5 text-xs text-slate-500
              hover:text-indigo-400
              disabled:opacity-50"
          >

            <RotateCcw size={13} />

            Reset

          </button>

        </div>


        {/* Search filters */}

        <div className="mt-4 grid
          gap-4 md:grid-cols-3">

          {/* Document filter */}

          <div>

            <label
              htmlFor="search-document"
              className="mb-2 block text-xs
                text-slate-400"
            >

              Document scope

            </label>

            <select
              id="search-document"
              value={documentId}
              disabled={
                loading || initialLoading
              }
              onChange={(event) =>
                setDocumentId(event.target.value)
              }
              className="w-full rounded-lg
                border border-slate-700
                bg-slate-900 px-3 py-3
                text-xs text-slate-200
                outline-none
                focus:border-indigo-500
                disabled:opacity-50"
            >

              <option value="">

                {initialLoading
                  ? "Loading documents..."
                  : "All documents"}

              </option>

              {documents.map((document) => (
                <option
                  key={document.id}
                  value={document.id}
                >

                  {document.filename}

                </option>
              ))}

            </select>

            {!initialLoading && (
              <p className="mt-2 text-[10px]
                text-slate-500">

                {documents.length}
                {" "}AI-ready document(s)

              </p>
            )}

          </div>


          {/* Maximum results filter */}

          <div>

            <label
              htmlFor="top-k"
              className="mb-2 block text-xs
                text-slate-400"
            >

              Maximum results

            </label>

            <select
              id="top-k"
              value={topK}
              disabled={loading}
              onChange={(event) =>
                setTopK(Number(event.target.value))
              }
              className="w-full rounded-lg
                border border-slate-700
                bg-slate-900 px-3 py-3
                text-xs text-slate-200
                outline-none
                focus:border-indigo-500
                disabled:opacity-50"
            >

              {[3, 5, 10, 15, 20].map(
                (value) => (
                  <option
                    key={value}
                    value={value}
                  >

                    Top {value} results

                  </option>
                )
              )}

            </select>

          </div>


          {/* Minimum similarity filter */}

          <div>

            <label
              htmlFor="min-similarity"
              className="mb-2 block text-xs
                text-slate-400"
            >

              Minimum similarity:{" "}

              <span className="font-semibold
                text-indigo-400">

                {(minSimilarity * 100).toFixed(0)}%

              </span>

            </label>

            <input
              id="min-similarity"
              type="range"
              min={0}
              max={1}
              step={0.05}
              value={minSimilarity}
              disabled={loading}
              onChange={(event) =>
                setMinSimilarity(
                  Number(event.target.value)
                )
              }
              className="mt-3 w-full
                cursor-pointer accent-indigo-500
                disabled:opacity-50"
            />

            <div className="mt-1 flex
              justify-between text-[10px]
              text-slate-600">

              <span>0%</span>
              <span>50%</span>
              <span>100%</span>

            </div>

          </div>

        </div>


        {/* Search information */}

        <div className="mt-5 border-t
          border-slate-800 pt-4
          text-[11px] leading-5 text-slate-500">

          Semantic search uses local embeddings
          to retrieve relevant passages.
          Similarity scores measure retrieval
          relevance, not factual accuracy.

        </div>

      </form>


      {/* Error notification */}

      {error && (
        <div
          role="alert"
          className="mt-5 flex items-start
            gap-3 rounded-xl border
            border-red-500/30
            bg-red-500/10 p-4
            text-sm text-red-300"
        >

          <AlertCircle
            size={19}
            className="shrink-0"
          />

          {error}

        </div>
      )}


      {/* Loading state */}

      {loading ? (
        <div className="flex flex-col
          items-center justify-center
          gap-4 p-16 text-center">

          <LoaderCircle
            size={30}
            className="animate-spin
              text-indigo-400"
          />

          <p className="text-sm
            text-slate-300">

            Searching document embeddings...

          </p>

          <p className="text-xs
            text-slate-500">

            Finding the most relevant passages
            in your knowledge base.

          </p>

        </div>


      ) : response ? (

        /* Search results */

        <div className="mt-7">

          {/* Results header */}

          <div className="mb-5 flex
            flex-wrap items-center
            justify-between gap-3">

            <div>

              <h2 className="text-sm
                font-semibold text-white">

                {response.total_results}
                {" "}matching passages

              </h2>

              <p className="mt-1 text-xs
                text-slate-500">

                Results for: {response.query}

              </p>

            </div>

            <span className="rounded-lg
              border border-slate-800
              bg-slate-900 px-3 py-2
              text-xs text-slate-400">

              {response.search_time_ms.toFixed(1)}
              {" "}ms

            </span>

          </div>


          {/* Empty results */}

          {response.results.length === 0 ? (
            <div className="rounded-xl
              border border-slate-800
              bg-[#111827] p-12 text-center">

              <Search
                size={38}
                className="mx-auto mb-4
                  text-slate-600"
              />

              <h3 className="font-medium
                text-slate-200">

                No matching passages

              </h3>

              <p className="mt-2 text-sm
                leading-6 text-slate-500">

                Try another query or reduce the
                minimum similarity threshold.

              </p>

            </div>

          ) : (

            /* Clickable source cards */

            <div className="grid
              gap-3 md:grid-cols-2">

              {response.results.map(
                (result, index) => (
                  <CitationCard
                    key={result.chunk_id}
                    source={toCitation(
                      result,
                      index
                    )}
                  />
                )
              )}

            </div>

          )}


          {/* Embedding model information */}

          <div className="mt-5 flex
            items-center gap-2
            text-xs text-slate-500">

            <Database
              size={14}
              className="shrink-0"
            />

            <span>

              Embedding model:{" "}

              {response.embedding_model}

            </span>

          </div>

        </div>

      ) : (

        /* Initial empty state */

        <div className="py-16 text-center">

          <div className="mx-auto mb-5
            flex h-20 w-20 items-center
            justify-center rounded-2xl
            border border-slate-800
            bg-[#111827]">

            <Database
              size={38}
              className="text-slate-600"
            />

          </div>

          <h3 className="font-medium
            text-slate-200">

            Search your knowledge base

          </h3>

          <p className="mx-auto mt-3
            max-w-md text-sm leading-6
            text-slate-500">

            Semantic search retrieves relevant
            document passages without generating
            an AI answer. Click any search result
            to inspect its original source.

          </p>

          {!initialLoading &&
            documents.length === 0 &&
            !error && (

              <p className="mx-auto mt-4
                max-w-md text-xs
                text-amber-400">

                No AI-ready documents were found.
                Upload and prepare a document
                to get started.

              </p>

            )}

        </div>

      )}


      {/* Footer */}

      <div className="mt-8 pb-4
        text-center text-xs text-slate-600">

        Knowledge AI · Semantic retrieval
        · Private workspace

      </div>

    </div>
  );
}
