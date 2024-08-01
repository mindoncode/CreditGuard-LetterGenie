from app.utils.log import dispute_letter_logger



class PostProcessPromptData:
    def __init__(self) -> None:
        pass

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









