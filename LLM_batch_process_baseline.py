from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from threading import Lock
import re
import prompt_generator_baseline as pg
import copy
from openai import OpenAI
import json
import traceback

api_source = "bytedance"
model = "dsV3"

if api_source == 'bytedance' :
    client = OpenAI(api_key="f43ac87f-c54c-4b27-9116-022340701fa6", base_url="https://ark.cn-beijing.volces.com/api/v3/")

    deepseek_V3 = "ep-20250416214309-qcjxw"
    deepseek_R1 = "ep-20250215223935-6lpqj"
    deepseek_V3_1 = "ep-20250910171932-pbr94"
    if model == 'dsV3':
        used_model = deepseek_V3
    elif model == 'dsV31':
        used_model = deepseek_V3_1
    else:
        raise ValueError('model do not exist')

elif api_source == 'aliyun':
    client = OpenAI(api_key="sk-6127dfc9e325463a9a83e5abf61eab2b", base_url="https://dashscope.aliyuncs.com/compatible-mode/v1/")

    deepseek_V3 = "deepseek-v3"
    deepseek_R1 = "deepseek-r1"
    qwen_235B = "qwen3-235b-a22b-instruct-2507"
    qwen_coder = "qwen3-coder-480b-a35b-instruct"
    qwen_max = "qwen-max"
    qwen_plus = "qwen-plus"
    if model == "dsV3":
        used_model = deepseek_V3
    elif model == 'qwen-plus':
        used_model = qwen_plus
    elif model == 'qwen-max':
        used_model = qwen_max
    elif model == 'qwen-coder':
        used_model = qwen_coder
    elif model == 'qwen-235B':
        used_model = qwen_235B
    else:
        raise ValueError('model do not exist')

elif api_source == 'openrouter' :
    client = OpenAI(api_key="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", base_url="https://openrouter.ai/api/v1")
    Qwen3_235B = "qwen/qwen3-235b-a22b-2507"
    Qwen3_coder_480B = "qwen/qwen3-coder"
    if model == 'qwen-coder':
        used_model = Qwen3_coder_480B
    elif model == 'qwen-235B':
        used_model = Qwen3_235B
    else:
        raise ValueError('model do not exist')

elif api_source == 'siliconflow':
    client = OpenAI(api_key="sk-oiohwjnkqkhmjgzzadhqmfoelfpksfcuwnomhsdjcnodniyv", base_url="https://api.siliconflow.cn")
    Qwen3_235B = "Qwen/Qwen3-235B-A22B-Instruct-2507"
    Qwen3_80B = "Qwen/Qwen3-Next-80B-A3B-Instruct"
    if model == 'qwen-coder':
        used_model = Qwen3_80B
    elif model == 'qwen-235B':
        used_model = Qwen3_235B
    else:
        raise ValueError('model do not exist')

elif api_source == 'ppio':
    client = OpenAI(api_key="sk_Jnd6G8JuMqilTgawRbHzDD2EjKiybrAxt2VJa2Fg79I", base_url="https://api.ppinfra.com/openai")
    kimi_k2 = "moonshotai/kimi-k2-instruct"
    Qwen3_235B = "qwen/qwen3-235b-a22b-instruct-2507"
    if model == "kimik2":
        used_model = kimi_k2
    elif model == 'qwen-235B':
        used_model = Qwen3_235B
    else:
        raise ValueError('model do not exist')


def token_used(row,usage):
    if row.get('tokens') is None or row.get('tokens') == {}:
        row['tokens'] = {'prompt_tokens':0,'completion_tokens':0,'total_tokens':0}

    row['tokens']['prompt_tokens'] += usage.prompt_tokens
    row['tokens']['completion_tokens'] += usage.completion_tokens
    row['tokens']['total_tokens'] += usage.total_tokens
    return row


def test(msg = 'hello'):
        message = {"role": "user", "content": ""}
        message["content"] = msg
        messages = []
        messages.append(copy.deepcopy(message))
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = 0.7,
        )
        content = response.choices[0].message.content
        print(content)

