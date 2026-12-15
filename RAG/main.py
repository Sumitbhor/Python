
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma


# ==========================================
# STEP 1: LOAD PDF DOCUMENT
# ==========================================

print("Loading college policy document...")

loader = PyPDFLoader("documents/college_policy_sample.pdf")
documents = loader.load()

print("Total pages loaded:", len(documents))


# ==========================================
# STEP 2: SPLIT DOCUMENT INTO CHUNKS
# ==========================================

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = text_splitter.split_documents(documents)

print("Total chunks created:", len(chunks))


# ==========================================
# STEP 3: CREATE EMBEDDINGS
# ==========================================

embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)


# ==========================================
# STEP 4: STORE VECTORS IN CHROMADB
# ==========================================

vector_store = Chroma(
    collection_name="college_policy",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)

# Add documents only if the collection is empty
if vector_store._collection.count() == 0:
    vector_store.add_documents(chunks)
    print("Documents stored in ChromaDB.")
else:
    print("Existing document embeddings loaded from ChromaDB.")


# ==========================================
# STEP 5: INITIALIZE LLM
# ==========================================

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


# ==========================================
# STEP 6: USER QUESTION AND RETRIEVAL
# ==========================================

def ask_question(question):

    # Retrieve relevant document chunks
    retriever = vector_store.as_retriever(
        search_kwargs={"k": 4}
    )

    relevant_chunks = retriever.invoke(question)

    if not relevant_chunks:
        print("No relevant information found.")
        return

    # Combine retrieved text
    context = "\n\n".join(
        chunk.page_content for chunk in relevant_chunks
    )

    # ======================================
    # STEP 7: AUGMENT PROMPT WITH CONTEXT
    # ======================================

    prompt = f"""
    You are a college policy assistant.

    Answer the user's question using ONLY the
    provided college policy context.

    If the answer is not available in the context,
    clearly say:
    "This information is not available in the
    college policy document."

    College Policy Context:
    {context}

    User Question:
    {question}

    Answer:
    """

    # ======================================
    # STEP 8: GENERATE ANSWER
    # ======================================

    response = llm.invoke(prompt)

    print("\nAI Answer:")
    print(response.content)

    # Display source pages
    print("\nSource Pages:")

    for chunk in relevant_chunks:
        page = chunk.metadata.get("page", "Unknown")
        print(f"- Page {page + 1 if isinstance(page, int) else page}")


# ==========================================
# STEP 9: TAKE INPUT FROM USER
# ==========================================

print("\n================================")
print("   COLLEGE POLICY RAG SYSTEM")
print("================================")

print("Ask questions about college policies.")
print("Type 'exit' to stop.\n")

while True:

    question = input("You: ").strip()

    if question.lower() == "exit":
        print("Thank you for using College Policy RAG!")
        break

    if not question:
        print("Please enter a question.")
        continue

    ask_question(question)
