from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain.chains import RetrievalQA
from app.config import OPENAICONFIG, QDRANTVECTORDBCONFIG
import qdrant_client
from langchain_community.callbacks.manager import get_openai_callback
from langchain.vectorstores.qdrant import Qdrant
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.utils.aws_resources.parameter_store import OpenAIAPIKey
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from typing import List, Iterable
from docx.document import Document
from app.utils.langchain_utils.count_tokens import CountLLMTokens
from app.utils.log import dispute_letter_logger


class QDrantVectorDB:
    def __init__(self) -> None:

        self._embeddings = HuggingFaceEmbeddings(
            model_name=QDRANTVECTORDBCONFIG.HUGGINGFACE_EMBEDDINGS,
            # cache_folder = "/tmp"
        )

        self._openai_llm_model = OPENAICONFIG.GPT4_TURBO_MODEL

        self._chunk_size = 1000
        self._chunk_overlap = 200
        
        self.tokens_counter = CountLLMTokens()
        aws_openai_key = OpenAIAPIKey()
        self.OPENAI_API_KEY = aws_openai_key.get_openai_api_key()

    def _get_documents(
        self, 
        folder_path: str, 
        file_type: str="pdf"
    ) -> List[Document]:
        # Load PDF documents from a folder
        loader = DirectoryLoader(folder_path, glob=f"**/*.{file_type}", loader_cls=PyPDFLoader)
        documents = loader.load()
        dispute_letter_logger.debug(
            f"----- Here is the length of documents added {len(documents)} -----"
        )
        return documents

    def _select_vectordb(
        self, 
        *, 
        collection_name: str, 
        vectordb_storage: str, 
        vectordb_disk_location=""
    ) -> Qdrant:
        """
        This function is used to access an already present Qdrant vectordb
        
        The vectordb can be stored on-disk or on Qdrant cloud server, or the system's local memory (which is deleted from the memory after the script finishes})
        vectordb_storage variables controls where the vectordb is stored which one of these three locations: 'on-disk', 'memory', 'cloud'

        If the vectordb_storage = 'on-disk, the vectord_disk_location needs to be specified as well
        """
        if vectordb_storage == "on-disk":
            client = qdrant_client.QdrantClient(path=vectordb_disk_location)
        # elif vectordb_storage == "cloud":
        #     client = qdrant_client.QdrantClient(
        #         url=QDRANTCONFIG.QDRANT_CLOUD_URL,
        #         api_key=QDRANTCONFIG.QDRANT_CLOUD_API,  # For Qdrant Cloud, None for local instance
        #     )
        else:
            client = qdrant_client.QdrantClient(location=":memory:")

        dispute_letter_logger.info("----- Qdrant client created successfully -----")
        vectordb = Qdrant(
            client=client,
            collection_name=collection_name,
            embeddings=self._embeddings,
        )
        return vectordb

    def _update_vectordb(
        self,
        *,
        text: str,
        collection_name: str,
        vectordb_storage: str = ":memory:",
        vectordb_disk_location="",

    ) -> Qdrant:
        """
        This function is used to store a new Qdrant vectordb or update an already existing one

        The vectordb can be stored on-disk or on Qdrant cloud server, or the system's local memory (which is deleted from the memory after the script finishes})
        vectordb_storage variables controls where the vectordb is stored which one of these three locations: 'on-disk', 'memory', 'cloud'

        If the vectordb_storage = 'on-disk, the vectord_disk_location needs to be specified as well
        """
        (
            f"----- No of words of the text to be added to vectordb: {len(text.split())} -----"
        )
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self._chunk_size, chunk_overlap=self._chunk_overlap
        )
        splitted_text = text_splitter.split_text(str(text))
        dispute_letter_logger.info("----- text splitting done -----")

        if vectordb_storage == "on-disk":
            vectordb = Qdrant.from_texts(
                splitted_text,
                self._embeddings,
                path=vectordb_disk_location,  # Local mode with in-memory storage only
                collection_name=collection_name,
                optimizers_config="hnsw_optimizer"
            )
        # elif vectordb_storage == "cloud":
        #     vectordb = Qdrant.from_texts(
        #         splitted_text,
        #         self._embeddings,
        #         url=QDRANTCONFIG.QDRANT_CLOUD_URL,
        #         api_key=QDRANTCONFIG.QDRANT_CLOUD_API,
        #     )
        else:
            vectordb = Qdrant.from_texts(
                splitted_text,
                self._embeddings,
                location=":memory:",
                collection_name=collection_name,
                optimizers_config="hnsw_optimizer"
            )
        dispute_letter_logger.info("----- text pushed into the qdrant vectordb -----")

        return vectordb

    def _update_vectordb_with_documents(
        self, 
        *,
        documents: Iterable[Document],
        collection_name: str = "",
        vectordb_storage: str = ":memory:",
        vectordb_disk_location: str = "",
    ):
        
        # text_splitter = RecursiveCharacterTextSplitter(
        #     chunk_size=1000, chunk_overlap=200
        # )
        # splitted_text = text_splitter.split_documents(documents=documents)
        # print("text splitting done")

        if vectordb_storage == "on-disk":
            vectordb = Qdrant.from_documents(
                documents,
                self._embeddings,
                path=vectordb_disk_location,  # Local mode with in-memory storage only
                collection_name=collection_name,
            )
        # elif vectordb_storage == "cloud":
        #     vectordb = Qdrant.from_texts(
        #         splitted_text,
        #         self._embeddings,
        #         url=QDRANTCONFIG.QDRANT_CLOUD_URL,
        #         api_key=QDRANTCONFIG.QDRANT_CLOUD_API,
        #     )
        else:
            vectordb = Qdrant.from_documents(
                documents,
                self._embeddings,
                location=":memory:",
                collection_name=collection_name,
            )
        dispute_letter_logger.info("text pushed into the qdrant vectordb")

        return vectordb

    def query_from_vectordb(
        self,
        prompt: str,
        vectordb: Qdrant,
        tokens_dict: dict,
        max_tokens=3000,
        chain_type="refine",
        temperature_query_from_vectordb: float = 0.5,
    ) -> str:
        """
        This function is used to query from a vectordb
        It takes as input a Qdrant vectordb (of type langchain.vectorstores.Qdrant) and the prompt, queries the vectordb with the prompt and returns back the output as a string
        """
        dispute_letter_logger.info(
            "----- Querying from the vectordb -----"
        )
        _llm = ChatOpenAI(
            openai_api_key=self.OPENAI_API_KEY,
            temperature=temperature_query_from_vectordb,
            model=self._openai_llm_model,
            max_tokens=max_tokens,
        )
        qa_chain = RetrievalQA.from_chain_type(
            llm=_llm, 
            chain_type=chain_type, 
            retriever=vectordb.as_retriever(),
        )
        with get_openai_callback() as cb:
            response = qa_chain.invoke(prompt)
            result = response.get("result")
            dispute_letter_logger.info(
                f"----- Number of tokens used by the vectordb: {cb.total_tokens} -----"
            )
            vectordb_tokens_dict = {
                "completion_tokens": cb.completion_tokens,
                "prompt_tokens": cb.prompt_tokens,
                "total_tokens": cb.total_tokens,
                }
            updated_tokens_dict = self.tokens_counter.count_openai_tokens(
                response_tokens_dict=vectordb_tokens_dict,
                complete_tokens_dict=tokens_dict
            )
        return result, updated_tokens_dict


