import subprocess
import json
import threading
import queue
import traceback
# 定义重要和忽略的 method 列表
IMPORTANT_METHODS = {'textDocument/publishDiagnostics'}
IGNORED_METHODS = {
    'workspace/inlayHint/refresh',
    'workspace/semanticTokens/refresh',
    'workspace/completionProvider/refresh',
    'client/registerCapability'
}

# 工作线程数量
NUM_WORKERS = 5

def make_lsp_message(payload: dict) -> bytes:
    message = json.dumps(payload)
    return f"Content-Length: {len(message)}\r\n\r\n{message}".encode("utf-8")

def send_message(lean_server, message):
    lean_server.stdin.write(make_lsp_message(message))
    lean_server.stdin.flush()

def read_stdout(lean_server,msg_queues):
    while True:
        try:
            header = b""
            while not header.endswith(b"\r\n\r\n"):
                header += lean_server.stdout.read(1)
            length_str = header.decode().split("Content-Length: ")[1].split("\r\n")[0]
            content_length = int(length_str)
            content = lean_server.stdout.read(content_length)
            
            process_message(content,msg_queues)
        except Exception as e:
            traceback.print_exc()
            print("❌ Something went wrong when read message:\n", e)


def process_message(line,msg_queues):
    try:
        msg = json.loads(line)
    except json.JSONDecodeError:
        # print("无法解析的 JSON:", line)
        return

    method = msg.get("method")

    # print(msg)

    if method in IGNORED_METHODS:
        return 
    
    if method == '$/lean/fileProgress':
        uri = msg.get("params", {}).get("textDocument", {}).get("uri", "")
    elif method == 'textDocument/publishDiagnostics':
        uri = msg.get("params", {}).get("uri", "")
    else:
        print("其他信息:\n", msg)
        return
    # print(uri)
    worker_id = int(uri.split("_")[-2])
    msg_queues[worker_id].put(msg)
    return 


def task_manager(lean_server,tm_id,msg_queue,task_queue,notification_queue,baseline):

    while True:
        msg = msg_queue.get()
        # print(f"TM_{tm_id}: 等待 worker_{tm_id} 初始化完成···")
        method = msg.get("method")

        if method == '$/lean/fileProgress':
            if msg.get("params", {}).get("processing", []) == [] and msg.get("params", {}).get("textDocument", {}).get("version", None) == 0:
                print(f"✅ worker_{tm_id} 初始化完成！")
                break
    version = 1
    while True:
        tasks_list = task_queue.get()
        for i in range(len(tasks_list)):
            row = tasks_list[i]
            if(row.get("lean4_formalization")) == None:
                continue
            if row.get('syntax_check') == 'pass':
                continue
            if baseline == False:
                current_lean4_code = row.get('lean4_formalization').split('-->>declare_auxiliary_types')[1].strip()
            else:
                lean4 = row.get('lean4_formalization')
                current_lean4_code = ""
                for line in lean4.splitlines():
                    if not "import" in line:
                        current_lean4_code += line + '\n'
            # print(current_lean4_code)
            if baseline == False:
                did_change_msg = {
                    "jsonrpc": "2.0",
                    "method": "textDocument/didChange",
                    "params": {
                        "textDocument": {
                            "uri": f"file:///d%3A/jiangzeshi/code/math-reason-by-verifying/lean_enviroment/Test/worker_{tm_id}_.lean",
                            "version": version
                        },
                        "contentChanges": [
                                {
                                    "range": {
                                        "start": {
                                            "line": 14,
                                            "character": 0
                                        },
                                        "end": {
                                            "line": 999,
                                            "character": 0
                                        }
                                    },
                                    "text": current_lean4_code
                                }
                            ]
                    }
                }
            else:
                did_change_msg = {
                    "jsonrpc": "2.0",
                    "method": "textDocument/didChange",
                    "params": {
                        "textDocument": {
                            "uri": f"file:///d%3A/jiangzeshi/code/math-reason-by-verifying/lean_enviroment/Test/worker_{tm_id}_.lean",
                            "version": version
                        },
                        "contentChanges": [
                                {
                                    "range": {
                                        "start": {
                                            "line": 2,
                                            "character": 0
                                        },
                                        "end": {
                                            "line": 999,
                                            "character": 0
                                        }
                                    },
                                    "text": current_lean4_code
                                }
                            ]
                    }
                }
            send_message(lean_server, did_change_msg)
            while True:
                msg = msg_queue.get()
                method = msg.get("method")
                if method == 'textDocument/publishDiagnostics':
                    diagnostics = msg.get("params", {}).get("diagnostics", [])
                if method == '$/lean/fileProgress':
                    if msg.get("params", {}).get("processing", []) == [] and msg.get("params", {}).get("textDocument", {}).get("version", None) == version:
                        valid_diagnostics = []
                        for diag in diagnostics:
                            message = diag.get('message')
                            if not ('sorry' in message) :
                                if 'no such file or directory' in message:
                                    diag['message'] += '\n\n\nNote:The purpose of this formalization project is for educational purposes, so we strive to minimize reliance on implementations from the Mathlib library. Apart from `import Mathlib`, no additional imports should be included.\n'
                                valid_diagnostics.append(diag)
                        row["diagnostics"] = valid_diagnostics
                        if len(valid_diagnostics) == 0:
                            row["syntax_check"] = 'pass'
                        else:
                            row["syntax_check"] = 'not_pass'
                        print(f"TM_{tm_id} current task done，{100*((i+1)/len(tasks_list)):.2f}%")
                        break
            version += 1
        notification_queue.put("done")
        print(f"TM_{tm_id} ALL current jobs done！")


