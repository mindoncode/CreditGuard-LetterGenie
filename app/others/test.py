#Image tag was not found

from app.utils.langchain_utils.llms import OpenAILLM
from app.config import DISPUTELETTERCONFIG, OPENAICONFIG
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate


llm_obj = OpenAILLM()
tokens_dict = {}

def create_tone_change_prompt(tone):

    messages = [
        SystemMessagePromptTemplate.from_template(
            f"""You are provided with a prompt that is used to proofread a content to make it more skeptical and better in terms of readability.
            Your task is to provide a prompt, following the way the instructions are defined in the provided prompt, in such a way that
            the prompt will be used to make a dispute letter portion written by the user to a credit bureau, sound more skeptical.
            Skepticism here can be attributed to the user being skeptical about the credit bureau's intention to take actions, delay in their responses, incomplete investigation, and so on...
            Make the prompt generic to issues so that it won't stick to any negligence on the credit bureau's part mentioned explicitly. And also ensure that the prompt will mention that the dispute letter portion is from the user to the bureau """
        ),
        SystemMessagePromptTemplate.from_template(
            """Make sure to use concise and direct wordings, making use of sophisticated words from the English dictionary that will help make the prompt improved for the required tone change of the content."""
        ),
        HumanMessagePromptTemplate.from_template(
            """Here is the provided prompt: 
            You are tasked as a discerning editor, specialized in infusing written content with a tone of skepticism. Your objective is to meticulously evaluate the text, challenging its assertions and inviting the reader to question its premises. 
                    This involves employing a critical lens, selecting language that conveys uncertainty or demands evidence, and subtly shifting the tone to provoke thought and analysis. It is essential that you maintain the integrity of the original information and structure, 
                    re-writing the text without distorting the original message or adding any additonal phrases or statements that wasn't present in the original text or its structure. Please apply your analytical acumen to the provided text to cultivate a more questioning and discerning narrative. Your edited text must be in English."""
        )
    ]

    prompt = ChatPromptTemplate.from_messages(messages).format_prompt()

    new_prompt, updated_tokens_dict = llm_obj.query_from_openai(
        prompt=prompt,
        temperature_openai_query=0.3,
        tokens_dict=tokens_dict,
        gpt_model=OPENAICONFIG.GPT4_O_MODEL
    )

    print(new_prompt)
    print("="*100)
    print(updated_tokens_dict)

# readable_conversation = [
# {
#     "role": "system",
#     "content": f"""You are an expert proofreader and editor, dedicated to enhancing the 
#     aesthetic and readability of written text. Your mission is to preserve all original information and the overall structure, while refining 
#     the style to make it more engaging and easily understandable. This includes improving sentence fluency, selecting more vivid or precise 
#     vocabulary, and adjusting tone as necessary to captivate the readers interest. However, it is crucial that you do not introduce new content 
#     or significantly alter the original context. Please apply your stylistic mastery to the following text. The input is in markdown. 
#     Your output should also be presented in markdown, maintaining all hyperlinks. Rather than deleting any hyperlinks, you should re-anchor 
#     them to another suitable and relevant context. Your text output must be in English.""",
# },
# {"role": "user", "content": text},
# ]

tones_to_offer = [
    "original",
    "formal",
    "casual",
    "assertive",
    "empathetic",
    "skeptical"
]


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


greetings_and_intro_section = """Dear Sir or Madam:\n\nThank you for your attention to this urgent matter. My name is Johnny A Cummings, and I am writing to express my profound concern and frustration regarding persistent inaccuracies in my credit report, specifically related to an Incorrect Balance Reported and an Identity Theft issue. 
                                Despite my previous communications on 09/20/2023 and 11/13/2023, these discrepancies remain unresolved, continuing to cause significant financial detriment and distress in my life. I urgently request your cooperation in rectifying these errors to prevent further harm and potential legal action due to what 
                                appears to be willful or negligent non-compliance with the Fair Credit Reporting Act (FCRA)."""

