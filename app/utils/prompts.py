from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.prompt_values import PromptValue
from app.utils.user_details_processing import ProcessUserDetails
from app.utils.langchain_utils.json_enforcers import Subject
from app.config import DISPUTELETTERCONFIG
from app.utils.log import dispute_letter_logger
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
from app.resources.samples import DisputeLetterSamples


class DisputeLetterSubjectPrompt:
    def __init__(self) -> None:
        # Set up a parser + inject instructions into the prompt template.
        self.parser = JsonOutputParser(pydantic_object=Subject)


    def create_dispute_letter_subject_prompt(
        self,
        ) -> PromptTemplate:

        system_message_template = f"""Imagine you are a user who needs to formulate ONLY the subject for a dispute letter to a credit bureau based on its main body portion

            The subject should only consist of a few words and should be based on the main body portion provided to you.
 
            You are provided with samples that contain the subject and their relevant main body portions. Leverage them to understand the creation of the subject line with the relevant FCRA Statute based on the content and issues stated in the main body portion.
            The structure and format should be same to the provided samples.
            Here are the provided samples:
            {DisputeLetterSamples.DISPUTE_LETTER_SUBJECT}

            Since the letter is a legal one, accuracy of the information is of utmost importance, and hence, do not add anything that's not provided to you!    

            Make sure to include only one FCRA Statute in the subject that is the primary and general highlight of the main body portion and is already mentioned there, similar to what can be seen in the provided samples.
            The subject should only be 7-12 words long.
        """
        system_message_template += "{format_instructions}"

        # Create the prompt template
        prompt = PromptTemplate(
            template="\n{format_instructions}\n{system_message}\n{query}\n",
            input_variables=["query"],
            partial_variables={
                "format_instructions": self.parser.get_format_instructions(),
                "system_message": system_message_template,
            },
        )
        return prompt

    # def create_dispute_letter_subject_prompt(
    #     self,
    #     relevant_fcra_statutes_section: str
    # ):
    #     messages = [
    #         SystemMessagePromptTemplate.from_template( 
    #             """Imagine you are a user who needs to formulate the subject ONLY for a dispute letter to a credit bureau based on its main body portion"""
    #         ),
    #         SystemMessagePromptTemplate.from_template(
    #             f"""The subject should only consist of a few words and should be based on the main body portion provided to you.
    #             """
    #         ),
    #         SystemMessagePromptTemplate.from_template(
    #             """Since the letter is a legal one, accuracy of the information is of utmost importance, and hence, do not add anything that's not provided to you!"""
    #         ),
    #         SystemMessagePromptTemplate.from_template(
    #             f"""
    #             The structure and format should be same to the provided samples. 
    #             You are provided with samples that contain the subject and their relevant main body portions. Leverage them to understand the creation of the subject line with the relevant FCRA Statute based on the content and issues stated in the main body portion.
    #             Here are the provided samples:
    #             {DisputeLetterSamples.DISPUTE_LETTER_SUBJECT}
    #             """
    #         ),
    #         SystemMessagePromptTemplate.from_template(
    #             """Make sure to include only one and the main FCRA Statute that has already been mentioned in the main body portion."""
    #         ),
    #         SystemMessagePromptTemplate.from_template(
    #             """You must respond in valid JSON format with the following structure:
    #             {{
    #             "Subject": "The subject for the dispute letter"
    #             }}"""
    #         )
    #         ,
    #         HumanMessagePromptTemplate.from_template(
    #             f"""
    #             Here is the main body portion:
    #             {relevant_fcra_statutes_section}
    #             """
    #         )
    #     ]
    #     prompt = ChatPromptTemplate.from_messages(messages).format_prompt()
    #     return prompt


