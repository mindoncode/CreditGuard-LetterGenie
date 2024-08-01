from app.utils.langchain_utils.vectordb import QDrantVectorDB
from app.config import QDRANTVECTORDBCONFIG
from app.utils.prompts import (
    FCRAStatutesPrompt, 
    IntroSectionPrompt, 
    UserInstructionsPrompt, 
    AssertivenessEscalationPrompt,
    EnclosuresClosingPrompt,
    DisputeLetterSubjectPrompt
)
from app.utils.user_details_processing import ProcessUserDetails
from app.utils.langchain_utils.llms import OpenAILLM
from app.utils.log import dispute_letter_logger


class CreateDisputeLetterSections:

    def __init__(self) -> None:
        self.vectordb_obj = QDrantVectorDB()
        self.intro_prompt_creator = IntroSectionPrompt()
        self.fcra_statute_prompt_creator = FCRAStatutesPrompt()
        self.user_instructions_prompt_creator = UserInstructionsPrompt()
        self.user_details_processor = ProcessUserDetails()
        self.assertive_escalation_prompt_creator = AssertivenessEscalationPrompt()
        self.enclosures_closing_prompt_creator = EnclosuresClosingPrompt()
        self.dispute_letter_subject_prompt_creator = DisputeLetterSubjectPrompt()
        self.openai_llm = OpenAILLM()

    def _replace_uncode_characters(self, original_text: str):
        r"""This function is used to replace the instances of any unicode characters that come due to LLM Parsing issues for different characters"""
        return original_text.replace("\u00a7", "§").replace("\u201c", '"').replace("\u201d", '"')

    def create_greetings_and_intro_section(
        self, 
        *,
        user_details: dict,
        tokens_dict: dict,
        temperature_greetings_and_intro: float = 0.3,
    ):
        greetings_and_intro_prompt=self.intro_prompt_creator.create_greetings_and_intro_prompt(user_details=user_details)
    
        greetings_and_intro_section, updated_tokens_dict = self.openai_llm.query_from_openai(
            prompt=greetings_and_intro_prompt,
            temperature_openai_query=temperature_greetings_and_intro,
            tokens_dict=tokens_dict
        )
        greetings_and_intro_section = self._replace_uncode_characters(original_text=greetings_and_intro_section)
        dispute_letter_logger.debug(
            f"----- here is the greeting and intro: {greetings_and_intro_section} -----"
        )
        return greetings_and_intro_section, updated_tokens_dict

    def create_relevant_fcra_statutes_section(
        self,
        *,
        user_details: dict,
        letter_number: int,
        greetings_and_intro_section: str,
        tier_plan: str,
        tokens_dict: dict,
        temperature_relevant_fcra_statutes: float = 0.3,
        ):
        if 6 < letter_number <= 8:
            fcra_statutes_collection = QDRANTVECTORDBCONFIG.FCRA_STATUTES_WITH_616_617_COLLECTION
        else:
            fcra_statutes_collection = QDRANTVECTORDBCONFIG.FCRA_STATUTES_WITHOUT_616_617_COLLECTION

        fcra_statutes_collection_location = f"{QDRANTVECTORDBCONFIG.VECTORDB_LOCAL_STORAGE_PATH}{fcra_statutes_collection}/"
        vectordb = self.vectordb_obj._select_vectordb(
            collection_name=fcra_statutes_collection,
            vectordb_storage=QDRANTVECTORDBCONFIG.ON_DISK_STORAGE,
            vectordb_disk_location=fcra_statutes_collection_location
        )
        relevant_fcra_statutes_prompt = self.fcra_statute_prompt_creator.get_fcra_statutes_prompt(
                greetings_and_intro=greetings_and_intro_section,
                user_details=user_details,
                tier_plan=tier_plan,
                letter_number=letter_number,
            )
        relevant_fcra_statutes_section, updated_tokens_dict = self.vectordb_obj.query_from_vectordb(
            prompt=relevant_fcra_statutes_prompt,
            vectordb=vectordb,
            chain_type="stuff",
            tokens_dict=tokens_dict,
            temperature_query_from_vectordb=temperature_relevant_fcra_statutes
        )
        relevant_fcra_statutes_section = self._replace_uncode_characters(original_text=relevant_fcra_statutes_section)
        dispute_letter_logger.debug(
            f"----- here is the fcra statutes section: {relevant_fcra_statutes_section} -----"
        )
        return relevant_fcra_statutes_section, updated_tokens_dict

    def create_user_instructions_sections(
        self,
        *,
        accounts_info,
        tier_plan: str,
        current_dispute_letter: str,
        tokens_dict: dict,
        temperature_user_instructions: float = 0.3,
        ):
        user_instructions_prompt = self.user_instructions_prompt_creator.get_user_instructions_prompt(
            current_dispute_letter=current_dispute_letter,
            account_info=accounts_info,
            tier_plan=tier_plan,
        )
        user_instructions_response, updated_tokens_dict = self.openai_llm.query_from_openai(
            prompt=user_instructions_prompt,
            temperature_openai_query=temperature_user_instructions,
            tokens_dict=tokens_dict
        )
        user_instructions_response = self._replace_uncode_characters(original_text=user_instructions_response)
        
        return user_instructions_response, updated_tokens_dict

    def create_assertiveness_escalation_section(
        self,
        *,
        current_dispute_letter: str,
        tokens_dict: dict,
        temperature_assertiveness_escalation: float = 0.3
    ):
        assertiveness_escalation_prompt = self.assertive_escalation_prompt_creator.get_assertiveness_escalation_prompt(current_dispute_letter=current_dispute_letter)
        
        assertiveness_escalation_section, updated_tokens_dict = self.openai_llm.query_from_openai(
            prompt=assertiveness_escalation_prompt, 
            temperature_openai_query=temperature_assertiveness_escalation,
            tokens_dict=tokens_dict
        )
        assertiveness_escalation_section = self._replace_uncode_characters(original_text=assertiveness_escalation_section)
        dispute_letter_logger.debug(
            f"----- here is the assetiveness escalation section: {assertiveness_escalation_section} -----"
        )
        return assertiveness_escalation_section, updated_tokens_dict

    def create_enclosures_and_closing_section(
        self,
        *,
        telephone_number: int|str,
        user_documents: list[str],
        letter_number: int,
        tokens_dict: dict,
        tier_plan: str,
        temperture_enclosures_and_closing: float = 0.3,
        ):
        enclosures_and_closing_prompt = self.enclosures_closing_prompt_creator.get_enclosures_and_closing_prompt(
            telephone_number=telephone_number,
            user_documents=user_documents,
            letter_number=letter_number,
            tier_plan=tier_plan,
        )
        enclosures_and_closing_section, updated_tokens_dict = self.openai_llm.query_from_openai(
            prompt=enclosures_and_closing_prompt,
            temperature_openai_query=temperture_enclosures_and_closing,
            tokens_dict=tokens_dict
        )
        enclosures_and_closing_section = self._replace_uncode_characters(original_text=enclosures_and_closing_section)
        dispute_letter_logger.debug(
            f"----- here is the enclosures and closing section: {enclosures_and_closing_section} -----"
        )
        return enclosures_and_closing_section, updated_tokens_dict

    def create_dispute_letter_subject(
        self,
        relevant_fcra_statutes_section: str,
        temperature_dispute_letter_subject: float = 0.3
    ):
        dispute_letter_subject_prompt = self.dispute_letter_subject_prompt_creator.create_dispute_letter_subject_prompt()
        query = f"""
                Here is the main body portion:
                {relevant_fcra_statutes_section}
            """
        response = self.openai_llm.query_from_openai_using_json_parser(
            parser=self.dispute_letter_subject_prompt_creator.parser,
            query=query,
            prompt=dispute_letter_subject_prompt,
            temperature_openai_query=temperature_dispute_letter_subject,
            max_tokens=50
        )
        dispute_letter_subject = response.get("subject")
        dispute_letter_subject = self._replace_uncode_characters(original_text=dispute_letter_subject)
        dispute_letter_logger.debug(
            f"----- here is the dispute letter subject: {dispute_letter_subject} -----"
        )
        return dispute_letter_subject


