from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from threading import Lock
import re
import prompt_generator_for_batch_4qwen as pg
import copy
from openai import OpenAI
import json
import lean4_parse
import pandas as pd
import traceback
import response_validator

api_source = "ppio"
model = "kimik2"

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
    Qwen3_235B = "qwen/qwen3-235b-a22b-fp8"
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

def baseline_experiment_row_process(row,row_id,back_trans_or_not):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if not row.get('baseline_1_check') is None:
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
        # print('get response')
        pattern = r'(Appropriate|Inappropriate)'
        result = re.findall(pattern,content)
        if len(result) == 1 and result[0] in ["Appropriate","Inappropriate"]:
            row['baseline_1_check'] = result
        else:
            messages.append({"role": "user", "content": r"Restate your answer like:\nJudgement: [Your Answer, one of Appropriate, Inappropriate]"})
            for i in range(3):
                print('format error retry')
                response = client.chat.completions.create(
                    model=used_model,
                    messages=messages,
                    temperature = temperature,
                    top_p = top_p,
                    timeout=120
                )
                content = response.choices[0].message.content
                if len(result) == 1 and result[0] in ["Appropriate","Inappropriate"]:
                    row['baseline_1_check'] = result
                    break
        print(row_id,row.get('baseline_1_check'),row['human_label'])
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        row["baseline_1_check"] = None
        row["error_info"] = str(e)
    # print(f'{row_id} done')
    return row

def NL_2_lean4_baseline_row_process(row,row_id):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if not row.get('lean4_formalization') is None:
            return row
        message = {"role": "user", "content": ""}
        problem_info_str = row['problem']
        message["content"] = pg.baseline_NL_2_lean4_prompt(problem_info_str)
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

def classification_row_process(row,row_id):
    stage="classification"
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        message = {"role": "user", "content": ""}
        problem = row.get('problem')
        problem_info_str = row['problem']
        message["content"] = pg.classification_prompt(problem_info_str)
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

        extracted_content = response_validator.response_validate(client,message,messages,used_model,content,stage=stage,batch=True)

        if extracted_content[0] == True:
            row["classification_str"] = extracted_content[1]
        else:
            row["classification_str"] = None
            row["error_info"] = "Too many attempts to get valid JSON format"

    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        row["classification_str"] = None
        row["error_info"] = str(e)
    print(f'{row_id} done')
    return row

def NL_2_lean4_row_process(row,row_id,path,lean_path,prompt_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        message = {"role": "user", "content": ""}
        message["content"] = pg.NL_2_Lean4_prompt(row,path,lean_path,prompt_path)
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
        row = token_used(row,response.usage)
        messages.append({'role': 'assistant', 'content': copy.deepcopy(content)})

        lean4_code,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"lean4",copy.deepcopy(content),row_id,row)
        row["lean4_formalization"] = lean4_code
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        row["lean4_formalization"] = None
    return row

def principle_recheck_row_process(row,row_id,path,lean_path,prompt_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if row.get("lean4_formalization") is None:
            return row
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.NL_2_Lean4_prompt(row,path,lean_path,prompt_path,True)
        messages.append(copy.deepcopy(message))
        message = {"role": "assistant", "content": ""}
        message["content"] = row["lean4_formalization"]
        messages.append(copy.deepcopy(message))
        message = {"role": "user", "content": ""}
        message["content"] = pg.principle_recheck_prompt()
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
        message = {"role": "assistant", "content": ""}
        message["content"] = content
        messages[1] = copy.deepcopy(message)

        lean4_code,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"lean4",copy.deepcopy(content),row_id,row)
        row["lean4_formalization"] = lean4_code
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        row["lean4_formalization"] = None
    return row

def lean4_rewrite_row_process(row,row_id,path,lean_path,prompt_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if row["lean4_formalization"] is None:
            return row
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.NL_2_Lean4_prompt(row,path,lean_path,prompt_path,True)
        messages.append(copy.deepcopy(message))

        rewrite_result = lean4_parse.lean4_enviroment_rewrite(row["lean4_formalization"])
        if rewrite_result == 'error':
            messages = \
                messages + \
                [{"role": "assistant", "content": row["lean4_formalization"]}] + \
                [{"role": "user", "content": "Error, you did not follow the template, pay attention to the noncomputable section."}]
            response = client.chat.completions.create(model=used_model,messages=messages,temperature=temperature,top_p = top_p,timeout=120)
            content = response.choices[0].message.content
            row = token_used(row,response.usage)
            lean4_code,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"lean4",copy.deepcopy(content),row_id,row)
            rewrite_result = lean4_parse.lean4_enviroment_rewrite(lean4_code)
            if rewrite_result == 'error':
                row["lean4_formalization"] = None
                raise ValueError('lean4 rewrite fail')
        row['lean4_formalization'] = rewrite_result
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        row["lean4_formalization"] = None
    return row