class IntroSectionPrompt:
    def __init__(self) -> None:
        self.user_details_processor = ProcessUserDetails()

    def _create_user_details_string(self, user_details: dict):
        user_details_string = ""
        for key, value in user_details.items():
            if key == "dates":
                value = value[-2:] #Putting only the last 2 dates
            elif key == "user_notes":
                continue
            user_details_string += f"{key}: {value}\n"
        dispute_letter_logger.debug(
            f"----- Here is the user details string: {user_details_string}"
        )
        return user_details_string
    
    def _first_letter_prompt_addition(self):
        return SystemMessagePromptTemplate.from_template(
            """This is your first time sending a dispute letter to the bureau and so for now, you only have to generate a polite yet firm introduction paragraph only that can be later added to a complete letter later,
            without any closing phrases, requesting a basic investigation into incorrect personal information and unrecognized accounts on your credit report, It should express the urgency and the potential financial 
            harm caused by these inaccuracies."""
        )

    def _second_letter_prompt_addition(self):
        return SystemMessagePromptTemplate.from_template(
            """This is your second time sending a dispute letter to the bureau and so for now, generate a polite yet firm introduction paragraph only that can be later added to a complete letter later,
            without any closing phrasesrequesting a basic investigation into incorrect personal information and unrecognized accounts on your credit report, It should express the urgency and 
            the potential financial harm caused by these inaccuracies."""
        )

    def _second_round_prompt_addition(self):
        return SystemMessagePromptTemplate.from_template(
            """You have already sent a dispute letter more than twice (dates of the last 2 times are mentioned) and no adequate action or response was given by the bureau and so, you need to be more assertive and should
            escalate the dispute by highlighting the inadequacy of the credit bureau's initial investigation in your introduction paragraph. 
            Incorporate a demand for physical document verification and detailed investigation methods."""
        )
    
    def _third_round_prompt_addition(self):
        return SystemMessagePromptTemplate.from_template(
            """The bureau has been extremely unhelpful in solving your issue. You have now sent them a letter more than 5 times already (dates of the last 2 times are mentioned) and so, your tone for this 
            needs to be highly assertive that warns of potential legal actions due to willful or negligent non-compliance by the credit bureau. Following the instructions, Write just the introduction paragraph 
            that can be later added to a complete, without any closing phrases """
            # and demands a final review of the disputed items.  """    
        )
    
    def _select_additional_prompt(self, rounds: str):
        """This function is used to select the additional prompt for the greetings and introduction section of the dispute letter based on the round of letters
        We have different prompts for 1st and 2nd letters somewhat since the LLM sometimes starts to write a complete letter format for the first time"""

        if rounds == "first_letter":
            additional_prompt = self._first_letter_prompt_addition()
        elif rounds == "second_letter":
            additional_prompt = self._second_letter_prompt_addition()
        elif rounds == "second_round":
            additional_prompt = self._second_round_prompt_addition()
        elif rounds == "third_round":
            additional_prompt = self._third_round_prompt_addition()
        
        return additional_prompt

    def create_greetings_and_intro_prompt(self, user_details: dict):
        
        rounds = self.user_details_processor.get_letter_rounds(
            user_details=user_details
        )
        # Create a shallow copy of the original dictionary
        user_details_copy = user_details.copy()

        if user_details_copy.get("user_notes"):
            # Removing user_notes from introduction prompts
            del user_details_copy["user_notes"]

        messages = [
            SystemMessagePromptTemplate.from_template(
                "Imagine you are a user who needs to formulate ONLY an introduction paragraph for a dispute letter regarding inaccuracies in your credit report."
            ),
            SystemMessagePromptTemplate.from_template(
                """You are acting as yourself, a user, not a legal advisor. You have knowledge of consumer credit reporting and understand your rights under the FCRA (Fair Credit Reporting Act). 
                Your task is to directly write a compelling opening paragraph only for a dispute letter to a credit bureau, addressing the inaccuracies/issues in your report."""
            ),
            self._select_additional_prompt(rounds=rounds)
            ,
            SystemMessagePromptTemplate.from_template(
                """Your goal is to state clearly the request for cooperation, introduce yourself, summarize the dispute issues succinctly—including specific dates and types of discrepancies/issues
                on your credit report and note the negative impact these inaccuracies continue to have on your life (the order of the previous mentioned can be changed)."""
            ),
            SystemMessagePromptTemplate.from_template(
                """Maintain a professional yet assertive tone throughout your introduction. Start by addressing the recipient respectfully, like 'Hello Sir or Madam:' or 'Dear Sir or Madam:' or some formal greeting, 
                followed by the body of your detailed introduction."""
            ),
            SystemMessagePromptTemplate.from_template(
                """Ensure that factual details such as your name, the exact dates of your correspondence, and the explicit types of credit discrepancies are clearly mentioned in your draft. 
                Use all given data precisely and ensure not to introduce unrelated issues or demands. The content should be focused solely on the issues stated. Since the letter is a legal one,
                accuracy of the information is of utmost importance and hence, do not add any thing that's not provided to you!"""
            ),
            SystemMessagePromptTemplate.from_template(
                """Create an introduction paragraph that can be immediately incorporated into the final dispute letter. This should only include the initiation and the main body portion 
                without any closing phrases, as the letter will continue thereafter."""
            ),
            SystemMessagePromptTemplate.from_template(
                f"""Leverage the example introduction paragraphs that you have access to understand the format and structure of the introduction portion, to help guide your formatting and tone.
                Make sure not to add anything extra other than the structure similar to the examples.
                Here are the examples introduction paragraphs:
                {DisputeLetterSamples.GREETINGS_AND_INTRO}
                """
            ),
            HumanMessagePromptTemplate.from_template(
                f"""
            Here are your details as a user that you have to replace in the final output:
            {
                self._create_user_details_string(user_details=user_details_copy)
            }
            """
            ),
            # MessagesPlaceholder(
            #     "user_details"
            # )
        ]

        prompt = ChatPromptTemplate.from_messages(messages).format_prompt() #format_prompt will take any MessagePlaceHolder attributes defined
        return prompt
        

