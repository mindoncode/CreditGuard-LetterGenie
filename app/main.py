from app.config import DISPUTELETTERCONFIG
from app.env import Environment
from app.utils.user_details_processing import ProcessUserDetails
from app.utils.create_letter_by_sections import CreateDisputeLetterSections
from app.utils.aws_resources.s3_bucket import S3Client
from app.utils.change_dispute_letter_tone import ChangeDisputeLetterTone
from app.utils.log import dispute_letter_logger
from time import time


def main(user_details: dict, accounts: list, telephone_number, user_documents: list[ str ], user_id: str,
        letter_uuid: str, tier_plan: str = DISPUTELETTERCONFIG.GENERAL_PLAN, ):
    environment = Environment()
    tokens_dict = { }
    dispute_letter_sections_dict = { }

    dispute_letter_creator = CreateDisputeLetterSections()
    user_details_processor = ProcessUserDetails()
    s3_client = S3Client()

    # These user details now have the complete list of all unique issues
    user_details = user_details_processor.combine_all_issues(
            user_details = user_details, accounts = accounts
    )
    letter_number = user_details_processor.get_letter_number(user_details = user_details)
    dispute_letter_logger.info(
            f"----- Letter Number: {letter_number} -----"
    )

    greetings_and_intro_section, tokens_dict = dispute_letter_creator.create_greetings_and_intro_section(
            user_details = user_details, tokens_dict = tokens_dict,
            temperature_greetings_and_intro = DISPUTELETTERCONFIG.TEMPERATURE_GREETINGS_AND_INTRO
    )
    dispute_letter_sections_dict[ "greetings_and_intro_section" ] = greetings_and_intro_section

    relevant_fcra_statutes_section, tokens_dict = dispute_letter_creator.create_relevant_fcra_statutes_section(
            user_details = user_details, letter_number = letter_number,
            greetings_and_intro_section = greetings_and_intro_section, tokens_dict = tokens_dict, tier_plan = tier_plan,
            temperature_relevant_fcra_statutes = DISPUTELETTERCONFIG.TEMPERATURE_RELEVANT_FCRA_STATUTES
    )
    dispute_letter_sections_dict[ "relevant_fcra_statutes_section" ] = relevant_fcra_statutes_section

    current_dispute_letter = greetings_and_intro_section + "\n\n" + relevant_fcra_statutes_section + "\n\n"

    account_iteration = 1
    user_instructions = ""
    for accounts_info in accounts:
        user_instructions_section, tokens_dict = dispute_letter_creator.create_user_instructions_sections(
                accounts_info = accounts_info, tier_plan = tier_plan, current_dispute_letter = current_dispute_letter,
                tokens_dict = tokens_dict,
                temperature_user_instructions = DISPUTELETTERCONFIG.TEMPERATURE_USER_INSTRUCTIONS
        )

        account_user_instructions = f"""{account_iteration}. {accounts_info[ "account_details" ]} \n\n {user_instructions_section} \n\n"""

        user_instructions += account_user_instructions
        current_dispute_letter += account_user_instructions

        dispute_letter_sections_dict[ f"user_instructions_{account_iteration}" ] = user_instructions_section
        dispute_letter_sections_dict[f"user_instructions_with_accounts_info_{account_iteration}" ] = account_user_instructions

        dispute_letter_logger.debug(
                f"----- here is the user instructions for account number: {account_iteration}: {account_user_instructions} -----"
        )
        account_iteration += 1

    # current_dispute_letter, tokens_dict = dispute_letter_creator.create_user_instructions_sections(
    #     accounts=accounts,
    #     tier_plan=tier_plan,
    #     current_dispute_letter=current_dispute_letter,
    #     tokens_dict=tokens_dict,
    #     temperature_user_instructions=DISPUTELETTERCONFIG.TEMPERATURE_USER_INSTRUCTIONS
    # )

    if tier_plan == DISPUTELETTERCONFIG.TOP_TIER_PLAN:
        dispute_letter_logger.debug(
                f"----- Tier plan is the top tier plan ({tier_plan}) and so, creating assertiveness escalation section -----"
        )
        assertiveness_escalation_section, tokens_dict = dispute_letter_creator.create_assertiveness_escalation_section(
                current_dispute_letter = current_dispute_letter, tokens_dict = tokens_dict,
                temperature_assertiveness_escalation = DISPUTELETTERCONFIG.TEMPERATURE_ASSERTIVENESS_ESCALATION
        )
        dispute_letter_sections_dict[ "assertiveness_escalation_section" ] = assertiveness_escalation_section

        current_dispute_letter += f"{assertiveness_escalation_section} \n\n"

    else:
        dispute_letter_sections_dict[ "assertiveness_escalation_section" ] = ""

    enclosures_and_closing_section, tokens_dict = dispute_letter_creator.create_enclosures_and_closing_section(
            telephone_number = telephone_number, user_documents = user_documents, letter_number = letter_number,
            tokens_dict = tokens_dict, tier_plan = tier_plan,
            temperture_enclosures_and_closing = DISPUTELETTERCONFIG.TEMPERATURE_ENCLOSURES_AND_CLOSING
    )
    dispute_letter_sections_dict[ "enclosures_and_closing_section" ] = enclosures_and_closing_section

    current_dispute_letter += f"{enclosures_and_closing_section}"

    dispute_letter = current_dispute_letter

    dispute_letter_subject = dispute_letter_creator.create_dispute_letter_subject(
            relevant_fcra_statutes_section = relevant_fcra_statutes_section,
            temperature_dispute_letter_subject = DISPUTELETTERCONFIG.TEMPERATURE_DISPUTE_LETTER_SUBJECT
    )
    dispute_letter_sections_dict[ "dispute_letter_subject" ] = dispute_letter_subject
    s3_client.upload_file(
            file_data = { "dispute_letter_sections_dict": dispute_letter_sections_dict,
                          "dispute_letter"              : dispute_letter, "tokens_dict": tokens_dict,
                          "letter_uuid"                 : letter_uuid }, bucket_name = environment.BUCKET_NAME,
            file_path = f"{environment.DISPUTE_LETTERS_FOLDER}/{user_id}/{time()}_dispute_letter.json"
    )

    dispute_letter_with_subject = f"RE: {dispute_letter_subject}\n\n{dispute_letter}"
    """
    Dispute letter output per section:
    {
    "dispute_letter_subject": "",
    "greetings_and_intro_section": "",
    "relevant_fcra_statutes_section": "",
    "user_instructions_1": "",
    "user_instruct
    }"""

    return dispute_letter_sections_dict, dispute_letter_with_subject, tokens_dict