if __name__ == "__main__":
    obj = CreateDisputeLetterSections()
    relevant_fcra_statutes_section = """Following my previous communications dated 09/20/2023 and 11/13/2023, I have yet to receive satisfactory resolution or acknowledgment of the discrepancies identified in my credit report. This letter serves as a formal demand for immediate correction of these inaccuracies, specifically the Incorrect Creditor Listed and an Inaccurate 30-Day Late Report. It is imperative that these corrections are made promptly to reflect the true state of my financial records.

Regarding the Incorrect Creditor Listed, according to § 623(a)(2) [15 U.S.C. § 1681s-2(a)(2)], it is the duty of furnishers of information to provide accurate creditor details to the credit reporting agencies (CRAs). The failure to comply with this requirement has resulted in incorrect information appearing on my credit report, which is misleading and damaging to my financial reputation.

Furthermore, the Inaccurate 30-Day Late Report is a clear violation of § 623(a)(1) [15 U.S.C. § 1681s-2(a)(1)], which mandates furnishers to report precise payment histories. This inaccuracy suggests a delinquency that never occurred, thus unjustly impacting my credit score.

Given these circumstances, I am invoking my rights under the Fair Credit Reporting Act (FCRA), specifically citing sections 616 and 617 [15 U.S.C. §§ 1681n and 1681o], which address legal liabilities for willful and negligent noncompliance respectively by CRAs. It is concerning that despite multiple previous attempts to rectify these inaccuracies, your agency has not taken the necessary actions, which might constitute a willful neglect of FCRA obligations.

As per my rights under the FCRA, I demand that these issues be investigated and resolved within one business week from the date of this letter. Failure to comply and correct these errors may compel me to pursue further legal action to enforce my rights and seek any damages for which I may be eligible under the FCRA.

Please take immediate action to review and correct the disputed items and ensure such errors are not repeated in the future. I expect a written confirmation of the corrections once they have been made, along with an updated copy of my credit report. I trust your compliance with these legal and procedural requests will be swift and thorough.
"""

    tokens_dict = {}
    
    dispute_letter_subject = obj.create_dispute_letter_subject(
        relevant_fcra_statutes_section=relevant_fcra_statutes_section,
        temperature_dispute_letter_subject=0.3,
    )
    print(dispute_letter_subject)
    print("="*100)