class FCRAStatutesPrompt:
    def __init__(self) -> None:
        self.user_details_processor = ProcessUserDetails()
        self.user_notes_obj = UserNotes()

    def _create_user_details_string(self, user_details):
        user_details_string = ""
        for key, value in user_details.items():
            if key == "dates":
                value = value[-2:] #Putting only the last 2 dates
            elif key == "user_notes":
                continue
            user_details_string += f"{key}: {value}\n"
        dispute_letter_logger.debug(
            f"----- Here is the user details string: {user_details_string}"
        )
        return user_details_string

    def _first_letter_prompt_addition(self):
        return """This is your first time sending a dispute letter to the bureau and so for now, the tone for the main body portion needs to be polite yet firm that can be added to a complete letter later,
            without any closing phrases, requesting a basic investigation into the issues on your credit report, It should express the urgency and the potential financial harm caused by these inaccuracies.
            """

    def _second_letter_prompt_addition(self):
        return """This is your second time sending a dispute letter to the bureau and so for now, the tone for the main body portion needs to be polite yet firm that can be added to a complete letter later,
            without any closing phrasesrequesting a basic investigation into the issues on your credit report, It should express the urgency and 
            the potential financial harm caused by these inaccuracies."""

    def _second_round_prompt_addition(self):
        return """You have already sent a dispute letter more than twice (dates of the last 2 times are mentioned) and no adequate action or response was given by the bureau and so, you need to be more assertive and should
            escalate the dispute by highlighting the inadequacy of the credit bureau's initial investigation.
            Incorporate a demand for physical document verification and detailed investigation methods."""
    
    def _third_round_prompt_addition(self):
        return """The bureau has been extremely unhelpful in solving your issue. You have now sent them a letter more than 5 times already (dates of the last 2 times are mentioned) and so, your tone for this 
            needs to be highly assertive that warns of potential legal actions due to willful or negligent non-compliance by the credit bureau."""
            # and demands a final review of the disputed items.  """    

    
    def _select_additional_prompt(self, rounds: str):
        """This function is used to select the additional prompt for the greetings and introduction section of the dispute letter based on the round of letters
        We have different prompts for 1st and 2nd letters somewhat since the LLM sometimes starts to write a complete letter format for the first time"""

        if rounds == "first_letter":
            additional_prompt = self._first_letter_prompt_addition()
        elif rounds == "second_letter":
            additional_prompt = self._second_letter_prompt_addition()
        elif rounds == "second_round":
            additional_prompt = self._second_round_prompt_addition()
        elif rounds == "third_round":
            additional_prompt = self._third_round_prompt_addition()
        
        # print(
        #     f"----- Additional Prompt for the round to be used: {additional_prompt}"
        # )
        return additional_prompt

    def _use_616_617_statutes_prompt(self, letter_number: int):
        if 6 < letter_number <= 8:
            dispute_letter_logger.info("----- Adding prompt to use statutes 616 and 617 -----")
            return """Make sure to include the specific FCRA statutes 616 and 617 along with section symbol and legal citation to hold the credit bureaus accountable for noncompliance and willful 
            noncompliance along with other relevant statutes based on the user's issues provided."""
        else:
            return ""
        
    def _get_fcra_statutes(self, tier_plan: str):
        if tier_plan == "top-tier":
            return DisputeLetterSamples.FCRA_STATUTES_TOP_TIER_PLANS
        else:
            return DisputeLetterSamples.FCRA_STATUTES_ALL_PLANS

    def get_fcra_statutes_prompt(
        self, 
        greetings_and_intro: str,
        user_details: dict,
        tier_plan: str,
        letter_number: int,
    ):
        rounds = self.user_details_processor.get_letter_rounds(
            user_details=user_details
        )
        user_notes = user_details.get("user_notes")
        dispute_letter_logger.debug(
            f"----- here are the user notes: {user_notes}"
        )

        messages = [
            SystemMessagePromptTemplate.from_template(
                """Imagine you are a user who needs to formulate the main body portion ONLY for a dispute letter regarding inaccuracies in your credit report. Your output must only be the main body portion
                and you should NOT add any additional remarks before or after. The main body portion will directly be added in the dispute letter."""
            ),
            SystemMessagePromptTemplate.from_template(
                """You are acting as yourself, a user, not a legal advisor. You have knowledge of consumer credit reporting and understand your rights under the FCRA (Fair Credit Reporting Act).
                Your task is to write a compelling main body portion for a dispute letter to a credit bureau, elaborating on the specific discrepancies in your report and citing relevant 
                statutes for legal standing."""
            ),
            SystemMessagePromptTemplate.from_template(
                f"""Your goal is to provide detailed information about the inaccuracies in your credit report which can be found in the introduction paragraph, referencing specific statutes as per the 
                user issues provided to you. You have access to the detailed documents about all FCRA Statutes to choose from based on the issue. 
                Here are the complete FCRA Statutes:
                {self._get_fcra_statutes(tier_plan=tier_plan)}
                """
            ),
            SystemMessagePromptTemplate.from_template(
                f"""{self._select_additional_prompt(rounds=rounds)}. Maintain a professional and assertive tone throughout your main body portion. Clearly outline each discrepancy, providing any relevant dates, 
                and supporting evidence, only if provided."""
            ),
            SystemMessagePromptTemplate.from_template(
                f"""Ensure that your main body portion is focused solely on the issues stated and does not introduce unrelated matters. Use precise language and avoid ambiguity. Since the letter is a legal one,
                accuracy of the information is of utmost importance and hence, do not add any thing that's not provided to you or any other text that is not part of the main body portion in your output! Do not
                add any placeholders for any information. Never invent any information that is not provided to you.
                {self._use_616_617_statutes_prompt(letter_number=letter_number)}"""
            ),
            SystemMessagePromptTemplate.from_template(

                f"""Craft a main body portion that seamlessly follows the introduction and greeting portion of the dispute letter without any closing phrases as the rest of the portions after it will be created later on. 
                So, make sure you only create in the format similar to the provided samples so that it can directly be added to the rest of the portions.
                Your paragraphs should flow logically and transition smoothly from the introduction, without causing any duplcation or repeating informatrion that is already mentioned in the introduction. 
                Here is the introduction portion of the letter:
                {greetings_and_intro}"""
            ),
            HumanMessagePromptTemplate.from_template(
                f"""Leverage the sample main body portions you have access to in order to understand the format and structure of the main body portion, ensuring consistency and coherence in your writing.
                Make sure not to add anything extra other than the structure similar to the examples. Note that these are just samples and not the actual information about the user. The actual user detail are
                provided to you separately and you only use those:
                Here are the sample main body portions:
                {DisputeLetterSamples.RELEVANT_FCRA_STATUTES_SAMPLES}
                """
            ),
            HumanMessagePromptTemplate.from_template(
                f"""
                Here are your details as a user that you have to replace in the final output, wherever applicable:
                {
                    self._create_user_details_string(user_details=user_details)
                }
                """
            ),
            # MessagesPlaceholder(
            #     "user_details"
            # )
        ]
        if user_notes:
            messages.append(
                self.user_notes_obj.user_notes_prompt(user_notes=user_notes)
            )
        prompt = ChatPromptTemplate.from_messages(messages).format_prompt().to_string() #format_prompt will take any MessagePlaceHolder attributes defined
        return prompt