def server_initialzation(lean_path):
    try:
        # 启动 Lean 语言服务器进程（确保你已经安装好 Lean 和 lake）
        lean_server = subprocess.Popen(
            ["lake", "serve"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            cwd= lean_path
        )

        # 发送 LSP 初始化消息
        initialize_msg = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "processId": None,
                "rootPath": "d:\\jiangzeshi\\code\\math-reason-by-verifying\\lean_enviroment",
                "rootUri": "file://" + lean_path,
                "capabilities": {
                    "workspace": {
                        "applyEdit": True,
                        "workspaceEdit": {
                            "documentChanges": True,
                            "resourceOperations": [
                                "create",
                                "rename",
                                "delete"
                            ],
                            "failureHandling": "textOnlyTransactional",
                            "normalizesLineEndings": True,
                            "changeAnnotationSupport": {
                                "groupsOnLabel": True
                            }
                        },
                        "configuration": True,
                        "didChangeWatchedFiles": {
                            "dynamicRegistration": True,
                            "relativePatternSupport": True
                        },
                        "symbol": {
                            "dynamicRegistration": True,
                            "symbolKind": {
                                "valueSet": [
                                    1,
                                    2,
                                    3,
                                    4,
                                    5,
                                    6,
                                    7,
                                    8,
                                    9,
                                    10,
                                    11,
                                    12,
                                    13,
                                    14,
                                    15,
                                    16,
                                    17,
                                    18,
                                    19,
                                    20,
                                    21,
                                    22,
                                    23,
                                    24,
                                    25,
                                    26
                                ]
                            },
                            "tagSupport": {
                                "valueSet": [
                                    1
                                ]
                            },
                            "resolveSupport": {
                                "properties": [
                                    "location.range"
                                ]
                            }
                        },
                        "codeLens": {
                            "refreshSupport": True
                        },
                        "executeCommand": {
                            "dynamicRegistration": True
                        },
                        "didChangeConfiguration": {
                            "dynamicRegistration": True
                        },
                        "semanticTokens": {
                            "refreshSupport": True
                        },
                        "fileOperations": {
                            "dynamicRegistration": True,
                            "didCreate": True,
                            "didRename": True,
                            "didDelete": True,
                            "willCreate": True,
                            "willRename": True,
                            "willDelete": True
                        },
                        "inlineValue": {
                            "refreshSupport": True
                        },
                        "inlayHint": {
                            "refreshSupport": True
                        },
                        "diagnostics": {
                            "refreshSupport": True
                        }
                    },
                    "textDocument": {
                        "publishDiagnostics": {
                            "relatedInformation": True,
                            "versionSupport": False,
                            "tagSupport": {
                                "valueSet": [
                                    1,
                                    2
                                ]
                            },
                            "codeDescriptionSupport": True,
                            "dataSupport": True
                        },
                        "synchronization": {
                            "dynamicRegistration": True,
                            "willSave": True,
                            "willSaveWaitUntil": True,
                            "didSave": True
                        },
                        "completion": {
                            "dynamicRegistration": True,
                            "contextSupport": True,
                            "completionItem": {
                                "snippetSupport": True,
                                "commitCharactersSupport": True,
                                "documentationFormat": [
                                    "markdown",
                                    "plaintext"
                                ],
                                "deprecatedSupport": True,
                                "preselectSupport": True,
                                "tagSupport": {
                                    "valueSet": [
                                        1
                                    ]
                                },
                                "insertReplaceSupport": True,
                                "resolveSupport": {
                                    "properties": [
                                        "documentation",
                                        "detail",
                                        "additionalTextEdits"
                                    ]
                                },
                                "insertTextModeSupport": {
                                    "valueSet": [
                                        1,
                                        2
                                    ]
                                },
                                "labelDetailsSupport": True
                            },
                            "insertTextMode": 2,
                            "completionItemKind": {
                                "valueSet": [
                                    1,
                                    2,
                                    3,
                                    4,
                                    5,
                                    6,
                                    7,
                                    8,
                                    9,
                                    10,
                                    11,
                                    12,
                                    13,
                                    14,
                                    15,
                                    16,
                                    17,
                                    18,
                                    19,
                                    20,
                                    21,
                                    22,
                                    23,
                                    24,
                                    25
                                ]
                            },
                            "completionList": {
                                "itemDefaults": [
                                    "commitCharacters",
                                    "editRange",
                                    "insertTextFormat",
                                    "insertTextMode"
                                ]
                            }
                        },
                        "hover": {
                            "dynamicRegistration": True,
                            "contentFormat": [
                                "markdown",
                                "plaintext"
                            ]
                        },
                        "signatureHelp": {
                            "dynamicRegistration": True,
                            "signatureInformation": {
                                "documentationFormat": [
                                    "markdown",
                                    "plaintext"
                                ],
                                "parameterInformation": {
                                    "labelOffsetSupport": True
                                },
                                "activeParameterSupport": True
                            },
                            "contextSupport": True
                        },
                        "definition": {
                            "dynamicRegistration": True,
                            "linkSupport": True
                        },
                        "references": {
                            "dynamicRegistration": True
                        },
                        "documentHighlight": {
                            "dynamicRegistration": True
                        },
                        "documentSymbol": {
                            "dynamicRegistration": True,
                            "symbolKind": {
                                "valueSet": [
                                    1,
                                    2,
                                    3,
                                    4,
                                    5,
                                    6,
                                    7,
                                    8,
                                    9,
                                    10,
                                    11,
                                    12,
                                    13,
                                    14,
                                    15,
                                    16,
                                    17,
                                    18,
                                    19,
                                    20,
                                    21,
                                    22,
                                    23,
                                    24,
                                    25,
                                    26
                                ]
                            },
                            "hierarchicalDocumentSymbolSupport": True,
                            "tagSupport": {
                                "valueSet": [
                                    1
                                ]
                            },
                            "labelSupport": True
                        },
                        "codeAction": {
                            "dynamicRegistration": True,
                            "isPreferredSupport": True,
                            "disabledSupport": True,
                            "dataSupport": True,
                            "resolveSupport": {
                                "properties": [
                                    "edit"
                                ]
                            },
                            "codeActionLiteralSupport": {
                                "codeActionKind": {
                                    "valueSet": [
                                        "",
                                        "quickfix",
                                        "refactor",
                                        "refactor.extract",
                                        "refactor.inline",
                                        "refactor.rewrite",
                                        "source",
                                        "source.organizeImports"
                                    ]
                                }
                            },
                            "honorsChangeAnnotations": False
                        },
                        "codeLens": {
                            "dynamicRegistration": True
                        },
                        "formatting": {
                            "dynamicRegistration": True
                        },
                        "rangeFormatting": {
                            "dynamicRegistration": True
                        },
                        "onTypeFormatting": {
                            "dynamicRegistration": True
                        },
                        "rename": {
                            "dynamicRegistration": True,
                            "prepareSupport": True,
                            "prepareSupportDefaultBehavior": 1,
                            "honorsChangeAnnotations": True
                        },
                        "documentLink": {
                            "dynamicRegistration": True,
                            "tooltipSupport": True
                        },
                        "typeDefinition": {
                            "dynamicRegistration": True,
                            "linkSupport": True
                        },
                        "implementation": {
                            "dynamicRegistration": True,
                            "linkSupport": True
                        },
                        "colorProvider": {
                            "dynamicRegistration": True
                        },
                        "foldingRange": {
                            "dynamicRegistration": True,
                            "rangeLimit": 5000,
                            "lineFoldingOnly": True,
                            "foldingRangeKind": {
                                "valueSet": [
                                    "comment",
                                    "imports",
                                    "region"
                                ]
                            },
                            "foldingRange": {
                                "collapsedText": False
                            }
                        },
                        "declaration": {
                            "dynamicRegistration": True,
                            "linkSupport": True
                        },
                        "selectionRange": {
                            "dynamicRegistration": True
                        },
                        "callHierarchy": {
                            "dynamicRegistration": True
                        },
                        "semanticTokens": {
                            "dynamicRegistration": True,
                            "tokenTypes": [
                                "namespace",
                                "type",
                                "class",
                                "enum",
                                "interface",
                                "struct",
                                "typeParameter",
                                "parameter",
                                "variable",
                                "property",
                                "enumMember",
                                "event",
                                "function",
                                "method",
                                "macro",
                                "keyword",
                                "modifier",
                                "comment",
                                "string",
                                "number",
                                "regexp",
                                "operator",
                                "decorator"
                            ],
                            "tokenModifiers": [
                                "declaration",
                                "definition",
                                "readonly",
                                "static",
                                "deprecated",
                                "abstract",
                                "async",
                                "modification",
                                "documentation",
                                "defaultLibrary"
                            ],
                            "formats": [
                                "relative"
                            ],
                            "requests": {
                                "range": True,
                                "full": {
                                    "delta": True
                                }
                            },
                            "multilineTokenSupport": False,
                            "overlappingTokenSupport": False,
                            "serverCancelSupport": True,
                            "augmentsSyntaxTokens": True
                        },
                        "linkedEditingRange": {
                            "dynamicRegistration": True
                        },
                        "typeHierarchy": {
                            "dynamicRegistration": True
                        },
                        "inlineValue": {
                            "dynamicRegistration": True
                        },
                        "inlayHint": {
                            "dynamicRegistration": True,
                            "resolveSupport": {
                                "properties": [
                                    "tooltip",
                                    "textEdits",
                                    "label.tooltip",
                                    "label.location",
                                    "label.command"
                                ]
                            }
                        },
                        "diagnostic": {
                            "dynamicRegistration": True,
                            "relatedDocumentSupport": False
                        }
                    },
                    "window": {
                        "showMessage": {
                            "messageActionItem": {
                                "additionalPropertiesSupport": True
                            }
                        },
                        "showDocument": {
                            "support": True
                        },
                        "workDoneProgress": True
                    },
                    "general": {
                        "staleRequestSupport": {
                            "cancel": True,
                            "retryOnContentModified": [
                                "textDocument/semanticTokens/full",
                                "textDocument/semanticTokens/range",
                                "textDocument/semanticTokens/full/delta"
                            ]
                        },
                        "regularExpressions": {
                            "engine": "ECMAScript",
                            "version": "ES2020"
                        },
                        "markdown": {
                            "parser": "marked",
                            "version": "1.1.0"
                        },
                        "positionEncodings": [
                            "utf-16"
                        ]
                    },
                    "notebookDocument": {
                        "synchronization": {
                            "dynamicRegistration": True,
                            "executionSummarySupport": True
                        }
                    },
                    "lean": {
                        "silentDiagnosticSupport": True
                    }
                },
                    "initializationOptions": {
                        "editDelay": 200,
                        "hasWidgets": True
                    },
                    "trace": "verbose",
                    "workspaceFolders": [
                        {
                            "uri": "file:///d%3A/jiangzeshi/code/math-reason-by-verifying/lean_enviroment",
                            "name": "lean_enviroment"
                        }]
            }
        }

        send_message(lean_server, initialize_msg)

        while True:
            try:
                header = b""
                while not header.endswith(b"\r\n\r\n"):
                    header += lean_server.stdout.read(1)
                content_length = int(header.decode().split("Content-Length: ")[1].split("\r\n")[0])
                content = lean_server.stdout.read(content_length)
                msg = json.loads(content)
                if 'result' in msg and 'capabilities' in msg['result']:
                    # Lean Server 初始化响应
                    break
                
            except Exception as e:
                print("❌ Read error:", e)

        # 2. 发送 initialized 通知
        initialized_msg = {
            "jsonrpc": "2.0",
            "method": "initialized",
            "params": {}
        }
        send_message(lean_server, initialized_msg)

        print("✅ Lean server initialized!")
        return lean_server
    except:
        return "failed"


