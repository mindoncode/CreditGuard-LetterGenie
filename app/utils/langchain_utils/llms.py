from langchain_core.prompt_values import PromptValue
from langchain_openai import ChatOpenAI
from app.utils.aws_resources.parameter_store import OpenAIAPIKey
from app.utils.langchain_utils.count_tokens import CountLLMTokens
from langchain_core.output_parsers import JsonOutputParser
from app.config import OPENAICONFIG
from app.utils.log import dispute_letter_logger
from langchain_core.prompts import PromptTemplate


class OpenAILLM:
    def __init__(self) -> None:

        self.tokens_counter = CountLLMTokens()
        aws_openai_key = OpenAIAPIKey()
        self.OPENAI_API_KEY = aws_openai_key.get_openai_api_key()
        self.output_parser = JsonOutputParser() 


    def query_from_openai(
        self, 
        prompt: PromptValue, 
        temperature_openai_query: float,
        tokens_dict: dict,
        gpt_model: str = OPENAICONFIG.GPT4_TURBO_MODEL
    ):
        llm = ChatOpenAI(
            openai_api_key=self.OPENAI_API_KEY,
            temperature=temperature_openai_query,
            model=gpt_model,   
        )
        response = llm.invoke(prompt)
        response_tokens_dict = response.response_metadata["token_usage"] 
        updated_tokens_dict = self.tokens_counter.count_openai_tokens(
            response_tokens_dict=response_tokens_dict, 
            complete_tokens_dict=tokens_dict
        )
        dispute_letter_logger.info(
            f"----- Tokens used: {response_tokens_dict} -----"
        )
        
        return response.content, updated_tokens_dict

    def query_from_openai_using_json_parser(
        self,
        query: str,
        prompt: PromptTemplate,
        parser,
        temperature_openai_query: float,
        max_tokens: int = 3000,
        gpt_model: str = OPENAICONFIG.GPT4_TURBO_MODEL,
        ):
        llm = ChatOpenAI(
            openai_api_key=self.OPENAI_API_KEY,
            temperature=temperature_openai_query,
            model=gpt_model,   
            max_tokens=max_tokens,
        )
        chain = prompt | llm | parser

        response = chain.invoke({"query": query})
        return response

        

if __name__ == "__main__":
    obj = OpenAILLM()
    from app.utils.prompts import DisputeLetterSubjectPrompt

    prompt_creator = DisputeLetterSubjectPrompt()
    parser = prompt_creator.parser

    relevant_fcra_statutes_section = """Upon further review and in light of the additional context provided, I am compelled to reinforce my demand for a more rigorous and transparent investigation into the inaccuracies reported in my credit file. As previously mentioned, the unresolved issues include unauthorized accounts, incorrect account statuses, outdated information, duplicate accounts, and unauthorized inquiries. These inaccuracies not only undermine my financial integrity but also violate my rights under the Fair Credit Reporting Act (FCRA).
Firstly, concerning the unauthorized accounts and inquiries, I invoke my rights under FCRA Section 609(e)(1)(a) and Section 605B [15 U.S.C. § 1681c-2]. I demand that these items be blocked from my report within four business days as stipulated, following the provision of appropriate proof of identity theft which I have previously submitted. The failure to promptly block this information as required suggests a serious oversight and non-compliance with federal law.
Regarding the incorrect account statuses and the presence of outdated information, I reference FCRA Section 611(a)(5)(A)(i) [15 U.S.C. § 1681i], which mandates that any information found to be inaccurate, incomplete, or unverifiable after a reinvestigation must be promptly deleted or modified. It is evident from the persistence of these errors that a thorough reinvestigation, as defined by the statute, has not been conducted. I demand a comprehensive reinvestigation of these items, with a detailed report of the methods used, including the physical verification of relevant documents, rather than reliance on automated systems such as e-OSCAR.
Additionally, the presence of duplicate accounts must be addressed under the same statute, FCRA Section 611(a)(1)(A), which requires that a reasonable reinvestigation be conducted to determine the accuracy of disputed information. The continued reporting of these duplicates indicates that previous investigations were inadequate or neglected.
In light of these issues, I formally request:
1. A complete and immediate blocking of the unauthorized accounts and inquiries as per FCRA Section 605B.
2. A detailed and transparent reinvestigation of the incorrect account statuses, outdated information, and duplicate accounts as mandated by FCRA Section 611(a)(5)(A)(i) and Section 611(a)(1)(A). This should include physical verification of documents and a comprehensive report on the methods used.
3. Immediate correction of all inaccuracies identified during the reinvestigation, including deletion or modification of the disputed information from my credit file.
Your prompt and thorough attention to these matters is not only crucial for rectifying my credit report but also necessary for compliance with the legal obligations set forth by the FCRA. I expect all actions taken to be fully compliant with the timelines and procedures specified by federal law, and I anticipate a written confirmation of each action taken in response to this letter. Failure to adequately address these discrepancies may compel me to seek further legal recourse to protect my rights."""
    query = f"""
        Here is the main body portion:
        {relevant_fcra_statutes_section}
    """

    prompt = prompt_creator.create_dispute_letter_subject_prompt()

    subject = obj.query_from_openai_using_json_parser(
        query=query,
        prompt=prompt,
        parser=parser,
        temperature_openai_query=0.7
    )
    print(subject)

