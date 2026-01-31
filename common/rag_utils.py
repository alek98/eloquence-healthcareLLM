from tqdm import tqdm

def get_embeddings_model(model: str, **kwargs):
    '''
    Returns an embedding model instance based on the model string.

    If 'hf.co' is in the model string, uses OllamaEmbeddings (for Ollama models).
    Otherwise, uses HuggingFaceEmbeddings (for HuggingFace models).

    Example:
    ```
    embeddings = get_embeddings_model(
        model='Qwen/Qwen3-Embedding-0.6B',
        model_kwargs={'model_kwargs': {"torch_dtype": 'auto'}}
    )
    # or 
    embeddings = get_embeddings_model('hf.co/Qwen/Qwen3-Embedding-0.6B-GGUF:Q8_0')
    ```
    '''
    from langchain_ollama import OllamaEmbeddings
    from langchain_huggingface import HuggingFaceEmbeddings
    model_backend = OllamaEmbeddings if 'hf.co' in model else HuggingFaceEmbeddings
    return model_backend(model=model, **kwargs)


def get_vector_store(collection_name, embeddings_model, persist_directory='./uns_vector_store'):
    from langchain_chroma import Chroma
    vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings_model,
        persist_directory=persist_directory
    )
    return vector_store


def embed_and_store_batch(
    vector_store,
    dataset,
    text_column='conversation',
    chunk_size=5000,
    batch_size=32,
):
    '''
    Embeds and adds documents to the vector store in batches.

    Args:
        vector_store: The vector store instance.
        dataset: The dataset to process.
        text_column: The column containing text to embed.
        chunk_size: Chunk size for splitting text.
        batch_size: Number of documents per batch.
    '''
    # Check if vector store is empty
    if vector_store._collection.count() != 0:
        print('Vector store already contains documents.')
        return

    from langchain.schema import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=0)

    for i in tqdm(range(0, len(dataset), batch_size), desc='Embedding documents in batches'):
        texts = dataset[i:i+batch_size][text_column]
        docs = [
            Document(page_content=text, metadata={'id': i+j}) for j, (text) in enumerate(texts)
        ]
        split_docs = text_splitter.split_documents(docs)
        vector_store.add_documents(split_docs)
    num_docs = getattr(vector_store, '_collection', None) and vector_store._collection.count()
    print(f'{num_docs} documents are added to the vector store.')



def retrieve_top_k_examples(vector_store, query: str, current_id: str, k: int):
    '''
    Retrieve top k relevant examples, excluding the current conversation by id.
    Results are sorted by relevance score (descending).
    '''
    retrieved_results = vector_store.similarity_search_with_relevance_scores(query, k=k+1)
    filtered_results = [
        (doc, score)
        for doc, score in retrieved_results
        if doc.metadata.get('call_id', None) != current_id
    ]
    # Take top k results
    filtered_results.sort(key=lambda x: x[1], reverse=True)
    filtered_results = filtered_results[:k]
    # Return content
    return [doc.page_content for doc, score in filtered_results]