class UserInstructionsPrompt:
    
    def __init__(self) -> None:    
        self.user_details_processor = ProcessUserDetails()
        self._fcra_statutes = FCRAStatutesPrompt()

    def _limit_block_word_usage(self):
        """This funciton adds a sentence to the prompt to not use the word 'block' whenever we don't have the top-tier plan user"""
        return "Make sure not to include the specific word 'block/blocks' but its alternatives like removal/remove in your output as it's not allowed for this paragraph for legal reasons!"

    def get_user_instructions_prompt(
        self, 
        current_dispute_letter: str, 
        account_info: dict, 
        tier_plan: str
    ):  
        messages = [
            SystemMessagePromptTemplate.from_template(
                """Imagine you are a user who needs to formulate a single credit report agency instructions paragraph ONLY for a dispute letter regarding inaccuracies in your credit report and the required action. 
                The paragraph should be concise and follow the tone and structure of the provided samples."""
            ),
            SystemMessagePromptTemplate.from_template(
                """You are acting as yourself, a user, not a legal advisor. You have knowledge of consumer credit reporting and understand your rights under the FCRA (Fair Credit Reporting Act). 
                Your task is to directly create a credit report agency instructions paragraph based on the dispute issues regarding the specific account details, for a dispute letter to a credit bureau, mentioning the specific 
                discrepancies in your report and demanding actions to be taken."""
            ),
            SystemMessagePromptTemplate.from_template(
                f"""Your goal is to form the required action regarding the mentioned issues in the user account. User will mention the action they want to be taken, and you will have to include that in this paragraph 
                and also mention the relevant FCRA Statute(s) from the provided FCRA Statutes.
                Here are the complete FCRA Statutes in case you need information about a specific statute:
                {self._fcra_statutes._get_fcra_statutes(tier_plan=tier_plan)}"""
            ),
            SystemMessagePromptTemplate.from_template(
                f"""
                Here is the previous written portion of the dispute letter that you can see for the specific details about user's issues and discrepancies in their credit reports:
                {current_dispute_letter}
                """
            ),
            SystemMessagePromptTemplate.from_template(
                f"""Since the letter is a legal one, accuracy of the information is of utmost importance, and hence, do not add anything that's not provided to you!
                {self._limit_block_word_usage() if tier_plan==DISPUTELETTERCONFIG.GENERAL_PLAN else ""}"""
            ),
            SystemMessagePromptTemplate.from_template(
                f"""The credit report agency instructions paragraph should be a standalone paragraph, following the structure and length of the provided samples. 
                The opening of your paragraph is a declarative statement expressing assertion. Make sure not to add anything extra other than the structure similar to the examples.
                Here are the provided samples:
                {DisputeLetterSamples.USER_INSTRUCTIONS_TOP_TIER_PLANS if tier_plan==DISPUTELETTERCONFIG.TOP_TIER_PLAN else DisputeLetterSamples.USER_INSTRUCTIONS_ALL_PLANS}"""
            ),
            HumanMessagePromptTemplate.from_template(
                f"""Here are the user details for the account for which the credit report agency instructions paragraph needs to be written:
                User Notes: {account_info["user_notes"]},
                List of issues: {account_info["list_of_issues"]}
                """
            )
        ]
        prompt = ChatPromptTemplate.from_messages(messages).format_prompt() #format_prompt will take any MessagePlaceHolder attributes defined
        return prompt


