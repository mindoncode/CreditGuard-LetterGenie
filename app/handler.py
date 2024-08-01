import os

from app.env import Environment
from app.utils.utilities import get_account_number, get_original_bank_name, get_user_name
from app.config import DISPUTELETTERCONFIG
from app.utils.log import dispute_letter_logger
from app.main import main, modify_tone
import json
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

load_dotenv()


class LetterGeneratorBody(BaseModel):
    scraper_data: list[ dict ]
    bureau_with_issue: str
    date_of_inquiries: list
    accounts_with_issues: list[ dict ]
    user_documents: list[ str ]
    tier_plan: str
    telephone_number: int
    user_id: str
    letter_uuid: str


class ToneModifierBody(BaseModel):
    tone: str
    dispute_letter_section_dict: dict[ str, str ]
    tier_plan: str
    user_id: str
    letter_uuid: str


app = FastAPI()


@app.get("/")
async def letter_generator() -> dict:
    environment = Environment()

    return { "message": "success", "version": environment.VERSION, "stage": environment.STAGE }


@app.post("/generate")
async def letter_generator(body: LetterGeneratorBody) -> dict:
    """
    Assuming that we have the event with data in the following format:
    {
    "scraper_data": [{}] -> scraper data with all the values as can be found inside the data_15.json file
    "bureau_with_issue": "bureau_name" -> Comes from the UI where the user will select which bureau to create the dispute letter for
    "date_of_inquiries": [list of all dates when the inquiry was created]
    "accounts_with_issues": [{'bank_name': '', 'list_of_issues': ''}, ...]
    "user_documents": [all documents that the user selected to add]
    "tier_plan" : 'top-tier/general-plan
    "telephone_number": user telephone number
    "user_id": The user's id
    }"""

    scraper_data: list[ dict ] = body.scraper_data
    bureau_with_issue: str = body.bureau_with_issue
    date_of_inquiries: list = body.date_of_inquiries
    accounts_with_issues: list[ dict ] = body.accounts_with_issues
    user_documents: list[ str ] = body.user_documents
    tier_plan: str = body.tier_plan
    telephone_number: int = body.telephone_number
    user_id: str = body.user_id
    letter_uuid: str = body.letter_uuid

    account_history_dict = scraper_data[ 0 ].get("account_history")
    personal_information_dict = scraper_data[ 0 ].get("personal_information")

    user_name = get_user_name(
            personal_information_dict = personal_information_dict, bureau_with_issue = bureau_with_issue
    )
    user_details = { "name": user_name, "dates": date_of_inquiries, }

    all_accounts_list = [ ]
    for account in accounts_with_issues:
        bank_name: str = account.get("bank_name")
        list_of_issues: list[ str ] = account.get("list_of_issues")
        user_notes: str = account.get("user_notes")

        account_number = get_account_number(
                account_history_dict = account_history_dict, bank_name = bank_name,
                bureau_with_issue = bureau_with_issue
        )
        original_bank_name = get_original_bank_name(
                account_history_dict = account_history_dict, bank_name = bank_name, )
        account_details_dict = { "account_details": f"""{' ,'.join(list_of_issues)}
                                    {original_bank_name}
                                    Account Number: {account_number}""", "user_notes": user_notes,
                                 "list_of_issues" : list_of_issues, }
        all_accounts_list.append(account_details_dict)
        dispute_letter_logger.debug(
                f"""----- Here are the account details for the bank: {bank_name}:
            {account_details_dict}"""
        )

    dispute_letter_sections_dict, dispute_letter, tokens_dict = main(
            user_details = user_details, accounts = all_accounts_list, tier_plan = tier_plan,
            telephone_number = telephone_number, user_documents = user_documents, user_id = user_id,
            letter_uuid = letter_uuid
    )

    # only for local testing
    response = { "dispute_letter_sections_dict": dispute_letter_sections_dict, "dispute_letter": dispute_letter,
                 "tokens_dict"                 : tokens_dict, "letter_uuid": letter_uuid }

    # no need to return as file is uploaded to S3
    # response = { }

    # with open(FILES.DISPUTE_LETTER_SECTIONS_PATH, "w+", encoding = "utf-8") as f:
    #     json.dump(response, f, indent = 3)

    # print(account_number)
    # print(user_name)
    # print(date_of_inquiries)
    # print(original_bank_name)

    # print("="*100)
    # dispute_letter_logger.warning(dispute_letter)
    # print("="*100)
    # dispute_letter_logger.debug(tokens_dict)

    return response


@app.post("/modify-tone")
async def tone_modifier(body: ToneModifierBody) -> dict:
    """
    Assuming that we have the event with data in the following format:
    {
    "tone": the tone of the article from the following: formal, casual, assertive, empathetic, skeptical
    "dispute_letter_section_dict": dict for the section name with its content whose tone is to be modified
    "tier_plan": the tier plan of the user
    }
    """

    tone: str = body.tone
    dispute_letter_section_dict: dict[ str, str ] = body.dispute_letter_section_dict
    tier_plan: str = body.tier_plan
    user_id: str = body.user_id
    letter_uuid: str = body.letter_uuid

    modified_dispute_letter_section_dict, updated_tokens_dict = modify_tone(
            tone = tone, dispute_letter_section_dict = dispute_letter_section_dict, tier_plan = tier_plan,
            tokens_dict = { }, user_id = user_id, letter_uuid = letter_uuid
    )
    response = { "modified_dispute_letter_section_dict": modified_dispute_letter_section_dict,
        "tokens_dict"                                  : updated_tokens_dict }
    return response


@app.get("/payload-test")
async def payload_test():
    with open("others/data_15.json", "r", encoding = "utf-8") as f:
        scraper_data = json.load(f)

    bureau_with_issue = "Experian"
    date_of_inquiries = [  # Inquiries -> dateOfInquiry
        "09/28/2022", "11/03/2022", "12/05/2022", "02/04/2023", "05/23/2023", "09/20/2023", "11/13/2023" ]
    accounts_with_issues = [ { "bank_name": "amex", "list_of_issues": [ "Identity Theft" ] },
                             { "bank_name": "statecu", "list_of_issues": [ "Incorrect Balance Reported" ] } ]

    tier_plan = DISPUTELETTERCONFIG.TOP_TIER_PLAN
    # tier_plan = DISPUTELETTERCONFIG.GENERAL_PLAN
    user_id = "test-ahmad"
    user_documents = [ "a copy of my valid photo identification as proof of my identity",
                       "a document reflecting my name and current address",
                       "proof of my Social Security Number as additional proof of my identity", ]

    user_documents.append("a copy of my Federal Trade Commission (“FTC”)") if tier_plan == "top-tier" else None

    telephone_number = 90078601

    event = { "scraper_data"     : scraper_data, "bureau_with_issue": bureau_with_issue,
              "date_of_inquiries": date_of_inquiries, "accounts_with_issues": accounts_with_issues,
              "user_documents"   : user_documents, "tier_plan": tier_plan, "telephone_number": telephone_number,
              "user_id"          : user_id }

    response = letter_generator(
            event = event, context = ""
    )
    # from pprint import pprint
    # pprint(response)

    response_payload = { "scraper_data"     : scraper_data, "bureau_with_issue": bureau_with_issue,
                         "date_of_inquiries": date_of_inquiries, "accounts_with_issues": accounts_with_issues,
                         "user_documents"   : user_documents, "tier_plan": tier_plan,
                         "telephone_number" : telephone_number, }

    response = { "statusCode": 200, "body": json.dumps({ "data": response_payload }) }
    return response