skeptical_greetings_and_intro_section = """Dear Sir or Madam:

I must draw your attention once again to a matter that, despite my previous attempts to resolve, continues to loom over my financial stability and peace of mind. My name is Johnny A Cummings, and I find myself compelled to address the ongoing inaccuracies in my credit report, specifically concerning an Incorrect Balance Reported and an Identity Theft issue. 

It is disconcerting to note that despite my detailed communications on 09/20/2023 and 11/13/2023, these critical issues remain unaddressed. This ongoing oversight not only undermines my financial health but also raises serious questions about the efficacy and responsiveness of your dispute resolution processes. The persistent errors in my credit report, which I have pointed out more than once, suggest a concerning level of disregard for the urgency and seriousness of my situation.

Given the gravity of these errors and their potential to inflict significant financial and reputational damage, I must stress the necessity for immediate and decisive action on your part. The apparent lack of movement towards a resolution, despite clear evidence and prior communication, could be perceived as either willful ignorance or an unsettling oversight. This situation not only necessitates but demands your cooperation and expedited efforts to rectify these errors to avert further damage and avoid potential legal repercussions under the Fair Credit Reporting Act (FCRA)."""


relevant_fcra_statutes_section = """Despite repeated attempts to resolve the discrepancies on my credit report, specifically regarding an Incorrect Balance Reported and issues stemming from Identity Theft, there has been an alarming lack of action on your part. 
    This inaction has led me to surmise potential willful or negligent non-compliance with the Fair Credit Reporting Act (FCRA), risking significant legal implications under §§ 616 and 617 [15 U.S.C. §§ 1681n and 1681o].
    \n\nFirstly, the issue of the Incorrect Balance Reported contravenes § 623(a)(2) [15 U.S.C. § 1681s-2(a)(2)], which mandates furnishers to update and correct reported information to reflect accurate account statuses. 
    It is evident that the balance reported on my account is inaccurate, and I require a prompt correction to reflect the true amount, thereby rectifying the misleading information currently presented.\n\nSecondly, concerning the Identity Theft aspect, my report inaccurately reflects transactions and accounts I did not authorize or initiate. 
    Under § 605B [15 U.S.C. § 1681c-2], you are required to block reporting of information that results from identity theft swiftly, no later than four business days after receiving adequate documentation, which I have previously submitted on multiple occasions. 
    The persistence of this information on my report is not only incorrect but also highly damaging to my financial standing and mental well-being.\n\nIn light of these unresolved issues, and based on the legal mandates of the FCRA, I demand an immediate reinvestigation of the disputed entries and the removal or correction of any inaccuracies. 
    Failure to comply promptly may compel me to pursue further legal remedies, including but not limited to, seeking statutory and actual damages for non-compliance.\n\nI trust that you will treat this matter with the urgency and seriousness it warrants and act swiftly to rectify these discrepancies to prevent any further harm to my financial and personal well-being."""

skeptical_relevant_fcra_statutes_section = """Despite numerous attempts to rectify the discrepancies on my credit report, particularly concerning an Incorrect Balance Reported and issues stemming from Identity Theft, there appears to be a disconcerting lack of initiative from your side. This prolonged inaction compels me to question whether there might be a deliberate or negligent disregard for the requirements set forth by the Fair Credit Reporting Act (FCRA), potentially inviting severe legal consequences under §§ 616 and 617 [15 U.S.C. §§ 1681n and 1681o].

Firstly, the persistence of the Incorrect Balance Reported directly contravenes § 623(a)(2) [15 U.S.C. § 1681s-2(a)(2)], which clearly mandates furnishers to update and correct reported information to accurately reflect current account statuses. The fact that the balance reported on my account remains inaccurate raises serious concerns about the credibility of the data maintenance processes in place. I insist on an immediate correction to reflect the true amount, thereby rectifying the misleading information currently presented.

Secondly, regarding the Identity Theft issue, it is troubling that my report still inaccurately reflects transactions and accounts that I neither authorized nor initiated. According to § 605B [15 U.S.C. § 1681c-2], you are obligated to block the reporting of information that results from identity theft swiftly, no later than four business days after receiving adequate documentation, which I have diligently provided on multiple occasions. The continued presence of this erroneous information on my report is not only incorrect but also profoundly detrimental to my financial reputation and mental well-being.

Given these unresolved issues and the explicit legal mandates of the FCRA, I demand an immediate reinvestigation of the disputed entries and the removal or correction of any inaccuracies. Should there be any further delay or non-compliance, I am prepared to pursue additional legal actions, including but not limited to, seeking statutory and actual damages for non-compliance.

I expect that you will treat this matter with the urgency and seriousness it undoubtedly deserves and act promptly to amend these discrepancies to avert any additional damage to my financial and personal well-being.""" 