def lean4_parse_row_process(row,row_id,path,lean_path,prompt_path):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        row = lean4_rewrite_row_process(row,row_id,path,lean_path,prompt_path)
        if row["lean4_formalization"] is None:
            return row
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.NL_2_Lean4_prompt(row,path,lean_path,prompt_path,True)
        messages.append(copy.deepcopy(message))
        messages.append({"role": "assistant", "content": row["lean4_formalization"]})
        messages.append({"role": "user", "content": ""})

        lean4_code = row["lean4_formalization"]
        error_or_not,parse_result = lean4_parse.lean4_code_parse_and_breakdown(lean4_code)

        if error_or_not == "error":
            for i in range(5):
                messages[2]['content'] = pg.parse_error_info_prompt(row,parse_result)
                response = client.chat.completions.create(
                    model=used_model,
                    messages=messages,
                    temperature = temperature,
                    top_p = top_p,
                    timeout=120
                )
                content = response.choices[0].message.content
                row = token_used(row,response.usage)

                lean4_code,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"lean4",copy.deepcopy(content),row_id,row)
                messages[1]['content'] = lean4_code
                error_or_not,parse_result = lean4_parse.lean4_code_parse_and_breakdown(lean4_code)
                if error_or_not != "error":
                    break
            if i==4 and error_or_not == "error":
                with open(f"row{row_id}_failed_messages.json", "w", encoding="utf-8") as f:
                    json.dump(messages, f, ensure_ascii=False, indent=4)
                raise ValueError("Too much try to get valid lean4 code.")
        row['parsed_content'] = json.dumps(parse_result[0],ensure_ascii=False)
        row['code_breakdown'] = json.dumps(parse_result[1],ensure_ascii=False)
        row['constraints_using_magic_method'] = json.dumps(parse_result[2],ensure_ascii=False)
        row['constraints_with_related_aux_objs'] = json.dumps(parse_result[3],ensure_ascii=False)
        row['aux_funcs_str_dict'] = json.dumps(parse_result[4],ensure_ascii=False)
        row["lean4_formalization"] = lean4_code
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        with open(f"row{row_id}parse_failed.json", "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
        traceback.print_exc()
        row["lean4_formalization"] = None
        row['parsed_content'] = None
        row['code_breakdown'] = None
        row['constraints_using_magic_method'] = None
        row['constraints_with_related_aux_objs'] = None
        row['aux_funcs_str_dict'] = None
    return row

def _lean4_logical_check(used_model,temperature,top_p,row,row_id):
    lean4_code_constraints_dict = json.loads(row['code_breakdown'])
    json_content_list = []
    for key in lean4_code_constraints_dict.keys():
        for i in range(3):
            lean4_code = lean4_code_constraints_dict[key]
            messages = []
            message = {"role": "user", "content": ""}
            message["content"] = pg.lean4_logical_check_prompt(lean4_code)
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
            messages.append({"role": "assistant", "content": copy.deepcopy(content)})
            message = {"role": "user", "content": ""}
            message["content"] = pg.lean4_logical_error_recommendation_prompt()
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
            messages.append({"role": "assistant", "content": copy.deepcopy(content)})
            messages.append({"role": "user", "content":''})
            json_content,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"json",copy.deepcopy(content),row_id,row)
            logic_check = json.loads(json_content)
            if logic_check.get('logical_error_or_not') != None and logic_check['logical_error_or_not'] == 'no':
                continue
            else:
                json_content_list.append((logic_check,key))
                break
    
    return json_content_list

def _lean4_2_NL(used_model,temperature,top_p,row,row_id,prompt_path):
    lean4_code_constraints_dict = json.loads(row['code_breakdown'])
    constraints_with_related_aux_objs = json.loads(row['constraints_with_related_aux_objs'])
    lean4_formalization = row['lean4_formalization']
    mathematcal_system_lean4_code = lean4_formalization.split("-->>declare_auxiliary_functions_or_predicates")[0]
    NL_dict = {}
    messages = []
    message = {"role": "user", "content": ""}
    message["content"] = pg.lean4_2_NL_system_prompt(mathematcal_system_lean4_code,prompt_path)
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
    messages.append({"role": "assistant", "content": copy.deepcopy(content)})
    markdown_content,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    NL_dict['MySystem'] = markdown_content
    for key in lean4_code_constraints_dict.keys():
        related_aux_func_names = []
        for constraint in constraints_with_related_aux_objs:
            if constraint['name'] == key:
                for related_aux_func in constraint['rela_aux_obj']:
                    related_aux_func_names.append(related_aux_func['name'])
                break
        lean4_code_per_cons = lean4_code_constraints_dict[key]
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.lean4_2_NL_per_cons_prompt(lean4_code_per_cons,pg.magic_method_or_not_prompt(row,'lean4_2_NL'),prompt_path)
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
        messages.append({'role': 'assistant', 'content': copy.deepcopy(content)})

        messages.append({'role': 'user', 'content': pg.translation_recheck_prompt()})
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        row = token_used(row,response.usage)
        messages[1] = {"role": "assistant", "content": copy.deepcopy(content)}
        # print(content) # =============================================================================================

        markdown_content,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
        NL_dict[key] = markdown_content
    return NL_dict

def _constraints_check(used_model,temperature,top_p,row,row_id,NL_dict,sol_obj):
    lean4_code_constraints_dict = json.loads(row['code_breakdown'])
    constraints_name = list(lean4_code_constraints_dict.keys())
    original_problem = row['problem']
    constraints_consistency_check_dict = {}
    for key in lean4_code_constraints_dict.keys():
        constraints_name_list = [x for x in constraints_name if x != key]
        lean4_code_per_cons = lean4_code_constraints_dict[key]
        _NL_dict = copy.deepcopy(NL_dict)
        lean4_2_NL = _NL_dict.pop(key)
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.constraints_check_prompt(lean4_code_per_cons,original_problem,lean4_2_NL,constraints_name_list,_NL_dict,sol_obj)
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
        messages.append({'role': 'assistant', 'content': copy.deepcopy(content)})
        message = {"role": "user", "content": ""}
        message["content"] = pg.constraints_consistency_check_prompt(constraints_name_list)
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
        json_content = _json_parse_2(used_model,temperature,top_p,messages,content,row_id,row)
        if json_content['consistent_or_not'] == 'no':
            constraints_consistency_check_dict[key] = json_content
    return constraints_consistency_check_dict

def _constraints_combination(used_model,temperature,top_p,NL_dict,system,row_id,row):
    NL_list = list(NL_dict.values())
    if(len(NL_list) == 1):
        return NL_list[0]
    current_combined_constraints = ""
    # First constraints combination
    messages = []
    message = {"role": "user", "content": ""}
    message["content"] = pg.constraints_combination_prompt(system,NL_list[0],NL_list[1])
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
    messages.append({"role": "assistant", "content": copy.deepcopy(content)})
    # print(content) # =============================================================================================

    markdown_content,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    current_combined_constraints = markdown_content

    # Following constraints combination
    i = 2
    while(i<len(NL_list)):
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.constraints_combination_prompt(system,current_combined_constraints,NL_list[i])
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
        # print(content) # =============================================================================================
        messages.append({"role": "assistant", "content": copy.deepcopy(content)})

        markdown_content,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
        current_combined_constraints = markdown_content
        i = i + 1
    return current_combined_constraints