class AssertivenessEscalationPrompt:
    def __init__(self) -> None:
        pass

    def _top_tier_prompt_addition(self):
        return "You can also mention about the relevant FCRA statute as per the previous written portion of the dispute letter, following format of the samples."

    def get_assertiveness_escalation_prompt(
        self, 
        current_dispute_letter: str, 
    ):

        messages = [
            SystemMessagePromptTemplate.from_template( 
                """Imagine you are a user who needs to formulate a assertiveness escalation pre-conclusion paragraph ONLY for a dispute letter regarding inaccuracies in your credit report and the required action. 
                The paragraph should be concise and follow the tone and structure of the provided samples.
                """ 
            ), 
            SystemMessagePromptTemplate.from_template( 
                """You are acting as yourself, a user, not a legal advisor. You have knowledge of consumer credit reporting and understand your rights under the FCRA (Fair Credit Reporting Act). 
                Your task is to directly write assertiveness escalation pre-conclusion paragraph based on the dispute issues regarding the specific account details, for a dispute letter to a credit bureau.
                """ 
            ),
            SystemMessagePromptTemplate.from_template( 
                f"""Your goal is to form the assertiveness escalation pre-conclusion paragraph that has the following format and details mentioned in it: You clarify
                to the bureau that you didn't make or authorize the listed transactions or actions (based on the issues in your credit report).
                Then include the numbered points for certification/affirmation/attestation where you formally cerity the validy of your dispute claims that are:
                (1) error; (2) on the basis of a material misrepresentation of fact relevant to the removal requests; and (3) I have not obtained possession of goods, services, and/or money as a result of the removal requests.
                You can also mention about the relevant FCRA statute as per the previous written portion of the dispute letter, following format of the samples."""
            ),
            SystemMessagePromptTemplate.from_template( 
                f""" Here is the previous written portion of the dispute letter that you can see for the specific details about user's issues and discrepancies in their credit reports: {current_dispute_letter} 
                """ 
            ),
            SystemMessagePromptTemplate.from_template( 
                """Since the letter is a legal one, accuracy of the information is of utmost importance, and hence, do not add any information that's not provided to you!
                """ 
            ),
            SystemMessagePromptTemplate.from_template( 
                f"""The credit report agency instructions paragraph should be a standalone paragraph, following the structure and length of the provided samples. 
                The structure and format should be same to the provided samples. The opening of your paragraph MUST follow the openings of the samples you have access to. 
                Make sure not to add anything extra other than the structure similar to the examples.
                Here are the provided samples:
                {DisputeLetterSamples.ASSERTIVENESS_ESCALATION_TOP_TIER}
                """ 
            ),
            ]
        prompt = ChatPromptTemplate.from_messages(messages).format_prompt() #format_prompt will take any MessagePlaceHolder attributes defined
        return prompt


class EnclosuresClosingPrompt:
    def __init__(self) -> None:
        pass

    def _first_letter_fraud_alert_addition(self):
        return SystemMessagePromptTemplate.from_template(
            """Make sure to add a request for adding fraud alert to the credit report in your enclosures portion."""
        )

    def get_enclosures_and_closing_prompt(
        self, 
        telephone_number,
        user_documents: list,
        letter_number: int,
        tier_plan: str,
    ):
        messages = [
            SystemMessagePromptTemplate.from_template( 
                """Imagine you are a user who needs to formulate the enclosures portion ONLY for a dispute letter regarding inaccuracies in your credit report and the required action. 
                The portion should be concise and follow the tone and structure of the provided samples."""
            ),
            SystemMessagePromptTemplate.from_template(
                """You are acting as yourself, a user, not a legal advisor. You have knowledge of consumer credit reporting and understand your rights under the FCRA (Fair Credit Reporting Act). 
                Your task is to directly write enclosures portion based on the dispute issues regarding the specific account details, for a dispute letter to a credit bureau."""
            ),
            SystemMessagePromptTemplate.from_template(
                f"""Enumerate the user documents provided to you below (and not from the samples), included as enclosures, ensuring each item is clearly listed as a numbered list. Conclude the letter with a polite expression of appreciation for the CRA's cooperation.
                Mention the user's telephone number (if provided) and add a final closing sentence similar to the provided samples.
                The output must be a single portion that will be added later to the complete dispute letter.
                """
            ),
            SystemMessagePromptTemplate.from_template(
                """
                The enclosures portion is the part of a dispute letter where the rest of the portions before and after it will be created later on. 
                So, make sure you only create in the format similar to the provided samples so that it can directly be added to the rest of the portions. Create one portion with proper flow and seamless connection in the output"""
            ),
            SystemMessagePromptTemplate.from_template(
                """Since the letter is a legal one, accuracy of the information is of utmost importance, and hence, do not add anything that's not provided to you! And ensure that there is not a duplication of any information
                within the enclosures portion. """
            ),
            SystemMessagePromptTemplate.from_template(
                f"""
                The structure and format should be same to the provided samples. The opening of your enclosures portion MUST follow the openings of the samples you have access to. 
                Make sure not to add anything extra other than the structure similar to the examples.
                Here are the provided samples:
                {DisputeLetterSamples.ENCLOSURES_AND_CLOSING}
                """
            ),
            SystemMessagePromptTemplate.from_template(
                """Remember that the documents mentioned in the samples are an example and not the real documents of the user. The real documents that you should mention in the output
                are provided to you."""
            ),
            HumanMessagePromptTemplate.from_template(
                f"""
                Here are the user details:
                Telephone Number: {telephone_number},
                Here are the user provided documents:
                User Documents: {user_documents}
                """
            )
        ]
        
        if letter_number == 1 and tier_plan == DISPUTELETTERCONFIG.TOP_TIER_PLAN:
            
            _additional_prompt = self._first_letter_fraud_alert_addition()
            messages.insert(4, _additional_prompt)
            
    
        prompt = ChatPromptTemplate.from_messages(messages).format_prompt() #format_prompt will take any MessagePlaceHolder attributes defined
        return prompt


