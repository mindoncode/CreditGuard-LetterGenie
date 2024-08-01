import re
from app.utils.prompts import ToneChangePrompt
from app.utils.langchain_utils.llms import OpenAILLM
from app.config import DISPUTELETTERCONFIG
from app.utils.log import dispute_letter_logger


class ChangeDisputeLetterTone:
    def __init__(self) -> None:
        self.tone_change_prompt_creator = ToneChangePrompt()
        self.openai_llm = OpenAILLM()
        
    def _sections_for_tone_change(self, section_name: str):
        user_instructions_pattern = r'^user_instructions_\d+$'  # ^ and $ ensure entire string matches pattern
        if section_name == "greetings_and_intro_section":
            return True
        elif bool(re.match(user_instructions_pattern, section_name)):
            return True
        else:
            return False

    def change_section_tone(
        self,
        tone: str, 
        dispute_letter_section_dict: dict[str, str],
        tier_plan: str,
        tokens_dict: dict = {}, 
    ):
        modified_dispute_letter_section_dict = dispute_letter_section_dict
        for section_name, section_content in modified_dispute_letter_section_dict.items():
            if self._sections_for_tone_change(section_name=section_name):
                dispute_letter_logger.info(
                    f"----- Modifying tone for {section_name} -----"
                )
                tone_change_prompt = self.tone_change_prompt_creator.get_tone_change_prompt(
                    tone=tone,
                    dispute_letter_section_dict={
                        section_name: section_content
                    },
                    tier_plan=tier_plan
                )

                modified_dispute_letter_section, updated_tokens_dict = self.openai_llm.query_from_openai(
                    prompt=tone_change_prompt,
                    temperature_openai_query=DISPUTELETTERCONFIG.TEMPERATURE_TONE_CHANGE,
                    tokens_dict=tokens_dict
                )
                dispute_letter_logger.debug(
                    f"----- Here is the tone changed article with tone: {tone}:\n{modified_dispute_letter_section} -----"
                )
                modified_dispute_letter_section_dict[section_name] = modified_dispute_letter_section

        return modified_dispute_letter_section_dict, updated_tokens_dict


if __name__ == "__main__":
    import json
    from pprint import pprint
    tone_changer = ChangeDisputeLetterTone()

    tone = "casual"
    tokens_dict = {}
    tier_plan = "top-tier"
    with open("./app/others/dispute_letter_by_sections.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    body = data["body"]

    body_dict = json.loads(body)

    dispute_letter_sections_dict = body_dict["dispute_letter_sections_dict"]
    
    modified_dispute_letter_section_dict, updated_tokens_dict = tone_changer.change_section_tone(
        tone=tone,
        tokens_dict=tokens_dict, 
        dispute_letter_section_dict=dispute_letter_sections_dict,
        tier_plan=tier_plan
    )
    # print(modified_dispute_letter_section_dict)
    print(updated_tokens_dict)

"""Dear Sir or Madam:

Thank you for addressing this urgent matter. My name is Johnny A Cummings, and I am writing to dispute several inaccuracies that continue to negatively impact my financial well-being and credit reputation. 
Despite my previous correspondence on 09/20/2023 and 11/13/2023, the issues of an Incorrect Balance Reported and Identity Theft remain unresolved on my credit report. These inaccuracies are not only detrimental to my financial health but also cause significant 
personal distress and potential legal ramifications for me. I urge your immediate attention to rectify these errors to uphold the integrity of your reporting processes and comply with the Fair Credit Reporting Act (FCRA)."""