def multi_threads(data_list, process_func, stage, num_threads, *args):
    lock = Lock()
    
    results = [None] * len(data_list)
    
    def process_row_wrapper(index):
        row = data_list[index]
        result = process_func(row,index, *args)
        with lock:
            results[index] = result
    count = 1
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [executor.submit(process_row_wrapper, i) for i in range(len(data_list))]
        for future in futures:
            future.result()
            print(f"{stage} {count} works done,{(count/len(data_list))*100:.2f}%")
            count += 1
    return results


def process_row_wrapper(process_func, lock, results, data_list, index, *args):
    row = data_list[index]
    result = process_func(row, index, *args) 
    with lock:
        results[index] = result
    return index

def multi_process(data_list, process_func, stage, num_processes, *args):
    # 使用multiprocessing.Manager创建共享列表来收集结果
    manager = multiprocessing.Manager()
    results = manager.list([None] * len(data_list))
    # token_counter = manager.dict({'prompt_tokens':0,'completion_tokens':0,'total_tokens':0})
    # 使用锁来保证结果写入的安全
    lock = manager.Lock()
    
    count = 1
    with ProcessPoolExecutor(max_workers=num_processes) as executor:
        futures = [executor.submit(
            process_row_wrapper, 
            process_func, 
            lock, 
            results, 
            data_list, 
            i, 
            *args
        ) for i in range(len(data_list))]
        
        for future in futures:
            future.result()
            print(f"{stage} {count} works done,{(count/len(data_list))*100:.2f}%")
            count += 1
    
    # 将共享列表转换为普通列表返回
    return list(results)

def extract_content(input_string,code_type):
    code_pattern = r"```" + code_type + r"\n([\s\S]*)```\s*"
    match = re.findall(code_pattern, input_string)
    if not match:
        return False
    elif len(match) != 1:
        return False
    else:
        result = match[0]
        if code_type == 'json':
            pattern = r'[\n\f\r\t]'
            result_str = re.sub(pattern,r" ",result)
            pattern = r'\\["]'
            result_str = re.sub(pattern,r"\'",result_str)
            pattern = r'\\'
            result_str = re.sub(pattern,r"\\\\",result_str)
        else:
            result_str = result
    return result_str

def extract_content_retry(used_model,temperature,top_p,messages,code_type,content,row_id,row):
    code_extracted = extract_content(content,code_type)
    retry_count = 0
    log = []
    if len(messages) == 2:
        messages.append({})
        pos = 1
    elif len(messages) == 1:
        messages += [{},{}]
        pos = 1
    elif len(messages) == 3:
        pos = 1
    elif len(messages) == 4:
        messages.append({})
        pos = 3
    elif len(messages) == 5:
        pos = 3
    else :
        raise ValueError('extract content messages length error')
    while(retry_count<3 and code_extracted==False):
        messages[pos] = {"role": "assistant", "content": copy.deepcopy(content)}
        message = {"role": "user", "content": ""}
        message["content"] = f"Enclose the {code_type} code in \n```{code_type}\n```\n, and your response should contain only one ```\n``` section."
        messages[pos+1] = (copy.deepcopy(message))
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        row = token_used(row,response.usage)
        messages[pos]['content'] = copy.deepcopy(content)
        # print(content)
        code_extracted = extract_content(content,code_type)
        log.append(messages)
        retry_count += 1
    if retry_count == 3 and code_extracted == False:
        with open(f"can_not_extract_valid_code_{row_id}.json", "w", encoding="utf-8") as f:
            json.dump(log,f,ensure_ascii=False,indent=2)
        raise ValueError(f"can not extract valid ```{code_type}\n```")
    return code_extracted,messages