def start_task_managers(lean_server,msg_queues,task_queues,notification_queues,baseline):
    task_manager_list = []
    for i in range(NUM_WORKERS):
        tm = threading.Thread(target=task_manager, args=(lean_server,i,msg_queues[i],task_queues[i],notification_queues[i],baseline), daemon=True)
        task_manager_list.append(tm)
        task_manager_list[i].start()
    return task_manager_list

def start_messager(lean_server):
    msg_queues = [queue.Queue() for _ in range(NUM_WORKERS)]
    threading.Thread(target=read_stdout, args=(lean_server,msg_queues), daemon=True).start()
    return msg_queues

def start_workers(lean_server,mathlib_environment):
    for i in range(NUM_WORKERS):
        did_open_msg = {
            "jsonrpc": "2.0",
            "method": "textDocument/didOpen",
            "params": {
                "textDocument": {
                    "uri": f"file:///d%3A/jiangzeshi/code/math-reason-by-verifying/lean_enviroment/Test/worker_{i}_.lean",
                    "languageId": "lean4",
                    "version": 0,
                    "text": mathlib_environment
                },
                "dependencyBuildMode": "never"
            }
        }
        send_message(lean_server, did_open_msg)

        print(f"Worker_{i} init message send.")


def start_lean_server(lean_path):
    while(True):
        lean_server = server_initialzation(lean_path)
        if lean_server != 'failed':
           break
    return lean_server