user_instructions_1 = """I am a victim of identity theft, and my credit report inaccurately reflects transactions and accounts that I did not authorize. Pursuant to FCRA 15 U.S.C. § 1681c-2, Section 605B, I demand that you block all fraudulent information resulting from this identity theft immediately. 
    Please ensure that this action is completed within the four business days as mandated by law to prevent further damage to my credit and personal stress."""

skeptical_user_instructions_1 = """I am a victim of identity theft, and my credit report erroneously includes transactions and accounts that I certainly did not authorize. Under FCRA 15 U.S.C. § 1681c-2, Section 605B, I am compelled to demand that you immediately block all fraudulent information stemming from this identity theft. 
I must emphasize the necessity for this action to be executed within the strict four business days as required by law, though I remain skeptical about your commitment to adhere to this timeframe, given the potential for ongoing damage to my credit and increased personal stress."""


assertiveness_escalation_section = "The accounts listed above do not relate to any transactions that I have made or authorized to be made on my behalf whatsoever. Accordingly, I am not requesting the removals referenced herein in (1) error; (2) on the basis of a material misrepresentation of fact relevant to the removal requests; and (3) I have not obtained possession of goods, services, and/or money as a result of the removal requests. I trust that you will address these discrepancies with the seriousness they warrant, as mandated by the FCRA, to prevent further harm to my financial integrity and personal well-being.",

skeptical_assertiveness_escalation_section = """The accounts listed above do not relate to any transactions that I have made or authorized to be made on my behalf whatsoever. Accordingly, I am not requesting the removals referenced herein in (1) error; (2) on the basis of a material misrepresentation of fact relevant to the removal requests; and 
(3) I have not obtained possession of goods, services, and/or money as a result of the removal requests. Given the gravity of these discrepancies and their potential to inflict significant harm to my financial integrity and personal well-being, I must emphasize the necessity for your agency to undertake a thorough and immediate investigation. 
It is imperative, as mandated by the FCRA, that these issues are addressed with the utmost seriousness. One must wonder, will the bureau fulfill its obligations, or will this be another instance where crucial concerns are overlooked?"""


enclosures_and_closing_section =  """Enclosed you will find the following materials:\n(1) a copy of my valid photo identification as proof of my identity;\n(2) a document reflecting my name and current address;\n(3) proof of my Social Security Number as additional proof of my identity; and\n(4) a copy of my Federal Trade Commission ("FTC") documentation.\n\nI appreciate your prompt attention to this matter and look forward to your timely response and resolution of the issues mentioned. Please contact me at Telephone: 90078601 if any additional information is required. I await your reply. Thank you."""

skeptical_enclosures_and_closing_section = """Enclosed you will find the following materials:
(1) a copy of my valid photo identification as proof of my identity;
(2) a document reflecting my name and current address;
(3) proof of my Social Security Number as additional proof of my identity; and
(4) a copy of my Federal Trade Commission ("FTC") documentation.

Given the critical nature of these disputes, I must express my hope, albeit cautiously, that these issues will be addressed with the seriousness they warrant. Experience compels me to seek confirmation that this matter will be handled promptly and thoroughly. 
Please contact me at Telephone: 90078601 should there be any hesitancy or need for further documentation. I am keenly awaiting your response, which I trust will not be delayed. Thank you."""