def syntax_error_rectification_baseline_construct_row_process(row,row_id,path,lean_path,prompt_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if(row.get("lean4_formalization")) is None:
            return row
        diagnostics = row.get('diagnostics')
        if row.get('syntax_check') == 'pass':
            return row
        elif diagnostics is None:
            return row
        err_msg_str = ''
        for diag in diagnostics[:3]:
            diag_message = diag.get('message')
            full_range = diag.get('fullRange')
            err_msg_str += f"error:\n{diag_message}\n at: {full_range}\n\n"
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.constrcut_baseline_examples_prompt(row['problem'])
        messages.append(copy.deepcopy(message))
        message = {"role": "assistant", "content": ""}
        message["content"] = row['lean4_formalization']
        messages.append(copy.deepcopy(message))
        message = {"role": "user", "content": ""}
        message["content"] = pg.syntax_error_rectification_baseline_prompt(err_msg_str)
        # print(message['content']) # ===============================================================
        messages.append(copy.deepcopy(message))
        print(f"{row_id} waiting for syntax rectify response")
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        row = token_used(row,response.usage)
        # print(content) # ===============================================================
        messages[1] = {'role': 'assistant', 'content': copy.deepcopy(content)}
        print(f"{row_id} waiting for valid lean4 code rectify response")
        lean4_code,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"lean4",copy.deepcopy(content),row_id,row)
        print(f"{row_id} got valid lean4 code rectify response")
        row["lean4_formalization"] = lean4_code
        row['diagnostics'] = None
        row['syntax_check'] = 'invalid'
        return row
    except Exception as e:
        row['syntax_check'] = 'invalid'
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        return row


def syntax_error_rectification_baseline_row_process(row,row_id,path,lean_path,prompt_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if(row.get("lean4_formalization")) is None:
            return row
        diagnostics = row.get('diagnostics')
        if row.get('syntax_check') == 'pass':
            return row
        elif diagnostics is None:
            return row
        err_msg_str = ''
        for diag in diagnostics[:3]:
            diag_message = diag.get('message')
            full_range = diag.get('fullRange')
            err_msg_str += f"error:\n{diag_message}\n at: {full_range}\n\n"
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.baseline_NL_2_lean4_prompt(row,path,lean_path,reduce_or_not=True)
        messages.append(copy.deepcopy(message))
        message = {"role": "assistant", "content": ""}
        message["content"] = row['lean4_formalization']
        messages.append(copy.deepcopy(message))
        message = {"role": "user", "content": ""}
        message["content"] = pg.syntax_error_rectification_baseline_prompt(err_msg_str)
        # print(message['content']) # ===============================================================
        messages.append(copy.deepcopy(message))
        print(f"{row_id} waiting for syntax rectify response")
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        row = token_used(row,response.usage)
        # print(content) # ===============================================================
        messages[1] = {'role': 'assistant', 'content': copy.deepcopy(content)}
        print(f"{row_id} waiting for valid lean4 code rectify response")
        lean4_code,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"lean4",copy.deepcopy(content),row_id,row)
        print(f"{row_id} got valid lean4 code rectify response")
        row["lean4_formalization"] = lean4_code
        row['diagnostics'] = None
        row['syntax_check'] = 'invalid'
        row['semantic_check'] = 'invalid'
        return row
    except Exception as e:
        row['syntax_check'] = 'invalid'
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        return row