def lean_initialization(lean_path,baseline=False):
    # lean_file_path = lean_path + "/Test/enviroment.lean"
    # with open(lean_file_path, encoding='utf-8') as f:
    #     mathlib_environment = f.read()
    if baseline == False:
        mathlib_environment = """import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section




end
"""
    else:
        mathlib_environment = "import Mathlib\n\n"
    lean_server = start_lean_server(lean_path)
    start_workers(lean_server,mathlib_environment)
    msg_queues = start_messager(lean_server)
    task_queues = [queue.Queue() for _ in range(NUM_WORKERS)]
    notification_queues = [queue.Queue() for _ in range(NUM_WORKERS)]
    start_task_managers(lean_server,msg_queues,task_queues,notification_queues,baseline)

    return task_queues,notification_queues


def lean_syntax_check(path,task_file_name,task_queues,notification_queues):
    def _split_list(lst, n):
        k, m = divmod(len(lst), n)
        return [lst[i * k + min(i, m):(i + 1) * k + min(i + 1, m)] for i in range(n)]
    
    with open(path.format(file_name = task_file_name), 'r', encoding='utf-8') as f:
        list_for_all_tasks = json.load(f)

    splited_list = _split_list(list_for_all_tasks,NUM_WORKERS)

    for i in range(len(task_queues)):
        task_queue = task_queues[i]
        task_queue.put(splited_list[i])
    
    for notification in notification_queues:
        while(True):
            if notification.get() == 'done':
                break
    # print(splited_list[0][0].get('syntax_check'))
    result = sum(splited_list, [])

    return result


