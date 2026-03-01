# This is the code and experimental results repository of the paper LoC-Decomp published in ICLR 2026.

## The experimental results are all in the folder results

## Code setup
For runing the code, the user have to configure their python version to 3.12, and Lean4 version to v4.18.0-rc1.

The python file of LLM_batch_process.py is for solve type problems, LLM_batch_process_p.py is for solve type problems.

The lean_enviroment folder should be the root folder of Lean4.

User have to config their API key for LLM in LLM_batch_process.py and LLM_batch_process_p.py like(LLM should be a instruct model):
```python
client = OpenAI(api_key="", base_url="")

used_model = ""
```

The iterative_rectification.py is our main script to conduct iteritive rectification.

User have to config in iterative_rectification.py:
```python
    path = "path/to/rootfile//{file_name}"
    lean_path = "path/to/lean/lean_enviroment"
    prompt_path = 'path/to/Prompts/{file_name}' 
    # prompt_path = 'path/to/Prompts_p/{file_name}'  for proof type problems
    output_file_name = ""
    output_path = ""
```



In lean_syntax_check.py the user have to config:
```python

URI = "file:///d%3A/{path_to_lean}/lean_enviroment/lean_examples/" # replace the {path_to_lean} to your path to lean enviroment as uri

ROOT_PATH_TO_LEAN = "root/path/to/lean_enviroment"  # replace the {path_to_lean} to your path to lean enviroment

```

