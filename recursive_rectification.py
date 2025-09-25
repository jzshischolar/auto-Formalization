import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))
import math
import LLM_batch_process
import json
from lean_syntax_check import lean_syntax_check,lean_initialization
import time

if __name__ == "__main__":
    start_time = time.time()
    multi_processer = 12
    max_semantic_rectify_retry = 2
    max_syntax_rectify_retry = 3
    max_outer_loop = 5

    path = "D:/jiangzeshi/code/math-reason-by-verifying/lean4_auto_formalization_agent/experiments/recursive_rectification/{file_name}"
    lean_path = "D:/jiangzeshi/code/math-reason-by-verifying/lean_enviroment"
    prompt_path = 'D:/jiangzeshi/code/math-reason-by-verifying/lean4_auto_formalization_agent/Prompts/{file_name}'
    output_path = "D:/jiangzeshi/code/math-reason-by-verifying/lean4_auto_formalization_agent/experiments/recursive_rectification/temp_output/{file_name}"
    output_file_name = "miniF2F_classified_solve_iterative_rect_1_ASCC_round1"
    with open(path.format(file_name="miniF2F_classified_solve_pass_1_ASCC_round1.json"), "r", encoding="utf-8") as f:
        data = json.load(f)

    chunk_size = 12
    chunk_number = math.ceil(len(data)/chunk_size)
    splited_data = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
    merged_list = []
    task_queues,notification_queues = lean_initialization(lean_path)

    for chunk_idx in range(chunk_number):
        current_data_chunk = splited_data[chunk_idx]
        for row in current_data_chunk:
            row['tokens'] = {}
            # row['semantic_check'] = 'pass'
            row['rectification_retry_count'] = 0
            # row['syntax_check'] = 'invalid'
        current_data_chunk = LLM_batch_process.multi_process(current_data_chunk, LLM_batch_process.lean4_generation_row_process,'NL_2_lean4',multi_processer,path,lean_path,prompt_path)


        output_file_name_chunk = f"miniF2F_classified_solve_iterative_rect_1_ASCC_round1_chunk{chunk_idx}"
        name = f'chunk_{chunk_idx}'

        # check and rectification
        for i in range(max_outer_loop):
            current_data_chunk = LLM_batch_process.multi_process(current_data_chunk, LLM_batch_process.semantic_check_and_rectification_row_process,f'semantic_check_rect round {i}',multi_processer,path,lean_path,prompt_path,max_semantic_rectify_retry,"dsV3")
            with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
                json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
            with open(output_path.format(file_name=f"{output_file_name_chunk}_{i}.json"), "w", encoding="utf-8") as f:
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
                
                current_data_chunk = LLM_batch_process.multi_process(current_data_chunk,LLM_batch_process.syntax_error_rectification_row_process,f'syntax_check_rect round {i},{retry_count}',multi_processer,path,lean_path,prompt_path) 

                with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
                    json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
                # with open(output_path.format(file_name=f"temp_level_with_lean4_output_{name}_syntax_rectified_{i}_{retry_count}.json"), "w", encoding="utf-8") as f:
                #     json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

                retry_count += 1

        # Final check
        print('Start final check')
        current_data_chunk = LLM_batch_process.multi_process(current_data_chunk, LLM_batch_process.semantic_consistency_check_row_process,f'final_semantic_check',multi_processer,path,lean_path,prompt_path,True,"dsV3")
        with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
            json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)
        
        while(True):
            list_for_all_tasks = lean_syntax_check(path,f'{output_file_name_chunk}.json',task_queues,notification_queues)
            if list_for_all_tasks != 'error':
                break
        current_data_chunk = list_for_all_tasks
        with open(path.format(file_name=f"{output_file_name_chunk}.json"), "w", encoding="utf-8") as f:
            json.dump(current_data_chunk,f,ensure_ascii=False,indent=2)

        merged_list += current_data_chunk

    with open(path.format(file_name=f"{output_file_name}.json"), "w", encoding="utf-8") as f:
        json.dump(merged_list,f,ensure_ascii=False,indent=2)
    # print pass rate
    pass_count = 0
    fail_count = 0
    prompt_tokens = 0
    completion_tokens = 0
    for idx,row in zip(range(len(merged_list)),merged_list):
        if row.get('tokens',{}) != None:
            prompt_tokens += row.get('tokens',{}).get('prompt_tokens',0)
            completion_tokens += row.get('tokens',{}).get('completion_tokens',0)
        if row.get('syntax_check') == 'pass' and row.get('semantic_check') == 'pass':
            print(f"row {idx} pass")
            pass_count += 1
        else:
            print(f"row {idx} failed")
            fail_count += 1
    print(f"pass rate : {(pass_count/(pass_count+fail_count))*100}%")
    print(f'prompt tokens usage : {prompt_tokens}')
    print(f'completion tokens usage : {completion_tokens}')
    price = 0.002*(prompt_tokens/1000) + 0.008*(completion_tokens/1000)
    print(f'estimated price in RMB :{price} yuan, batch price :{price/2} yuan.')
    end_time = time.time()
    used_time_minute = (end_time - start_time)/60
    used_time_hour = used_time_minute/60
    print(f'used time:\n {used_time_minute} in minute\n {used_time_hour} in hour')