def _json_parse_2(used_model,temperature,top_p,messages,semantic_consistency_check_content,row_id,row):
    message = {"role": "assistant", "content": ""}
    message["content"] = semantic_consistency_check_content
    messages.append(copy.deepcopy(message))
    message = {"role": "user", "content": ""}
    message["content"] = ""
    messages.append(copy.deepcopy(message))
    retry_count = 0
    while(retry_count<4):
        try:
            semantic_consistency_check_str = extract_content(semantic_consistency_check_content,"json")
            if semantic_consistency_check_str == False:
                try:
                    semantic_consistency_check = json.loads(semantic_consistency_check_content)
                except:
                    raise ValueError('Can not extract valid \n```json\n```\n sectioin')
            else:
                semantic_consistency_check = json.loads(semantic_consistency_check_str)
            if not semantic_consistency_check.get('consistent_or_not') in ['yes','no']:
                message = {"role": "assistant", "content": ""}
                message["content"] = semantic_consistency_check_content
                messages[3] = copy.deepcopy(message)
                message = {"role": "user", "content": ""}
                message["content"] = "Your JSON response must contain a 'consistent_or_not' field, with its value set to either 'yes' or 'no'."
                # print(f"row {row_id} json do not have reason or recomendation, retry: {retry_count}") # ===========================================================================================
                messages[4] = copy.deepcopy(message)
                response = client.chat.completions.create(
                    model=used_model,
                    messages=messages,
                    temperature = temperature,
                    top_p = top_p,
                    timeout=120
                )
                semantic_consistency_check_content = response.choices[0].message.content
                row = token_used(row,response.usage)
                retry_count += 1
            else:
                if semantic_consistency_check['consistent_or_not'] == 'no':
                    reasons = semantic_consistency_check.get("reasons")
                    recommendations = semantic_consistency_check.get("recommendations")
                    if reasons and recommendations:
                        break
                    else:
                        message = {"role": "assistant", "content": ""}
                        message["content"] = semantic_consistency_check_content
                        messages[3] = copy.deepcopy(message)
                        message = {"role": "user", "content": ""}
                        message["content"] = "You must give reasons and recommendations in your json response, if you think the lean4 code is not fully consistent with the problem."
                        print(f"row {row_id} json do not have reason, retry: {retry_count}") # ===========================================================================================
                        messages[4] = copy.deepcopy(message)
                        response = client.chat.completions.create(
                            model=used_model,
                            messages=messages,
                            temperature = temperature,
                            top_p = top_p,
                            timeout=120
                        )
                        semantic_consistency_check_content = response.choices[0].message.content
                        row = token_used(row,response.usage)
                        retry_count += 1
                else:
                    break
        except Exception as e:
            print(row_id)
            print(e)
            print(semantic_consistency_check_content)
            print('===================================================================================================================================')
            message = {"role": "assistant", "content": ""}
            message["content"] = semantic_consistency_check_content
            messages[3] = copy.deepcopy(message)
            message = {"role": "user", "content": ""}
            message["content"] = f"Do not enclose the lean4 code in ```lean4\n``` section, because that will prevent the extractin of ```json\n``` section!!!"
            print(f"{row_id} json format error, retry: {retry_count}")
            messages[4] = copy.deepcopy(message)
            response = client.chat.completions.create(
                model=used_model,
                messages=messages,
                temperature = temperature,
                top_p = top_p,
                timeout=120
            )
            semantic_consistency_check_content = response.choices[0].message.content
            row = token_used(row,response.usage)
            retry_count += 1
    if retry_count == 4:
        semantic_consistency_check_str = extract_content(semantic_consistency_check_content,"json")
        with open(f"row{row_id}_semantic_check_failed_messages.json", "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
        if semantic_consistency_check_str == False:
            raise ValueError('response json invalid when checking semantic consistency')
        if not semantic_consistency_check.get('consistent_or_not') in ['yes','no'] or semantic_consistency_check.get("reasons") or semantic_consistency_check.get("recommendations"):
            raise ValueError('response json invalid when checking semantic consistency')
        semantic_consistency_check = json.loads(semantic_consistency_check_str)
    return semantic_consistency_check


def baseline_semantic_consistency_check_row_process(row,row_id,back_trans_or_not):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if row.get('semantic_check') != 'invalid':
            return row
        message = {"role": "user", "content": ""}
        problem_info_str = row['problem']
        lean4_code = row['lean4_formalization']
        back_translation = row['lean4_2_NL']
        if back_trans_or_not == False:
            message["content"] = pg.baseline_without_backtranslation_prompt(problem_info_str,lean4_code)
        else:
            message["content"] = pg.baseline_with_backtranslation_prompt(problem_info_str,lean4_code,back_translation)
        messages = []
        messages.append(copy.deepcopy(message))
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )

        content = response.choices[0].message.content
        messages.append({'role': 'assistant', 'content': content})
        json_content = _json_parse_2(used_model,temperature,top_p,messages,content,row_id,row)
        if json_content['consistent_or_not'] == 'yes':
            row['semantic_check'] = 'pass'
        else:
            row['semantic_check'] = 'not_pass'
            print(f'row_{row_id} semantic inconsistent')
        row["semantic_consistency_check"] = json.dumps(json_content,ensure_ascii=False,indent=2)
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        row["semantic_consistency_check"] = None
        row["error_info"] = str(e)
        row['semantic_check'] = 'invalid'
    # print(f'{row_id} done')
    return row