def modify_tone(
        tone: str,
        dispute_letter_section_dict: dict[str, str],
        tier_plan: str,
        user_id: str,
        letter_uuid: str,
        tokens_dict: dict = {},
) -> tuple[dict, dict]:
        
        environment = Environment()
        s3_client = S3Client()
        tone_modifier = ChangeDisputeLetterTone()
        
        modified_dispute_letter_section_dict, updated_tokens_dict = tone_modifier.change_section_tone(
             tone=tone,
             dispute_letter_section_dict=dispute_letter_section_dict,
             tier_plan=tier_plan, 
             tokens_dict=tokens_dict
        )
        s3_client.upload_file(
                file_data = { "dispute_letter_sections_dict": modified_dispute_letter_section_dict,
                                "tokens_dict": updated_tokens_dict,
                                "letter_uuid"                 : letter_uuid }, bucket_name = environment.BUCKET_NAME,
                file_path = f"{environment.DISPUTE_LETTERS_FOLDER}/{user_id}/{time()}_dispute_letter.json"
        )
        return modified_dispute_letter_section_dict, updated_tokens_dict

if __name__ == "__main__":
    from pprint import pprint

    user_details = { "name": "Ahmad Bashir", "dates": [  # Inquiries -> dateOfInquiry
        "09/28/2022", "11/03/2022", "12/05/2022", "02/04/2023", "05/23/2023", "09/20/2023", "11/13/2023" ],
        "user_notes"       : "I want the invesitgation to take place within 1 business week according to my FCRA rights" }
    accounts = [ # {
        #     "account_details": """ Identity Theft
        #                             SYNCB/TJXDC
        #                             Account Number: 00000****""",
        #     "user_notes": "block the unauthorized account",
        #     "list_of_issues": ["Identity Theft"]
        # },
        # {
        #     "account_details": """ Incorrect Balance Reported
        #                             SYNCB/TJXDC
        #                             Account Number: 00000****""",
        #     "user_notes": "delete the inaccurate information from my account",
        #     "list_of_issues": ["Incorrect Balance Reported"]
        # },
        { "account_details" : """ Duplicate Account
                                    SYNCB/TJXDC
                                    Account Number: 00000****""",
            "user_notes"    : "delete the inaccurate information from my account",
            "list_of_issues": [ "Duplicate Account" ] }, { "account_details": """ Incorrect Creditor Listed
                                    SYNCB/TJXDC
                                    Account Number: 00000****""",
            "user_notes"                                                    : "delete the inaccurate information from my account",
            "list_of_issues"                                                : [ "Incorrect Creditor Listed" ] },
        { "account_details" : """ Inaccurate 30-Day Late Report
                                    SYNCB/TJXDC
                                    Account Number: 00000****""",
            "user_notes"    : "delete the inaccurate information from my account",
            "list_of_issues": [ "Inaccurate 30-Day Late Report" ] } ]

    user_documents = [ "a copy of my valid photo identification as proof of my identity",
        "a document reflecting my name and current address",
        "proof of my Social Security Number as additional proof of my identity", ]

    plans = [ "top-tier", "general-plan" ]
    tier_plan = plans[ 0 ]  # top-tier
    # tier_plan = plans[1] #general-plans
    user_documents.append("a copy of my Federal Trade Commission (“FTC”)") if tier_plan == "top-tier" else None

    dispute_letter_sections_dict, dispute_letter, tokens_dict = main(
            user_details = user_details, accounts = accounts, tier_plan = tier_plan, telephone_number = 90078601,
            user_documents = user_documents, user_id="123", letter_uuid="123" )
    print("=" * 100)
    print(dispute_letter)
    print("=" * 100)
    print(tokens_dict)
    print("=" * 100)
    pprint(dispute_letter_sections_dict)

    """
    account_history -> key -> bank names (also inside original account name -> like SYNCB/TJXDC)
    burueu type selected from UI
        SYNCB/TJXDC
        Account Number: 00000****
    
    date of inquiries will be saved externally into the system
    Personal information from the personal_information of the relevant burueu

    """