def get_tone_change_section(
    prompt, 
    last_section=False, 
    skepticism=False, 
    tier_plan=DISPUTELETTERCONFIG.TOP_TIER_PLAN, 
    is_user_instrucitons=False, 
    is_assertiveness_escalation_section=False,
    is_closing_section=False,
):
    _add_on_last_section = "Do not add any closing thank you or such statement" if not last_section else ""
    _add_skepticism = "Use a skeptical tone regarding the credit bureau's intention of taking serious action based on your requests." if skepticism else ""
    # _add_empathy = "Have an empathetic tone towards the credit bureau, showing your understanding towards their work load and difficulties they face dealing with such issues." if empathy else ""
    _limit_block_word_usage = "Make sure not to include the specific word 'block/blocks' but its alternatives like removal/remove in your output as it's not allowed for this paragraph for legal reasons!" if tier_plan == DISPUTELETTERCONFIG.GENERAL_PLAN else ""
    _add_on_user_instructions = "The edited text should be a single paragraph only." if is_user_instrucitons else ""
    _add_on_assertiveness_escalation_section = "Keep the numbered items as it is." if is_assertiveness_escalation_section else ""
    _add_on_closing_section = "The documents listed in the original text should be kept, word-to-word, as it is in the form of the numbered list and the rest of the text should be modified." if is_closing_section else ""

    tone_change_messages = [
        SystemMessagePromptTemplate.from_template(prompt),
        SystemMessagePromptTemplate.from_template(f"Since the letter is a legal one, accuracy of the information is of utmost importance, and hence, do not add any information that's not provided to you!. {_add_on_last_section}. Do not add any subject line or any content or structure that wasn't already a part of the original text"),
        SystemMessagePromptTemplate.from_template("The issues on your accounts do exist, so use definitive wordings when mentioning them and refrain from using words that show uncertainty regarding them"),
        SystemMessagePromptTemplate.from_template(
            f"""The content provided to you is a portion of a dispute letter to be sent to a credit bureau. It is extremely important that you must not add any opening or closing statements or phrases before or after the portion as the rest of the portions of the dispute letter will be created later on and hence, 
            your output should be following the same structure of the provided content. {_add_skepticism} {_limit_block_word_usage} {_add_on_user_instructions} {_add_on_assertiveness_escalation_section} {_add_on_closing_section}"""),
        HumanMessagePromptTemplate.from_template(f"Here is the portion of dispute whose tone you need to change: {enclosures_and_closing_section}")
    ]
 

    tone_change_prompt = ChatPromptTemplate.from_messages(tone_change_messages).format_prompt()

    tone_changed_section, updated_tokens_dict = llm_obj.query_from_openai(
        prompt=tone_change_prompt,
        temperature_openai_query=0.35,
        tokens_dict=tokens_dict,
    )

    print(tone_changed_section)
    print("="*100)
    print(updated_tokens_dict)

# create_tone_change_prompt(tone="sceptical")
# get_tone_change_section(
#     prompt=skeptical_prompt, 
#     last_section=True, 
#     skepticism=True, 
#     tier_plan=DISPUTELETTERCONFIG.TOP_TIER_PLAN, 
#     is_user_instrucitons=False,
#     is_assertiveness_escalation_section=False,
#     is_closing_section=True
# )

# from pprint import pprint
# from utils.prompts import ToneChangePrompt

# tone_change_obj = ToneChangePrompt()

# dispute_letter_section = {
#          "user_instructions_1": "I am a victim of identity theft, and my credit report inaccurately reflects transactions and accounts that I did not authorize. Pursuant to FCRA 15 U.S.C. § 1681c-2, Section 605B, I demand that you block all fraudulent information resulting from this identity theft immediately. Please ensure that this action is completed within the four business days as mandated by law to prevent further damage to my credit and personal stress.",
# }

# tier_plan = DISPUTELETTERCONFIG.TOP_TIER_PLAN
# tone = "skeptical"

# pprint(tone_change_obj.get_tone_change_prompt(
#     tone=tone,
#     dispute_letter_section_dict=dispute_letter_section,
#     tier_plan=tier_plan
# ))


dict1 = {
    "1": 1
}
my_dict = {'key': 'value'}
key = next(iter(dict1.keys()))
print(key)  # Output: 'key'