def _NL_problem_restate(system,constraint,row,aux_func_NL):
    NL_problem_restate_str = """
### This is a mathematcal system and some constraint as well as a problem requirement :
#### Mathematical system:
@system

#### Auxiliary fuctions:
@aux_funcs

#### Constraint:
@constraint

#### Problem requirement :
Povide a solution such that: after applying these constraints to any given such system ( which means @concrete_instances are all concrete values under the constraints above), the solution can make the following expression hold:
@problem_statement_consequence

"""
    problem_statement_consequence_pattern = r"→([\s\S]*?)$"
    parsed_content = json.loads(row['parsed_content'])
    problem_statement_consequence = re.findall(problem_statement_consequence_pattern, parsed_content['parsed_declare_the_problem_statement'][0]['expr_body'])[0].strip()
    objs_dict = parsed_content['parsed_declare_mathematical_system'][0]['obj_names']
    concrete_instances = []
    set_pattern = r"[sS]et"
    for key in objs_dict:
        if re.findall(set_pattern,objs_dict[key]) == []:
            concrete_instances.append(key)
    NL_problem_restate_str = NL_problem_restate_str.replace("@system",system)\
        .replace("@constraint",constraint)\
        .replace("@concrete_instances",str(concrete_instances))\
        .replace("@problem_statement_consequence",problem_statement_consequence)\
        .replace("@aux_funcs",aux_func_NL)
    return NL_problem_restate_str

def __difference_find_out_obj_coresp(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj):
    messages = []
    message_log = ""
    message = {"role": "user", "content": ""}
    message["content"] = pg.difference_find_out_obj_coresp_prompt(row["problem"],restated_problem,sol_obj)
    # print(message['content']) # =======================================================================================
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
    message_log = [content]
    previous_analysis,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    return previous_analysis,message_log

def __difference_find_out_constraints(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj):
    messages = []
    message_log = ""
    message = {"role": "user", "content": ""}
    message["content"] = pg.difference_find_out_constraints_prompt(row["problem"],restated_problem,sol_obj)
    # print(message['content']) # =======================================================================================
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
    message_log = [content]
    previous_analysis,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    return previous_analysis,message_log

def __difference_find_out_solution(used_model,temperature,top_p,restated_problem,row,row_id,previous_analysis,sol_obj):
    messages = []
    message_log = ""
    message = {"role": "user", "content": ""}
    message["content"] = pg.difference_find_out_solution_prompt(row["problem"],restated_problem,previous_analysis,sol_obj)
    # print(message['content']) # =======================================================================================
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
    message_log = [content]
    semantic_discrepencies,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    return semantic_discrepencies,message_log

def __difference_find_out(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj):
    message_log = []
    # previous_analysis,msg_log = __difference_find_out_obj_coresp(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj)
    # message_log += copy.deepcopy(msg_log)
    semantic_discrepencies,msg_log = __difference_find_out_constraints(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj)
    message_log += copy.deepcopy(msg_log)
    # semantic_discrepencies,msg_log = __difference_find_out_solution(used_model,temperature,top_p,restated_problem,row,row_id,previous_analysis,sol_obj)
    # message_log += copy.deepcopy(msg_log)
    return semantic_discrepencies,message_log

def ___difference_find_out(used_model,temperature,top_p,restated_problem,row,row_id):
    messages = []
    message_log = ""
    message = {"role": "user", "content": ""}
    message["content"] = pg.difference_find_out_prompt(row["problem"],restated_problem)
    # print(message['content']) # =======================================================================================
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
    message_log = content
    potential_sementic_discrepencies,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    return potential_sementic_discrepencies,message_log

def __semantic_consistency_analysis(used_model,temperature,top_p,restated_problem,row,row_id,potential_sementic_discrepencies,sol_obj):
    lean4_code = row['lean4_formalization']
    messages = []
    message = {"role": "user", "content": ""}
    rectification_explain = row.get('rectification_explain')
    former_judgement = row.get('former_judgement')
    message["content"] = pg.semantic_consistency_analyse_prompt(lean4_code,pg.magic_method_or_not_prompt(row,'consistency_check'),rectification_explain,former_judgement,row["problem"],potential_sementic_discrepencies,sol_obj)
    messages.append(copy.deepcopy(message))
    response = client.chat.completions.create(
        model=used_model,
        messages=messages,
        temperature = temperature,
        top_p = top_p,
        timeout=120
    )
    content = response.choices[0].message.content
    message_log = [content]
    row = token_used(row,response.usage)
    sementic_discrepencies,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    return sementic_discrepencies,message_log

def __semantic_consistency_reanalysis(used_model,temperature,top_p,restated_problem,row,row_id,potential_sementic_discrepencies,sol_obj):
    lean4_code = row['lean4_formalization']
    messages = []
    message = {"role": "user", "content": ""}
    rectification_explain = row.get('rectification_explain')
    former_judgement = row.get('former_judgement')
    message["content"] = pg.semantic_consistency_reanalyse_prompt(lean4_code,pg.magic_method_or_not_prompt(row,'consistency_check'),rectification_explain,former_judgement,row["problem"],potential_sementic_discrepencies,sol_obj)
    messages.append(copy.deepcopy(message))
    response = client.chat.completions.create(
        model=used_model,
        messages=messages,
        temperature = temperature,
        top_p = top_p,
        timeout=120
    )
    content = response.choices[0].message.content
    message_log = [content]
    row = token_used(row,response.usage)
    return content,message_log,messages

