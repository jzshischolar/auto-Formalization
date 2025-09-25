import json
from jsonschema import validate, ValidationError
import re
import prompt_generator_for_batch
import copy
from traceback import format_exc


def response_validate(client,message,messages,used_model,content,stage,**kwargs):
    for i in range(3):
        extracted_content = general_response_validate(content,stage,**kwargs)

        if(len(extracted_content)==4 and extracted_content[2]=="placeholder"):
            print(extracted_content[1])
            i = 2
            break
        if extracted_content[0] == False:
            print(extracted_content[1])
            print(extracted_content[2])

            if(kwargs.get("batch")==True):
                message["content"] = prompt_generator_for_batch.invalid_structure_response_prompt(stage=stage,error_info=extracted_content[2])
            else:
                # message["content"] = prompt_generator.invalid_structure_response_prompt(stage=stage,error_info=extracted_content[2])
                pass
            messages.append(copy.deepcopy(message))

            response = client.chat.completions.create(
                model=used_model,
                messages=messages
            )
            content = response.choices[0].message.content
            messages.append({'role': 'assistant', 'content': content})
        else:
            break

    if(i==2):
        extracted_content = general_response_validate(content,stage,**kwargs)
        if(extracted_content[0] == False):
            print("Too many attempts to get valid JSON format")
            print("*********************************************************************************************************************************************************************")
            
    return extracted_content
        

def general_response_validate(content,stage,**kwargs):
    match stage:
        case "enviroment_declare":
            return True,extract_json_content(content)
        case _:
            return False,"error"



def extract_json_content(input_string):

    start_match = re.search(r'```json', input_string)
    if not start_match:
        return False
    

    end_matches = list(re.finditer(r'```', input_string))
    if not end_matches:
        return False
    
    last_end_match = end_matches[-1]  
    
    start_pos = start_match.end()  
    end_pos = last_end_match.start()  
    
    if start_pos >= end_pos:
        return False  
    
    return input_string[start_pos:end_pos].strip()





