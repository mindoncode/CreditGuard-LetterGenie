def get_account_number(account_history_dict: dict[ str, dict ], bank_name: str, bureau_with_issue: str):
    account_number = account_history_dict.get(bank_name).get(bureau_with_issue).get("account_#")
    return account_number


def get_user_name(personal_information_dict: dict[ str, dict ], bureau_with_issue: str):
    user_name = personal_information_dict.get(bureau_with_issue).get("name")
    return user_name


def get_original_bank_name(account_history_dict: dict[ str, dict ], bank_name: str):
    original_bank_name = account_history_dict.get(bank_name).get("original_account_name")
    return original_bank_name