def __semantic_consistency_determination(used_model,temperature,top_p,restated_problem,row,row_id,sementic_discrepencies,sol_obj):
    lean4_code = row['lean4_formalization']
    messages = []
    message = {"role": "user", "content": ""}
    rectification_explain = row.get('rectification_explain')
    former_judgement = row.get('former_judgement')
    message["content"] = pg.semantic_consistency_check_prompt_1(lean4_code,pg.magic_method_or_not_prompt(row,'consistency_check'),rectification_explain,former_judgement,row["problem"],sementic_discrepencies,sol_obj)
    messages.append(copy.deepcopy(message))
    response = client.chat.completions.create(
        model=used_model,
        messages=messages,
        temperature = temperature,
        top_p = top_p,
        timeout=120
    )
    content = response.choices[0].message.content
    message_log = [content]
    row = token_used(row,response.usage)
    return messages,content,message_log

def __discrepancies_in_segment_combination(used_model,temperature,top_p,row,row_id,discrepancies_in_segment):
    discrepancies_in_segment_str = ""
    for key in discrepancies_in_segment.keys():
        if isinstance(discrepancies_in_segment[key]["discrepancies"],list):
            discrepancies_in_segment[key]["discrepancies"] = "\n".join(discrepancies_in_segment[key]["discrepancies"])
        discrepancies_in_segment_str += f"Some discrepancies exists in`{key}`:\n" + discrepancies_in_segment[key]["discrepancies"] + "\n"
    messages = []
    message = {"role": "user", "content": ""}
    message["content"] = pg.discrepancies_in_segment_combination_prompt(discrepancies_in_segment)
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
    discrepancies_in_segment_combined,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    return discrepancies_in_segment_combined

def __discrepancies_merge(used_model,temperature,top_p,row,row_id,semantic_discrepancies_in_segment,sementic_discrepencies):
    messages = []
    message = {"role": "user", "content": ""}
    message["content"] = pg.discrepancies_merge_prompt(semantic_discrepancies_in_segment,sementic_discrepencies)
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
    discrepancies_merged,msg = extract_content_retry(used_model,temperature,top_p,copy.deepcopy(messages),"markdown",copy.deepcopy(content),row_id,row)
    return discrepancies_merged


def _semantic_consistency_check(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj,discrepancies_in_segment):
    message_log = []
    potential_sementic_discrepencies,msg_log = __difference_find_out(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj)
    message_log += copy.deepcopy(msg_log)
    sementic_discrepencies,msg_log = __semantic_consistency_analysis(used_model,temperature,top_p,restated_problem,row,row_id,potential_sementic_discrepencies,sol_obj)
    message_log += copy.deepcopy(msg_log)
    if discrepancies_in_segment != {}:
        discrepancies_in_segment_combined = __discrepancies_in_segment_combination(used_model,temperature,top_p,row,row_id,discrepancies_in_segment)
        semantic_discrepancies_in_segment,msg_log = __semantic_consistency_analysis(used_model,temperature,top_p,restated_problem,row,row_id,discrepancies_in_segment_combined,sol_obj)
        message_log += copy.deepcopy(msg_log)
        discrepancies_merged = __discrepancies_merge(used_model,temperature,top_p,row,row_id,semantic_discrepancies_in_segment,sementic_discrepencies)
    else:
        discrepancies_merged = sementic_discrepencies
    messages,semantic_consistency_check_content,msg_log = __semantic_consistency_determination(used_model,temperature,top_p,restated_problem,row,row_id,discrepancies_merged,sol_obj)
    message_log += copy.deepcopy(msg_log)
    return messages,semantic_consistency_check_content,message_log

def _semantic_discrepancy_existence_recheck(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj,semantic_consistency_check):
    message_log = []
    critical_discrepancies = {"discrepancies":[],"recommendations":[]}
    for discrepancy in semantic_consistency_check["discrepancies"]:
        lean4_code = row['lean4_formalization']
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.discrepancy_recheck_prompt(lean4_code,row["problem"],discrepancy)
        messages.append(copy.deepcopy(message))
        response = client.chat.completions.create(
            model=used_model,
            messages=messages,
            temperature = temperature,
            top_p = top_p,
            timeout=120
        )
        content = response.choices[0].message.content
        message_log += [content]
        row = token_used(row,response.usage)
        sementic_discrepency_json = _json_parse_3(used_model,temperature,top_p,messages,content,row_id,row)
        if sementic_discrepency_json['discrepancy_exist_or_not'] == 'yes':
            critical_discrepancies["discrepancies"].append(sementic_discrepency_json['discrepancy'])
            critical_discrepancies["recommendations"].append(sementic_discrepency_json['recommendation'])
    return critical_discrepancies,message_log

def _semantic_consistency_recheck(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj,semantic_consistency_check):
    message_log = []
    critical_discrepancies = []
    for reason in semantic_consistency_check["discrepancies"]:
        sementic_discrepency_str,msg_log,messages = __semantic_consistency_reanalysis(used_model,temperature,top_p,restated_problem,row,row_id,reason,sol_obj)
        message_log += msg_log
        sementic_discrepency_json = _json_parse_3(used_model,temperature,top_p,messages,sementic_discrepency_str,row_id,row)
        if sementic_discrepency_json['discrepancy_level'] == 'critical':
            critical_discrepancies.append(reason)
    if critical_discrepancies != []:
        discrepancies_merged = "\n".join(critical_discrepancies)
        messages,semantic_consistency_check_content,msg_log = __semantic_consistency_determination(used_model,temperature,top_p,restated_problem,row,row_id,discrepancies_merged,sol_obj)
        message_log += msg_log
        return messages,semantic_consistency_check_content,message_log
    else:
        messages = []
        semantic_consistency_check_content = '```json\n{"consistency_level":"level_1","discrepancies":[],"recommendations":[]}\n```'
        message_log = []
        return messages,semantic_consistency_check_content,message_log

