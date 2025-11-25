import json
import tiktoken

def json_to_toon(json_data):
    """
    Simple function to convert a list of dictionaries (JSON) 
    into TOON (Token-Oriented Object Notation) format.
    """
    #if data is string then convert it into python dict
    if isinstance(json_data, str):
        json_data = json.loads(json_data)
    
    if isinstance(json_data, dict):
        keys = list(json_data.keys())
        data_list = json_data[keys[0]]
        root_name = keys[0]

    elif isinstance(json_data, list):
        data_list = json_data
        root_name = "items"
    else:
        return "invalid format"

    if not data_list:
        return f"{root_name}[0]{{}}"


    headers = list(data_list[0].keys())
    header_str = ",".join(headers)


    count =len(data_list)
    toon_output = f"{root_name}[{count}]{{{header_str}}}:\n"

    rows = []
    for item in data_list:
        values = [str(item.get(key,"")) for key in headers]
        rows.append("|".join(values))

    toon_output += "\n".join(rows)

    return toon_output


def count_tokens(text, model="gpt-3.5-turbo"):
    """
    calculate the number of tokens in a string using tiktoken
    """
    encoding = tiktoken.encoding_for_model(model)
    return len(encoding.encode(text))
    

    
        