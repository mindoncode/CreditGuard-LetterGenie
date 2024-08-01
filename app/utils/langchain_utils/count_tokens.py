


class CountLLMTokens:
    def __init__(self) -> None:
        pass

    def count_openai_tokens(
        self,
        response_tokens_dict: dict,
        complete_tokens_dict: dict
    ):
        """This function takes as input the complete tokens dict which is the tokens dict with all tokens getting added and the response tokens dict which is the tokens dict that
        comes from the current response of the OpenAI LLM, it then adds the tokens in both dictionaries and if there is a token type that wasnt already present in complete tokens dict, it get's added
        as a new key"""
        for response_token_type, response_token_value in response_tokens_dict.items():
            current_tokens = complete_tokens_dict.get(response_token_type) if complete_tokens_dict.get(response_token_type) else 0
            complete_tokens_dict[response_token_type] = current_tokens + response_token_value 

        return complete_tokens_dict
    

if __name__ == "__main__":

    obj = CountLLMTokens()
    response_tokens_dict = {'completion_tokens': 7, 'prompt_tokens': 25, }
    complete_tokens_dict = {'completion_tokens': 10, 'prompt_tokens': 25, 'total_tokens': 32}

    print(obj.count_openai_tokens(
        response_tokens_dict=response_tokens_dict,
        complete_tokens_dict=complete_tokens_dict
    ))


                
