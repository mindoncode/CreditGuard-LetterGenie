from app.utils.log import dispute_letter_logger



class ProcessUserDetails:
    def __init__(self) -> None:
        self.letter_num_rounds_mapping = {
            1: 'first_letter', 
            2: 'second_letter', 
            3: 'second_round', 
            4: 'second_round', 
            5: 'second_round', 
            6: 'third_round', 
            7: 'third_round', 
            8: 'third_round'
        }

    def get_letter_rounds(self, user_details: dict):
        """
        This function is used to get the letter rounds (based on the number of times the letters been sent before) to change the tone so that it gets more assertive with increasing rounds
        """
        letter_sent_dates = user_details.get("dates")
        try:
            letter_number = len(letter_sent_dates) + 1
            rounds = self.letter_num_rounds_mapping[letter_number]
            return rounds
        except Exception as e:
            dispute_letter_logger.error(
                f"----- Error in getting dates from the user details: {e}"
            )
            raise e

    def combine_all_issues(self, user_details: dict, accounts: list[dict]):
        """This function is used to extract all issues from all the accounts, combined them in a single list, and add it to the user details list"""

        all_list_of_issues = []
        for accounts_info in accounts:
            all_list_of_issues.extend(
                accounts_info["list_of_issues"]
            )
    
        unique_list_of_issues = list(set(all_list_of_issues))
        dispute_letter_logger.debug(
            f"----- Here is the complete list of issues: {unique_list_of_issues} -----"
        )
        user_details["list_of_issues"] = unique_list_of_issues

        return user_details
    
    def get_letter_number(self, user_details: dict):
        """This function is used to get which number of time will the current generated letter be to be sent to the bureau"""
        letter_sent_dates = user_details.get("dates")
        return len(letter_sent_dates) + 1
        


if __name__ == "__main__":
    obj = ProcessUserDetails()
    user_details =  {
        "name": "Ahmad Bashir",
        "dates": ["09/28/2022", "11/03/2022"],
        "list_of_issues": ["unauthorized", "inaccurate", "unverifiable"]
    }
    print(obj.get_letter_rounds(user_details=user_details))