class UserNotes:
    def __init__(self) -> None:
        pass

    def user_notes_prompt(self, user_notes: str):
        return HumanMessagePromptTemplate.from_template(
            f"""
        The user has provided the following notes which needs to be mentioned wherever applicable:
        {user_notes}.
        Do ensure that the points added by the user should be accurate, like mentioning if any specific statute, and if not, do mention the
        user notes with accurate information incorprated (with any evidences if applicable).
        """
        )


class ToneChangePrompt:
    def __init__(self) -> None:
        pass
    
    def _get_tone_specific_prompt(self, tone: str) -> str:

        formal_prompt = """Your task is to refine a portion of dispute letter to a credit bureau provided to you to elevate its formality, employing a precise and sophisticated lexicon. You are to enhance the clarity and professionalism of the text, ensuring that the integrity of the original information and structure remains intact. 
            Focus on enhancing the sentence structure, selecting refined vocabulary, and modifying the tone to suit a more formal audience. It is imperative that you do not introduce new material or substantially modify the existing narrative. Please apply your expertise in formal linguistic style to the text provided below. 
            The text output must be in English."""

        casual_prompt ="""You're the go-to guru for giving written content a cool, casual makeover while keeping the core info and structure intact. Your task? Spruce up the style to make it super engaging and a breeze to read but since it's a dispute letter, do keep the formal greetings wherever applicable. Focus on smoothing out the sentences, picking vibrant and precise words, and tweaking the tone to keep the readers hooked. 
                        Just remember, no adding new stuff or messing with the original meaning. Ready to work your magic on the text below? Let’s see that content shine in casual English!"""

        assertive_prompt = """Your task as a skilled proofreader and editor to transform the provided text into a more assertive piece. Focus on enhancing the clarity and directness of the language, employing precise and authoritative vocabulary to press on the issues that are mentioned. 
                            Aim to reinforce the text's assertiveness without deviating from the original content. Ensure that every sentence exudes confidence and decisiveness. Please apply your expertise in language refinement to make the text more assertive. Your edited text must be in English."""

        empathetic_prompt = """Given your expertise in crafting empathetic communications, you are tasked with transforming the provded dispute letter section into a more engaging and understanding piece of correspondence. Your goal is to preserve the factual content and accuracy of the original content while infusing it with a tone that is both warm and empathetic. 
                            Emphasize language that connects emotionally with the recipient (credit bureau), fostering a sense of understanding and cooperation. Ensure that your revision enhance relatability and supportiveness without altering the core information or introducing irrelevant or extra content. 
                            As you refine the letter, apply your skills in empathetic communication effectively, making the text not only informative but also compassionate and considerate. Your edited text must be in English"""

        skeptical_prompt = """You are tasked as a meticulous editor, specialized in enhancing the tone of skepticism in written content, particularly in the context of dispute letters addressed to credit bureaus. Your objective is to rigorously scrutinize the text, emphasizing the user's doubts regarding the bureau's promptness, thoroughness, and willingness to resolve credit disputes. 
        This involves employing a critical perspective, choosing language that reflects skepticism, and subtly altering the tone to encourage the reader to question the bureau's procedures and efficacy. It is crucial to preserve the original content's integrity and structure, refining the text without introducing any additional elements or altering the fundamental message. 
        Please apply your critical insight to transform the provided text into a narrative that effectively conveys the user's cautious and questioning stance towards the credit bureau's actions. Your edited text must be in English.
        """

        tone_prompt_mapping = {
            "formal": formal_prompt,
            "casual": casual_prompt,
            "assertive": assertive_prompt,
            "empathetic": empathetic_prompt,
            "skeptical": skeptical_prompt
        }
        tone_specific_prompt = tone_prompt_mapping[tone]
        dispute_letter_logger.debug(
            f"----- Tone specific prompt selected for the tone: {tone} -----"
        )
        return tone_specific_prompt

    @staticmethod
    def _get_last_section_additional_prompt(is_last_section: bool):
        """This function returns a prompt addition string to stop the model from adding any closing statements in the output unless the section being modified is the last section"""
        return "Do not add any closing thank you or such statement" if not is_last_section else ""

    @staticmethod
    def _get_skepticism_additional_prompt(is_skeptical_tone: bool):
        return "Use a skeptical tone regarding the credit bureau's intention of taking serious action based on your requests." if is_skeptical_tone else ""

    @staticmethod
    def _get_block_word_limit_additional_prompt(tier_plan: str):
        return "Make sure not to include the specific word 'block/blocks' but its alternatives like removal/remove in your output as it's not allowed for this paragraph for legal reasons!" if tier_plan == DISPUTELETTERCONFIG.GENERAL_PLAN else ""

    @staticmethod
    def _get_user_instructions_additional_prompt(is_user_instrucitons: bool):
        return "The edited text should be a single paragraph only." if is_user_instrucitons else ""

    @staticmethod
    def _get_assertive_escalation_additional_prompt(is_assertiveness_escalation_section: bool):
        return "Keep the numbered items as it is." if is_assertiveness_escalation_section else ""

    @staticmethod
    def _get_closing_section_additional_prompt(is_closing_section: bool):
        return "The documents listed in the original text should be kept, word-to-word, as it is in the form of the numbered list and the rest of the text should be modified." if is_closing_section else ""

    def _set_additional_prompts_variables(self, section_name: str):
        if section_name == "greetings_and_intro_section" or section_name == "relevant_fcra_statutes_section":
            self.is_user_instrucitons=False
            self.is_assertiveness_escalation_section=False
            self.is_closing_section=False

        elif section_name == "assertiveness_escalation_section":
            self.is_user_instrucitons=False
            self.is_assertiveness_escalation_section=True
            self.is_closing_section=False

        elif section_name == "enclosures_and_closing_section":
            self.is_user_instrucitons=False
            self.is_assertiveness_escalation_section=False
            self.is_closing_section=True

        elif "user_instructions" in section_name:
            self.is_user_instrucitons=True
            self.is_assertiveness_escalation_section=False
            self.is_closing_section=False

    def get_tone_change_prompt(
        self,
        tone: str, 
        dispute_letter_section_dict: dict[str, str],
        tier_plan: str,
    ) -> PromptValue:
        
        tone_specific_prompt = self._get_tone_specific_prompt(tone=tone)
        is_skeptical_tone = True if tone == "skeptical" else False

        for section_name, section_content in dispute_letter_section_dict.items():
            dispute_letter_section = section_content
            self._set_additional_prompts_variables(section_name=section_name) #To set the variables of

        tone_change_messages = [
            SystemMessagePromptTemplate.from_template(tone_specific_prompt),
            SystemMessagePromptTemplate.from_template(
                f"""Since the letter is a legal one, accuracy of the information is of utmost importance, and hence, do not add any information that's not provided to you!. 
                {self._get_last_section_additional_prompt(is_last_section=self.is_closing_section)}. 
                Do not add any subject line, greeting or any content or structure that wasn't already a part of the original text"""
            ),
            SystemMessagePromptTemplate.from_template(
                "The issues on your accounts do exist, so use definitive wordings when mentioning them and refrain from using words that show uncertainty regarding them"
                ),
            SystemMessagePromptTemplate.from_template(
                f"""The content provided to you is a portion of a dispute letter to be sent to a credit bureau. It is extremely important that you must not add any opening or closing statements or phrases before or after the portion, 
                unless already present in the original dispute letter portion whose tone you need to change, as the rest of the portions of the dispute letter will be created later on and hence, 
                your output should be following the same structure of the provided content. 
                {self._get_skepticism_additional_prompt(is_skeptical_tone=is_skeptical_tone)} 
                {self._get_block_word_limit_additional_prompt(tier_plan=tier_plan)} 
                {self._get_user_instructions_additional_prompt(is_user_instrucitons=self.is_user_instrucitons)}     
                {self._get_assertive_escalation_additional_prompt(is_assertiveness_escalation_section=self.is_assertiveness_escalation_section)} 
                {self._get_closing_section_additional_prompt(is_closing_section=self.is_closing_section)}
            """
            ),
            HumanMessagePromptTemplate.from_template(
                f"Here is the portion of original dispute whose tone you need to change: {dispute_letter_section}"
            )
        ]
    
        prompt = ChatPromptTemplate.from_messages(tone_change_messages).format_prompt() 
        return prompt