if __name__ == "__main__":
    

    from app.config import QDRANTVECTORDBCONFIG

    vectordb_obj = QDrantVectorDB()
    aws_openai_key = OpenAIAPIKey()

    # documents = vectordb_obj._get_documents(folder_path="./resources/FCRA Disputing Statutes - AIIDPRO/")
    # vectordb = vectordb_obj._update_vectordb_with_documents(
    #     documents=documents,
    #     vectordb_storage=QDRANTVECTORDBCONFIG.ON_DISK_STORAGE,
    #     collection_name=QDRANTVECTORDBCONFIG.FCRA_STATUTES_WITHOUT_616_617_COLLECTION,
    #     vectordb_disk_location=f"{QDRANTVECTORDBCONFIG.VECTORDB_LOCAL_STORAGE_PATH}{QDRANTVECTORDBCONFIG.FCRA_STATUTES_WITHOUT_616_617_COLLECTION}/"
    # )
    
    # vectordb.client.close()

    vectordb = vectordb_obj._select_vectordb(
        vectordb_storage=QDRANTVECTORDBCONFIG.ON_DISK_STORAGE,
        collection_name=QDRANTVECTORDBCONFIG.FCRA_STATUTES_WITH_616_617_COLLECTION,
        vectordb_disk_location=f"{QDRANTVECTORDBCONFIG.VECTORDB_LOCAL_STORAGE_PATH}{QDRANTVECTORDBCONFIG.FCRA_STATUTES_WITH_616_617_COLLECTION}/"
    )

    query = "Does the documents you have access to contain information about FCRA Statutes 617 (Civil liability for negligent noncompliance) and if yes, can you tell me some information about them from the documents you have access to. Do not add anything else"

    response, tokens_dict = (vectordb_obj.query_from_vectordb(
        prompt=query,
        vectordb=vectordb,
        chain_type="stuff",
        tokens_dict={}
    ))
    print(response)