def constrcut_baseline_examples_row_process(row,row_id):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        message = {"role": "user", "content": ""}
        lean4_code = row['example_lean4']
        message["content"] = pg.constrcut_baseline_examples_prompt(lean4_code)
        messages = []
        messages.append(copy.deepcopy(message))
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        messages.append({'role': 'assistant', 'content': content})
        code_extracted,messages = extract_content_retry(used_model,temperature,top_p,messages,'lean4',content,row_id,row)
        row['lean4_formalization'] = code_extracted
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        row["lean4_formalization"] = None
        row["error_info"] = str(e)
    return row

def NL_2_lean4_baseline_row_process(row,row_id,path,lean_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if not row.get('lean4_formalization') is None:
            return row
        message = {"role": "user", "content": ""}
        message["content"] = pg.baseline_NL_2_lean4_prompt(row,path,lean_path)
        messages = []
        messages.append(copy.deepcopy(message))
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        messages.append({'role': 'assistant', 'content': content})
        code_extracted,messages = extract_content_retry(used_model,temperature,top_p,messages,'lean4',content,row_id,row)
        row['lean4_formalization'] = code_extracted
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        row["lean4_formalization"] = None
        row["error_info"] = str(e)
    return row

def semantic_inconsistency_rectification_baseline_row_process(row,row_id,path,lean_path,prompt_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        reasons = json.loads(row['semantic_consistency_check'])["reasons"]
        recommendations = json.loads(row['semantic_consistency_check'])['recommendations']
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.baseline_NL_2_lean4_prompt(row,path,lean_path,reduce_or_not = True)
        messages.append(copy.deepcopy(message))
        message = {"role": "assistant", "content": ""}
        message["content"] = row['lean4_formalization']
        messages.append(copy.deepcopy(message))
        message = {"role": "user", "content": ""}
        message["content"] = pg.semantic_inconsistency_rectification_prompt(reasons,recommendations)
        messages.append(copy.deepcopy(message))
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        row = token_used(row,response.usage)
        messages[1] = {'role': 'assistant', 'content': copy.deepcopy(content)}
        lean4_code,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"lean4",copy.deepcopy(content),row_id,row)
        row["lean4_formalization"] = lean4_code
        if row.get('rectification_retry_count') is None:
            row['rectification_retry_count'] = 0
        row['rectification_retry_count'] += 1
        return row
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        return None

def semantic_check_and_rectification_baseline_row_process(row,row_id,path,lean_path,prompt_path,max_retry):
    try:
        if(row.get("lean4_formalization")) is None:
            return row
        if(row.get("semantic_check")=='pass'):
            return row
        print(f'{row_id} semantic consistency checking') # ===========================================================================
        row = baseline_semantic_consistency_check_row_process(row,row_id,False)
        print(f'{row_id} semantic consistency checked') # ===========================================================================
        if(row.get("semantic_consistency_check") is None):
            row['semantic_check'] = 'invalid'
            return row
        # print(row['lean4_formalization'])
        # print(row['semantic_consistency_check'])
        retry_count = 0
        semantic_consistency_check = json.loads(row['semantic_consistency_check'])
        while(retry_count<max_retry and semantic_consistency_check['consistent_or_not'] != 'yes'):
            print(f'{row_id} semantic rectifing retry:{retry_count}') # ===========================================================================
            # print('================================================================================')
            result = semantic_inconsistency_rectification_baseline_row_process(row,row_id,path,lean_path,prompt_path)
            row = result
            row = baseline_semantic_consistency_check_row_process(row,row_id,False)
            if(row.get("semantic_consistency_check") is None):
                row['semantic_check'] = 'invalid'
                return row
            semantic_consistency_check = json.loads(row['semantic_consistency_check'])
            retry_count +=1
        print(f'{row_id} semantic rectified and checked done') # ===========================================================================
        if semantic_consistency_check.get('consistent_or_not') != 'no':
            row['semantic_check'] = 'pass'
            row['syntax_check'] = 'invalid'
            return row
        else:
            row['semantic_check'] = 'not_pass'
            row['syntax_check'] = 'invalid'
            return row
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        row["semantic_consistency_check"] = None
        row["NL_dict"] = None
        row["lean4_2_NL"] = None
        row['semantic_check'] = 'invalid'
        row['syntax_check'] = 'invalid'
        return row
