import sys
from pathlib import Path
import copy
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))
import math
import pandas as pd
import LLM_batch_process_baseline
import json
from lean_syntax_check import lean_syntax_check,lean_initialization



if __name__ == "__main__":

    path = "path/to/rootfile//{file_name}"
    lean_path = "path/to/lean/lean_enviroment"
    prompt_path = 'path/to/Prompts/{file_name}'
    output_file_name = "MATH_500_iterative_rect_3_sampled_50_baseline"

    
    multi_threadser = 10
    max_syntax_rectify_retry = 5


    with open(path.format(file_name="baseline_pass_1.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    for row in data:
        row['lean4_formalization_iter_3'] = copy.deepcopy(row['lean4_formalization'])
        # row['lean4_formalization'] = None
        if not row.get('semantic_consistency_check') is None:
            row['former_semantic_consistency_check'] = copy.deepcopy(row['semantic_consistency_check'])
        row['semantic_consistency_check'] = None

    chunk_size = 50
    chunk_number = math.ceil(len(data)/chunk_size)
    splited_data = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
    merged_list = []

    task_queues,notification_queues = lean_initialization(lean_path,baseline=True)

    for chunk_idx in range(chunk_number):
        print(f'start process chunk {chunk_idx}')
        current_data_chunk = splited_data[chunk_idx]
        for row in current_data_chunk:
            row['syntax_check'] = 'invalid'
            row['semantic_check'] = 'invalid'
        current_data_chunk = LLM_batch_process_baseline.multi_threads(current_data_chunk, LLM_batch_process_baseline.NL_2_lean4_baseline_row_process,'NL_2_lean4_base_line',multi_threadser,path,lean_path)
        output_file_name_chunk = f'temp_file'
        with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
            json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

        retry_count = 0
        while(retry_count<max_syntax_rectify_retry):
            while(True):
                list_for_all_tasks = lean_syntax_check(path,f'{output_file_name_chunk}.json',task_queues,notification_queues)
                if list_for_all_tasks != 'error':
                    break
            current_data_chunk = list_for_all_tasks
            with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
                json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
            # with open(output_path.format(file_name=f"{output_file_name}_{i}_{retry_count}.json"), "w", encoding="utf-8") as f:
            #     json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

            current_data_chunk = LLM_batch_process_baseline.multi_threads(current_data_chunk,LLM_batch_process_baseline.syntax_error_rectification_baseline_row_process,f'syntax_check_rect,{retry_count}',multi_threadser,path,lean_path,prompt_path)

            with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
                json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
            # with open(output_path.format(file_name=f"{output_file_name}_syntax_rectified_{i}_{retry_count}.json"), "w", encoding="utf-8") as f:
            #     json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

            retry_count += 1

        # Final check
        print('start final check')
        while(True):
            list_for_all_tasks = lean_syntax_check(path,f'{output_file_name_chunk}.json',task_queues,notification_queues)
            if list_for_all_tasks != 'error':
                break
        current_data_chunk = list_for_all_tasks
        with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
            json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

        # for i in range(3):
        #     current_data_chunk_sc = LLM_batch_process.multi_threads(current_data_chunk, LLM_batch_process.semantic_consistency_check_row_process,f'final_semantic_check',multi_threadser,path,lean_path,prompt_path)
        #     with open(path.format(file_name=f"{output_file_name}_sc_{i}.json"), "w", encoding="utf-8") as f:
        #         json.dump(current_data_chunk_sc,f,ensure_ascii=False,indent=2)
        merged_list += current_data_chunk
    
    with open(path.format(file_name=f"baseline_pass_1.json"), "w", encoding="utf-8") as f:
        json.dump(merged_list,f,ensure_ascii=False,indent=2)

    with open(path.format(file_name=f"baseline_pass_1.json"), "r", encoding="utf-8") as f:
        current_data_chunk = json.load(f)


    for row in current_data_chunk:
        row['tokens'] = {}
        # row['semantic_check'] = 'pass'
        row['rectification_retry_count'] = 0
        # row['syntax_check'] = 'invalid'
    current_data_chunk = LLM_batch_process_baseline.multi_threads(current_data_chunk, LLM_batch_process_baseline.NL_2_lean4_baseline_row_process,'NL_2_lean4',multi_threadser,path,lean_path)



    max_semantic_rectify_retry = 2
    max_syntax_rectify_retry = 3
    max_outer_loop = 5

    for m in [1,2,3]:
        # check and rectification
        # output_file_name_chunk = "temp_file"
        for i in range(max_outer_loop):
            current_data_chunk = LLM_batch_process_baseline.multi_threads(current_data_chunk, LLM_batch_process_baseline.semantic_check_and_rectification_baseline_row_process,f'semantic_check_rect round {i}',multi_threadser,path,lean_path,prompt_path,max_semantic_rectify_retry)
            with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
                json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

            retry_count = 0
            while(retry_count<max_syntax_rectify_retry):
                while(True):
                    list_for_all_tasks = lean_syntax_check(path,f'{output_file_name_chunk}.json',task_queues,notification_queues)
                    if list_for_all_tasks != 'error':
                        break
                current_data_chunk = list_for_all_tasks
                with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
                    json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
                # with open(output_path.format(file_name=f"temp_level_with_lean4_output_{name}_{i}_{retry_count}.json"), "w", encoding="utf-8") as f:
                #     json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
                
                current_data_chunk = LLM_batch_process_baseline.multi_threads(current_data_chunk,LLM_batch_process_baseline.syntax_error_rectification_baseline_row_process,f'syntax_check_rect round {i},{retry_count}',multi_threadser,path,lean_path,prompt_path) 

                with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
                    json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
                # with open(output_path.format(file_name=f"temp_level_with_lean4_output_{name}_syntax_rectified_{i}_{retry_count}.json"), "w", encoding="utf-8") as f:
                #     json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

                retry_count += 1

        # Final check
        print('Start final check')
        for row in current_data_chunk:
            row['semantic_check'] = 'invalid'
        current_data_chunk = LLM_batch_process_baseline.multi_threads(current_data_chunk, LLM_batch_process_baseline.baseline_semantic_consistency_check_row_process,f'final_semantic_check',multi_threadser,False)
        with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
            json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
        
        while(True):
            list_for_all_tasks = lean_syntax_check(path,f'{output_file_name_chunk}.json',task_queues,notification_queues)
            if list_for_all_tasks != 'error':
                break
        current_data_chunk = list_for_all_tasks
        with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
            json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

        with open(path.format(file_name=f"{output_file_name}_round{m}.json"), "w", encoding="utf-8") as f:
            json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

