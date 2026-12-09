
import { apiFetch, apiFetchBlob } from "@/lib/api";

import type {
  KnowledgeDocument,
  DocumentListResponse,
  DocumentUploadResponse,
  DocumentProcessResponse,
  ChunkGenerationResponse,
  EmbeddingGenerationResponse,
  EmbeddingStatus,
  DocumentDeleteResponse,
  ManagedDocument,
  PipelineStage,
} from "@/types/documents";

export async function listDocuments() {
  const documents: KnowledgeDocument[] = [];
  const limit = 100;
  let skip = 0;

  while (true) {
    const response = await apiFetch<DocumentListResponse>(
      `/documents?skip=${skip}&limit=${limit}`
    );

    documents.push(...response.documents);

    skip += response.documents.length;

    if (
      skip >= response.total ||
      response.documents.length === 0
    ) {
      break;
    }
  }

  return documents;
}

export async function getDocument(documentId: number) {
  return apiFetch<KnowledgeDocument>(
    `/documents/${documentId}`
  );
}

export async function uploadDocument(file: File) {
  const formData = new FormData();
  formData.append("file", file);

  return apiFetch<DocumentUploadResponse>(
    "/documents/upload",
    {
      method: "POST",
      body: formData,
    }
  );
}

export async function processDocument(documentId: number) {
  return apiFetch<DocumentProcessResponse>(
    `/documents/${documentId}/process`,
    {
      method: "POST",
    }
  );
}

export async function generateChunks(documentId: number) {
  return apiFetch<ChunkGenerationResponse>(
    `/documents/${documentId}/chunk`,
    {
      method: "POST",
    }
  );
}

export async function generateEmbeddings(
  documentId: number
) {
  return apiFetch<EmbeddingGenerationResponse>(
    `/documents/${documentId}/embed`,
    {
      method: "POST",
    }
  );
}

export async function getEmbeddingStatus(
  documentId: number
) {
  return apiFetch<EmbeddingStatus>(
    `/documents/${documentId}/embedding-status`
  );
}

export async function deleteDocument(documentId: number) {
  return apiFetch<DocumentDeleteResponse>(
    `/documents/${documentId}`,
    {
      method: "DELETE",
    }
  );
}

export async function getDocumentFile(documentId: number) {
  return apiFetchBlob(
    `/documents/${documentId}/file`
  );
}

export async function loadManagedDocuments():
  Promise<ManagedDocument[]> {

  const documents = await listDocuments();

  const managedDocuments: ManagedDocument[] = [];

  // Limit concurrent status requests.
  const batchSize = 5;

  for (
    let index = 0;
    index < documents.length;
    index += batchSize
  ) {
    const batch = documents.slice(
      index,
      index + batchSize
    );

    const results = await Promise.all(
      batch.map(async (document) => {
        let embedding: EmbeddingStatus | null = null;

        if (document.status === "completed") {
          try {
            embedding = await getEmbeddingStatus(
              document.id
            );
          } catch {
            // The document remains visible even if
            // its embedding status cannot be retrieved.
          }
        }

        return {
          ...document,
          embedding,
        };
      })
    );

    managedDocuments.push(...results);
  }

  return managedDocuments;
}

export async function prepareDocumentForAI(
  documentId: number,
  onStage: (stage: PipelineStage) => void
) {
  const document = await getDocument(documentId);

  if (document.status === "processing") {
    throw new Error(
      "This document is already being processed."
    );
  }

  if (
    document.status === "pending" ||
    document.status === "failed"
  ) {
    onStage("extracting");

    await processDocument(documentId);
  }

  const embeddingStatus =
    await getEmbeddingStatus(documentId);

  if (
    embeddingStatus.is_ready &&
    embeddingStatus.total_chunks > 0
  ) {
    onStage("completed");
    return;
  }

  if (embeddingStatus.total_chunks === 0) {
    onStage("chunking");

    await generateChunks(documentId);
  }

  onStage("embedding");

  await generateEmbeddings(documentId);

  const finalStatus =
    await getEmbeddingStatus(documentId);

  if (
    !finalStatus.is_ready ||
    finalStatus.total_chunks === 0
  ) {
    throw new Error(
      "Document preparation did not complete successfully."
    );
  }

  onStage("completed");
}