def _json_parse_3(used_model,temperature,top_p,messages,sementic_discrepency_content,row_id,row):
    message = {"role": "assistant", "content": ""}
    message["content"] = sementic_discrepency_content
    messages.append(copy.deepcopy(message))
    message = {"role": "user", "content": ""}
    message["content"] = ""
    messages.append(copy.deepcopy(message))
    retry_count = 0
    while(retry_count<4):
        try:
            sementic_discrepency_str = extract_content(sementic_discrepency_content,"json")
            if sementic_discrepency_str == False:
                try:
                    semantic_consistency_recheck = json.loads(sementic_discrepency_content)
                except:
                    raise ValueError('Can not extract valid \n```json\n```\n sectioin')
            else:
                semantic_consistency_recheck = json.loads(sementic_discrepency_str)
            if not semantic_consistency_recheck.get('discrepancy_exist_or_not') in ['yes','no']:
                message = {"role": "assistant", "content": ""}
                message["content"] = sementic_discrepency_content
                messages[1] = copy.deepcopy(message)
                message = {"role": "user", "content": ""}
                message["content"] = "Your JSON response must contain a 'discrepancy_exist_or_not' field, with its value set to either 'yes' or 'no'."
                messages[2] = copy.deepcopy(message)
                response = client.chat.completions.create(
                    model=used_model,
                    messages=messages,
                    temperature = temperature,
                    top_p = top_p,
                    timeout=120
                )
                sementic_discrepency_content = response.choices[0].message.content
                row = token_used(row,response.usage)
                retry_count += 1
            elif semantic_consistency_recheck.get('discrepancy_exist_or_not') == 'yes':
                recommendation = semantic_consistency_recheck.get('recommendation')
                discrepancy = semantic_consistency_recheck.get('discrepancy')
                if (recommendation is None) or (discrepancy is None) or (recommendation == '') or (discrepancy == ''):
                    message = {"role": "assistant", "content": ""}
                    message["content"] = sementic_discrepency_content
                    messages[1] = copy.deepcopy(message)
                    message = {"role": "user", "content": ""}
                    message["content"] = "Your JSON response must contain a 'discrepancy' field and a 'recommendation' field(with content), if you think the discrepancy do exist."
                    messages[2] = copy.deepcopy(message)
                    response = client.chat.completions.create(
                        model=used_model,
                        messages=messages,
                        temperature = temperature,
                        top_p = top_p,
                        timeout=120
                    )

                    sementic_discrepency_content = response.choices[0].message.content
                    row = token_used(row,response.usage)
                    retry_count += 1
                else:
                    break
            else:
                break
        except Exception as e:
            print(row_id)
            print(e)
            print(sementic_discrepency_content)
            print("======================================================================================================================================")
            message = {"role": "assistant", "content": ""}
            message["content"] = sementic_discrepency_content
            messages[1] = copy.deepcopy(message)
            message = {"role": "user", "content": ""}
            message["content"] = f"Do not enclose the lean4 code in ```lean4\n``` section, because that will prevent the extractin of ```json\n``` section!!!"
            print(f"{row_id} json format error, retry: {retry_count}")
            messages[2] = copy.deepcopy(message)
            response = client.chat.completions.create(
                model=used_model,
                messages=messages,
                temperature = temperature,
                top_p = top_p,
                timeout=120
            )
            sementic_discrepency_content = response.choices[0].message.content
            row = token_used(row,response.usage)
            retry_count += 1
    if retry_count == 4:
        sementic_discrepency_str = extract_content(sementic_discrepency_content,"json")
        if sementic_discrepency_str == False:
            with open(f"row{row_id}__semantic_consistency_recheck_failed_messages.json", "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=2)
            raise ValueError('response json invalid when rechecking semantic consistency')
        semantic_consistency_recheck = json.loads(sementic_discrepency_str)
    return semantic_consistency_recheck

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
                    reasons = semantic_consistency_check.get("discrepancies")
                    if reasons != None and reasons != '':
                        break
                    else:
                        message = {"role": "assistant", "content": ""}
                        message["content"] = semantic_consistency_check_content
                        messages[3] = copy.deepcopy(message)
                        message = {"role": "user", "content": ""}
                        message["content"] = "You must give reasons in your json response, if you think the lean4 code is not fully consistent with the problem."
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
        semantic_consistency_check = json.loads(semantic_consistency_check_str)
    return semantic_consistency_check

def _json_parse(used_model,temperature,top_p,messages,semantic_consistency_check_content,row_id,row):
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
            if not semantic_consistency_check.get('consistency_level') in ['level_1','level_2','level_3']:
                message = {"role": "assistant", "content": ""}
                message["content"] = semantic_consistency_check_content
                messages[1] = copy.deepcopy(message)
                message = {"role": "user", "content": ""}
                message["content"] = "Your JSON response must contain a 'consistency_level' field, with its value set to either 'level_1', 'level_2', or 'level_3''."
                messages[2] = copy.deepcopy(message)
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
                if semantic_consistency_check['consistency_level'] != 'level_1':
                    reasons = semantic_consistency_check.get("discrepancies")
                    recommendations = semantic_consistency_check.get('recommendations')
                    if isinstance(reasons,list) and isinstance(recommendations,list) and reasons != None and recommendations != None and reasons != '' and recommendations != '':
                        break
                    else:
                        message = {"role": "assistant", "content": ""}
                        message["content"] = semantic_consistency_check_content
                        messages[1] = copy.deepcopy(message)
                        message = {"role": "user", "content": ""}
                        message["content"] = "You must give reasons and recommendations in your json response, if you think the lean4 code is not fully consistent with the problem.And your reasons or recommendations must be enclosed in a list."
                        print(f"row {row_id} json do not have reason or recomendation, retry: {retry_count}") # ===========================================================================================
                        messages[2] = copy.deepcopy(message)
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
            message = {"role": "assistant", "content": ""}
            message["content"] = semantic_consistency_check_content
            messages[1] = copy.deepcopy(message)
            message = {"role": "user", "content": ""}
            message["content"] = f"Do not enclose the lean4 code in ```lean4\n``` section, because that will prevent the extractin of ```json\n``` section!!!"
            print(f"{row_id} json format error, retry: {retry_count}")
            messages[2] = copy.deepcopy(message)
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
        if semantic_consistency_check_str == False:
            with open(f"row{row_id}_semantic_check_failed_messages.json", "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=2)
            raise ValueError('response json invalid when checking semantic consistency')
        semantic_consistency_check = json.loads(semantic_consistency_check_str)
    return semantic_consistency_check

def _process_logic_error(logic_check):
    reasons = ''
    recommendations = ''
    for (lc,key) in logic_check:
        if lc.get("discrepancies") != None and lc.get('recommendations') != None:
            reasons += f"{key} logic error:" + lc.get("discrepancies") + '\n'
            recommendations += f"recommendations for {key}:" + lc.get('recommendations') + '\n'
    semantic_consistency_check = {
    "consistency_level" : "level_3",
    "discrepancies" : reasons,
    "recommendations" : recommendations
    }
    print(json.dumps(semantic_consistency_check,ensure_ascii=False))
    return json.dumps(semantic_consistency_check,ensure_ascii=False)

def _aux_funcs_2_NL(used_model,temperature,top_p,row,row_id,prompt_path):
    lean4_code = row['lean4_formalization']
    declare_auxiliary_types = lean4_parse.split_lean4_string_by_separators(lean4_code)['declare_auxiliary_types']
    aux_funcs = json.loads(row['aux_funcs_str_dict'])
    if aux_funcs == {}:
        return ""
    aux_lean4_code = ""
    for key in aux_funcs.keys():
        aux_lean4_code += aux_funcs[key] + "\n\n"
    messages = []
    message = {"role": "user", "content": ""}
    message["content"] = pg.aux_funcs_NL_prompt(declare_auxiliary_types,aux_lean4_code)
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
    markdown_content,msg_log = extract_content_retry(used_model,temperature,top_p,messages,"markdown",content,row_id,row)
    aux_funcs_NL = markdown_content
    return aux_funcs_NL

def _aux_funcs_check(used_model,temperature,top_p,row,row_id,prompt_path):
    aux_funcs = json.loads(row['aux_funcs_str_dict'])
    aux_funcs_check_dict = {}
    for key in aux_funcs.keys():
        lean4_code = aux_funcs[key]
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.aux_func_consistency_analyse_prompt(key,lean4_code,row['problem'])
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
        messages.append({'role': 'assistant', 'content': copy.deepcopy(content)})
        message = {"role": "user", "content": ""}
        message["content"] = pg.aux_func_consistency_check_prompt(key)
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
        messages.append({'role': 'assistant', 'content': copy.deepcopy(content)})
        json_content = _json_parse_2(used_model,temperature,top_p,messages,content,row_id,row)
        if json_content['consistent_or_not'] == 'no':
            aux_funcs_check_dict[key] = json_content
    return aux_funcs_check_dict

def logical_check_row_process(row,row_id):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        logic_check = _lean4_logical_check(used_model,temperature,top_p,row,row_id)
        if logic_check != []:
            row['logic_check'] = 'not_pass'
            # row['logic_error'] = json.dumps(logic_check)
            row['semantic_check'] = 'not_pass'
            row["semantic_consistency_check"] = _process_logic_error(logic_check)
        else:
            row['logic_check'] = 'pass'
    except Exception as e:
            print(f'logical check error:{e}')
            # row['logic_error'] = None
            row['semantic_check'] = 'invalid'
            row["semantic_consistency_check"] = None
    return row


def semantic_consistency_check_row_process(row,row_id,path,lean_path,prompt_path,check_only):
    temperature = 0.7
    top_p = 0.8
    row = row.copy()
    try:
        # if row.get('semantic_check') != 'error':
        #     return row
        if row.get('parsed_content') is None:
            return row
        if row.get('semantic_check') != 'invalid':
            return row
        if check_only == True and row.get('syntax_check') != 'pass':
            return row
        # if row.get('lean4_2_NL'):
        #     NL_dict = row['NL_dict']
        #     restated_problem = row['lean4_2_NL']
        #     aux_funcs_NL = _aux_funcs_2_NL(used_model,temperature,top_p,row,row_id,prompt_path)
        else:
            msg_log = []
            # obj_names = parsed_content['parsed_declare_mathematical_system'][0]['obj_names'].keys()
            sol_obj = None
            # print(f"{row_id} lean4 to NL")
            aux_funcs_NL = _aux_funcs_2_NL(used_model,temperature,top_p,row,row_id,prompt_path)
            aux_funcs_check_dict = _aux_funcs_check(used_model,temperature,top_p,row,row_id,prompt_path)
            NL_dict = _lean4_2_NL(used_model,temperature,top_p,row,row_id,prompt_path)
            constraints_consistency_check_dict = _constraints_check(used_model,temperature,top_p,row,row_id,NL_dict,sol_obj)
            discrepancies_in_segment = aux_funcs_check_dict | constraints_consistency_check_dict
            _NL_dict = copy.deepcopy(NL_dict)
            system = _NL_dict.pop("MySystem")
            # print(f"{row_id} constraint combining")
            combined_constraints = _constraints_combination(used_model,temperature,top_p,_NL_dict,system,row_id,row)
            restated_problem = _NL_problem_restate(system,combined_constraints,row,aux_funcs_NL)
        # print(f"{row_id} determing consistency")
        messages,semantic_consistency_check_content,message_log = _semantic_consistency_check(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj,discrepancies_in_segment)
        msg_log += message_log
        # print(f"{row_id} json parsing")
        semantic_consistency_check = _json_parse(used_model,temperature,top_p,messages,semantic_consistency_check_content,row_id,row)
        if semantic_consistency_check['consistency_level'] != "level_1":
            critical_discrepancies,message_log = _semantic_discrepancy_existence_recheck(used_model,temperature,top_p,restated_problem,row,row_id,sol_obj,semantic_consistency_check)
            if critical_discrepancies['discrepancies'] != []:
                critical_discrepancies['consistency_level'] = semantic_consistency_check['consistency_level']
            else:
                critical_discrepancies['rechecked'] = True
                critical_discrepancies['consistency_level'] = "level_1"
            semantic_consistency_check = critical_discrepancies
            msg_log += ["_semantic_discrepancy_existence_recheck\n"]
            msg_log += message_log
        # print(f"{row_id} consistency check done")
        # print(content) # =================================================================================================
        row["consistency_analysis"] = json.dumps(msg_log,ensure_ascii=False)
        row["semantic_consistency_check"] = json.dumps(semantic_consistency_check,ensure_ascii=False)
        row["NL_dict"] = json.dumps(NL_dict,ensure_ascii=False)
        row["lean4_2_NL"] = restated_problem
        if semantic_consistency_check['consistency_level'] != 'level_3':
            row['semantic_check'] = 'pass'
        else:
            row['semantic_check'] = 'not_pass'
        return row
    except Exception as e:
        print(f"Row {row_id} failed when checking semantic consistency: {str(e)}")
        traceback.print_exc()
        # row["consistency_analysis"] = None
        row["semantic_consistency_check"] = None
        row["NL_dict"] = None
        row["lean4_2_NL"] = None
        row['NL_aux_dict'] = None
        row['semantic_check'] = 'invalid'
        row["constraints_check"] = None
        return row

def extract_remain_content(content):
    code_pattern = r"```" + r'lean4' + r"\n([\s\S]*?)```\s*"
    remain_content = re.sub(code_pattern, r"<lean4_code>\n",content)
    return remain_content

def semantic_inconsistency_rectification_row_process(row,row_id,path,lean_path,prompt_path,previous_recommendations):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        reasons = json.loads(row['semantic_consistency_check'])["discrepancies"]
        recommendations = json.loads(row['semantic_consistency_check'])['recommendations']
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.NL_2_Lean4_prompt(row,path,lean_path,prompt_path,reduce_or_not = True)
        messages.append(copy.deepcopy(message))
        message = {"role": "assistant", "content": ""}
        message["content"] = row['lean4_formalization']
        messages.append(copy.deepcopy(message))
        message = {"role": "user", "content": ""}
        message["content"] = pg.semantic_inconsistency_rectification_prompt(reasons,recommendations,previous_recommendations)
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
        remain_content = extract_remain_content(content)
        row['rectification_explain'] = remain_content
        row["lean4_formalization"] = lean4_code
        if row.get('rectification_retry_count') is None:
            row['rectification_retry_count'] = 0
        row['rectification_retry_count'] += 1
        return row
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        return None


def lean4_generation_row_process(row,row_id,path,lean_path,prompt_path):
    if row.get('lean4_formalization'):
        return row
    result = NL_2_lean4_row_process(row,row_id,path,lean_path,prompt_path)
    if result.get('lean4_formalization') is None:
        return row
    # result = principle_recheck_row_process(result,row_id,path,lean_path,prompt_path) # principle recheck is not helping.
    result = lean4_parse_row_process(result,row_id,path,lean_path,prompt_path)
    return result

def logical_check_and_rectification_row_process(row,row_id,path,lean_path,prompt_path,max_retry):
    try:
        if(row.get("lean4_formalization")) is None:
            return row
        if(row.get("semantic_check")!='invalid'):
            return row
        print(f'{row_id} logical error checking') # ===========================================================================
        row = logical_check_row_process(row,row_id)
        if(row.get("logical_check") is None):
            row['logical_check'] = 'not_pass'
            return row
        elif(row.get("logical_check") == 'pass'):
            return row
        # print(row['lean4_formalization'])
        # print(row['semantic_consistency_check'])
        retry_count = 0
        semantic_consistency_check = json.loads(row['semantic_consistency_check'])
        previous_recommendations = ""
        while(retry_count<max_retry and semantic_consistency_check['consistency_level']=='level_3'):
            print(f'{row_id} semantic rectifing retry:{retry_count}') # ===========================================================================
            # print('================================================================================')
            result = semantic_inconsistency_rectification_row_process(row,row_id,path,lean_path,prompt_path,previous_recommendations)
            previous_recommendations += semantic_consistency_check['recommendations'] + '\n'
            if result is None:
                retry_count +=1
            else:
                row = result
                print(f'{row_id} semantic rectified and parsing retry:{retry_count}') # ===========================================================================
                result = lean4_parse_row_process(row,row_id,path,lean_path,prompt_path)
                if result['lean4_formalization'] is None:
                    result['semantic_check'] = 'invalid'
                    return result
                else:
                    row = result
                row['former_judgement'] = copy.deepcopy(row["semantic_consistency_check"])
                row["semantic_consistency_check"] = None
                row["NL_dict"] = None
                row["lean4_2_NL"] = None
                print(f'{row_id} semantic rectified and checking retry:{retry_count}') # ===========================================================================
                row = logical_check_row_process(row,row_id)
                if(row.get("logical_check") is None):
                    row['logical_check'] = 'not_pass'
                    return row
                semantic_consistency_check = json.loads(row['semantic_consistency_check'])
                retry_count +=1
        print(f'{row_id} logical error rectified and checked done') # ===========================================================================
        if semantic_consistency_check.get('consistency_level') != 'level_3':
            row['logical_check'] = 'pass'
            return row
        else:
            row['logical_check'] = 'not_pass'
            return row
    except Exception as e:
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        row["semantic_consistency_check"] = None
        row["NL_dict"] = None
        row["lean4_2_NL"] = None
        row['logical_check'] = 'error'
        return row


def semantic_check_and_rectification_row_process(row,row_id,path,lean_path,prompt_path,max_retry):
    try:
        if(row.get("lean4_formalization")) is None:
            return row
        if(row.get("semantic_check")=='pass'):
            return row
        print(f'{row_id} semantic consistency checking') # ===========================================================================
        row = semantic_consistency_check_row_process(row,row_id,path,lean_path,prompt_path,False)
        print(f'{row_id} semantic consistency checked') # ===========================================================================
        if(row.get("semantic_consistency_check") is None):
            row['semantic_check'] = 'invalid'
            return row
        # print(row['lean4_formalization'])
        # print(row['semantic_consistency_check'])
        retry_count = 0
        semantic_consistency_check = json.loads(row['semantic_consistency_check'])
        previous_recommendations = ""
        while(retry_count<max_retry and semantic_consistency_check['consistency_level'] != 'level_1'):
            print(f'{row_id} semantic rectifing retry:{retry_count}') # ===========================================================================
            # print('================================================================================')
            result = semantic_inconsistency_rectification_row_process(row,row_id,path,lean_path,prompt_path,previous_recommendations)
            # previous_recommendations += semantic_consistency_check['recommendations'] + '\n'
            if result is None:
                retry_count +=1
            else:
                row = result
                print(f'{row_id} semantic rectified and parsing retry:{retry_count}') # ===========================================================================
                result = lean4_parse_row_process(row,row_id,path,lean_path,prompt_path)
                if result['lean4_formalization'] is None:
                    result['semantic_check'] = 'invalid'
                    result['syntax_check'] = 'invalid'
                    return result
                else:
                    row = result
                row['former_judgement'] = copy.deepcopy(row["semantic_consistency_check"])
                row["semantic_consistency_check"] = None
                row["NL_dict"] = None
                row["lean4_2_NL"] = None
                row['semantic_check'] = 'invalid'
                row['syntax_check'] = 'invalid'
                print(f'{row_id} semantic rectified and checking retry:{retry_count}') # ===========================================================================
                row = semantic_consistency_check_row_process(row,row_id,path,lean_path,prompt_path,False)
                if(row.get("semantic_consistency_check") is None):
                    row['semantic_check'] = 'invalid'
                    return row
                semantic_consistency_check = json.loads(row['semantic_consistency_check'])
                retry_count +=1
        print(f'{row_id} semantic rectified and checked done') # ===========================================================================
        if semantic_consistency_check.get('consistency_level') != 'level_3':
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

def _find_out_where_the_error_occured(full_range,parsed_content,lean4_code):
    errored_line = full_range['start']['line']
    lines = lean4_code.split('\n')
    steps = ["declare_enviroment","declare_auxiliary_types","declare_mathematical_system","declare_auxiliary_functions_or_predicates","declare_constraints","declare_the_problem_statement"]
    step_idx = 1
    segment_pointer = 0
    section_ranges = []
    for i in range(len(lines)):
        if lines[i].strip().startswith("-->>"):
            if lines[i].endswith(steps[step_idx]):
                section_ranges.append((segment_pointer,i))
                segment_pointer = i
                step_idx += 1
    section_ranges.append((segment_pointer,i))
    for step in range(len(section_ranges)):
        start = section_ranges[step][0]
        end = section_ranges[step][1]
        if start <= errored_line and errored_line < end:
            errored_step = step
            break
    if errored_step == 0:
        return "section declare_enviroment"
    elif errored_step == 1:
        return "section declare_auxiliary_types"
    elif errored_step == 2:
        return "structure MySystem"
    parsed_content = json.loads(parsed_content)
    parsed_auxiliary_objects_list = parsed_content['parsed_declare_auxiliary_functions_or_predicates']
    parsed_constraints_list = parsed_content['parsed_declare_constraints']
    if errored_step in [3,4]:
        names = [obj['name'] for obj in parsed_auxiliary_objects_list]
        names += [obj['name'] for obj in parsed_constraints_list]
        line_of_names = []
        for name in names:
            matching_line = [line for line in range(len(lines)) if name in lines[line]][0]
            line_of_names.append(matching_line)
        for i in range(len(line_of_names)-1):
            if line_of_names[i] <= errored_line and errored_line <= line_of_names[i+1]:
                return f"definition {names[i]}"
        return f"definition {names[-1]}"
    else:
        return "section declare_the_problem_statement"


def syntax_error_rectification_row_process(row,row_id,path,lean_path,prompt_path,pass_1=False):
    temperature = 0.3
    top_p = 0.7
    row = row.copy()
    try:
        if(row.get("lean4_formalization")) is None:
            return row
        diagnostics = row.get('diagnostics')
        if row.get('syntax_check') == 'pass':
            return row
        if pass_1 == False and row.get('semantic_check') != 'pass':
            return row
        if diagnostics is None:
            return row
        err_msg_str = ''
        for diag in diagnostics[:3]:
            diag_message = diag.get('message')
            full_range = diag.get('fullRange')
            errored_decl = _find_out_where_the_error_occured(full_range,row['parsed_content'],row['lean4_formalization'])
            err_msg_str += f"{errored_decl} error:\n{diag_message}\n\n\n"
        messages = []
        message = {"role": "user", "content": ""}
        message["content"] = pg.NL_2_Lean4_prompt(row,path,lean_path,prompt_path,reduce_or_not = True)
        messages.append(copy.deepcopy(message))
        message = {"role": "assistant", "content": ""}
        message["content"] = row['lean4_formalization']
        messages.append(copy.deepcopy(message))
        message = {"role": "user", "content": ""}
        message["content"] = pg.syntax_error_rectification_prompt(err_msg_str)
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
        row['parsed_content'] = None
        row['semantic_check'] = 'invalid'
        row["semantic_consistency_check"] = None
        row["NL_dict"] = None
        row["lean4_2_NL"] = None
        row['diagnostics'] = None
        row['syntax_check'] = 'invalid'
        result = lean4_parse_row_process(row,row_id,path,lean_path,prompt_path)
        row = result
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
        message["content"] = pg.baseline_NL_2_lean4_prompt(row['problem'])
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
        row["compile_rectity_retry"] += 1
        row['diagnostics'] = None
        row['syntax_check'] = 'invalid'
        return row
    except Exception as e:
        row['syntax_check'] = 'invalid'
        print(f"Row {row_id} failed: {str(e)}")
        traceback.print_exc()
        return row