if __name__ == "__main__":
    from app.utils.langchain_utils.vectordb import QDrantVectorDB
    from app.config import QDRANTVECTORDBCONFIG
    from app.resources.samples import DisputeLetterSamples

    obj = EnclosuresClosingPrompt()
    vectordb_obj = QDrantVectorDB(temperature_query_from_vectordb=0.3)
    current_dispute_letter = """Dear Sir or Madam:

My name is Ahmad Bashir, and I am writing once again to urgently address unresolved inaccuracies on my credit report, previously detailed in my communications dated 12/05/2022 and 02/04/2023. Despite my prior attempts to rectify unauthorized, inaccurate, and unverifiable transactions listed on my report, the issues persist, continuing to detrimentally affect my financial standing and access to credit. I am requesting a comprehensive re-investigation of these discrepancies, involving a detailed examination and physical verification of all relevant documents. It is imperative that these errors be corrected promptly to mitigate their ongoing negative impact on my life. Your immediate and thorough attention to this matter is crucial and highly appreciated.

Following my previous communications on 12/05/2022 and 02/04/2023, it is evident that the issues I highlighted concerning unauthorized, inaccurate, and unverifiable entries on my credit report have not been adequately addressed. The persistence of these errors necessitates a more rigorous investigation process, as the standard procedures thus far have failed to rectify these discrepancies.

Firstly, I demand a detailed explanation of the methods previously employed to investigate the inaccuracies in my report. It is crucial to understand why the initial investigations have not led to the correction of these errors. I assert my right under FCRA § 611(a)(7) to receive a complete written description of the procedures used, including the names, addresses, and telephone numbers of any individuals or entities contacted as part of the investigation.

Furthermore, I require physical verification of all documents associated with the disputed entries. This includes, but is not limited to, any contracts or agreements bearing my signature, correspondence exchanged during the account opening process, and any other documents used to verify the disputed transactions. The reliance on electronic verification methods, such as the e-Oscar system, is insufficient and does not meet the rigorous standards required by law, particularly under the recent rulings by the United States Congress regarding the inadequacy of such minimal electronic verifications as proof.

Given the severity of these inaccuracies and their impact on my financial health, I insist that this comprehensive re-investigation be completed within one business week, as per my rights under the FCRA. The urgency of this matter cannot be overstated, as it continues to adversely affect my access to credit and financial services.

It is imperative that this process be conducted with the highest level of diligence and transparency. The continued reporting of these unauthorized, inaccurate, and unverifiable entries is unacceptable and unlawful, and I expect prompt and decisive action to resolve these issues once and for all. I am formally exercising my rights under FCRA § 611(a)(7) for a complete Method of Verification and pursuant to FCRA Section 611(a)(5)(A)(i), I demand the deletion of these inaccuracies following your re-investigation.

1.  ID Theft - “Dispute Reason and Account Details”
                                    SYNCB/TJXDC
                                    Account Number: 00000****

 This unauthorized and inaccurate account does not relate to any transactions I have made and I believe it is the result of Identity Theft. Please block or delete the unauthorized account pursuant to FCRA 15 U.S.C. § 1681c-2, Section 605B(a) and/or FCRA 15 U.S.C. § 1681i, Section 611(a)(5)(A).

2.  ID Theft
                                    SYNCB/TJXDC
                                    Account Number: 00000****

 This account contains unverifiable and inaccurate information that does not relate to any transactions I have made. Pursuant to FCRA 15 U.S.C. § 1681i, Section 611(a)(5)(A), I am requesting that you delete this inaccurate information from my account immediately. Please ensure that this action is taken promptly to correct the errors and restore the accuracy of my credit report.

Please consider this communication a formal escalation of my previous requests for action under the Fair Credit Reporting Act (FCRA). The accounts listed above do not relate to any transactions that I have made or authorized to be made on my behalf in any manner whatsoever. Accordingly, I am not requesting the blocks referenced herein in (1) error; (2) on the basis of a material misrepresentation of fact relevant to the block requests; and (3) I have not obtained possession of goods, services, and/or money as a result of the block requests. I am invoking my rights under FCRA Section 605B and Section 611 to ensure these inaccuracies are corrected promptly and thoroughly.
"""
    user_documents = [
        "a copy of my valid photo identification as proof of my identity",
        "a document reflecting my name and current address",
        "proof of my Social Security Number as additional proof of my identity",
        # "a copy of my Federal Trade Commission (“F.T.C.”) Identity Theft Report #7189393 ",
        ]
    prompt = obj.get_enclosures_and_closing_prompt(telephone_number=123456778, user_documents=user_documents)
    vectordb = vectordb_obj._update_vectordb(
        text=DisputeLetterSamples.ENCLOSURES_AND_CLOSING,
        collection_name="",
        vectordb_storage=QDRANTVECTORDBCONFIG.IN_MEMORY_STORAGE
        )
    
    print(vectordb_obj.query_from_vectordb(
        prompt=prompt,
        vectordb=vectordb,
        chain_type="stuff"
    ))
    # print(obj._get_fcra_statutes())
