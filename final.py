import streamlit as st
import os 
import time
# Change this:
from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings, ChatNVIDIA
from langchain_community.document_loaders import PyPDFDirectoryLoader
# Change this:
from langchain_text_splitters import RecursiveCharacterTextSplitter
# Fixed imports
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import FAISS

from dotenv import load_dotenv  
load_dotenv()
import faiss
print(faiss.__version__)
## Load the API key
os.environ['NVIDIA_API_KEY'] = os.getenv('NVIDIA_API_KEY')
api_key =  os.getenv('NVIDIA_API_KEY')
# Initialize LLM
llm = ChatNVIDIA(model="mistralai/ministral-14b-instruct-2512",NVIDIA_API_KEY= api_key )

def vector_embedding():
    if "vectors" not in st.session_state:

        st.session_state.embeddings = NVIDIAEmbeddings(NVIDIA_API_KEY=api_key)
        st.session_state.loader = PyPDFDirectoryLoader("./pdffiles")
        st.session_state.docs = st.session_state.loader.load()
        # Fixed typo: chunk_overlap
        st.session_state.text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=50)
        # Fixed variable name usage
        st.session_state.final_documents = st.session_state.text_splitter.split_documents(st.session_state.docs)
        st.session_state.vectors = FAISS.from_documents(st.session_state.final_documents, st.session_state.embeddings)

st.title("🤖 Agentic RAG Pipeline: Autonomous Document Retrieval via NVIDIA AI Endpoints")

prompt = ChatPromptTemplate.from_template(
    """
    Answer the questions based on the provided context only.
    Please provide the most accurate response based on the question.
    <context>
    {context}
    </context>
    Questions: {input}""" # Changed {question} to {input} to match retrieval_chain defaults
)

prompt1 = st.text_input("Enter your Question from Documents")

if st.button("Document Embeddings"):
    vector_embedding()
    st.success("FAISS Vector Store DB Is Ready using NVIDIA Embeddings")

# The retrieval logic must stay inside the 'if prompt1' block
if prompt1:
    if "vectors" not in st.session_state:
        st.error("Please initialize the Document Embeddings first!")
    else:
        document_chain = create_stuff_documents_chain(llm, prompt)
        retriever = st.session_state.vectors.as_retriever()
        retrieval_chain = create_retrieval_chain(retriever, document_chain)

        start = time.process_time()
        # Changed 'input' to match the prompt template variable
        response = retrieval_chain.invoke({'input': prompt1})
        
        st.write(f"Response time: {time.process_time() - start:.2f} seconds")
        st.write(response['answer'])

        with st.expander("Documents Similarity Search"):
            for i, doc in enumerate(response["context"]):
                st.write(doc.page_content)
                st.write("---------------")