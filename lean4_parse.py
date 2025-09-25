import re
from parglare import Grammar, Parser
import copy
from rich import print as rprint 

class LeanParseError(Exception):
    pass

def lean4_enviroment_rewrite(text):
    section_pattern = r'noncomputable section(.*\n)end[\s]*$'

    sections = re.findall(section_pattern, text, re.DOTALL)
    env_str = """
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
"""
    if (len(sections) != 1):
        return "error"
    else:
        section_content = sections[0]
        rewrited_lean4 = env_str + section_content + '\nend\n'
        return rewrited_lean4

def split_lean4_string_by_separators(text):

    section_pattern = r'noncomputable section(.*\n)end[\s]*$'

    sections = re.findall(section_pattern, text, re.DOTALL)

    if (len(sections) != 1):
        return "error"
    else:
        section_content = sections[0]

    lines = section_content.split('\n')
    
    steps = ["declare_auxiliary_types","declare_mathematical_system","declare_auxiliary_functions_or_predicates","declare_constraints","declare_the_problem_statement"]
    step_idx = 0
    segment_pointers = []

    for i in range(len(lines)):
        if lines[i].strip().startswith("-->>"):
            if lines[i].endswith(steps[step_idx]):
                segment_pointers.append(i)
                step_idx += 1
            else:
                return "error"
    
    segment_pointers.append(len(lines)-1)

    step_content_dict = {}

    for j in range(len(steps)):
        current_step_lines = lines[segment_pointers[j]+1:segment_pointers[j+1]]
        current_step_content = ("\n".join(current_step_lines))
        if(j!=0):
            current_step_content += "\n<end_signal>" # Regex rule rely on this.
        step_content_dict[steps[j]] = current_step_content

    return step_content_dict

def parse_system(code):
    grammar_system = r"""
code: decl+ "<end_signal>";
decl: system_decl | illegal_decl;

system_decl: "structure" sysname params "where" structure_body;

illegal_decl : ILLEGAL;

structure_body: STRUCTURE_BODY;

params: (("("|"{") param_name+ ":" type_expr (")"|"}") ("[" IDENTIFIER+ "]")*)*;
sysname: "MySystem" | IDENTIFIER;
param_name: IDENTIFIER;

type_expr: "(" binding ")" ("→"|"->") type_expr | "∀" binding "," type_expr | type_expr ("×" | "->" | "⊕" | "→") type_expr | type_expr type_expr | "(" type_expr ")" | type_identifier ;

binding: IDENTIFIER ":" type_expr;

type_identifier: IDENTIFIER | matrix | euclideanSpace | polynomial | ennreal;

matrix: "𝕄[" ( IDENTIFIER ) "," ( IDENTIFIER ) "]";

euclideanSpace: "ℝ^" ( IDENTIFIER );

polynomial: "ℝ[X]";

ennreal: "ℝ≥0∞";

LAYOUT: LayoutItem | LAYOUT LayoutItem | EMPTY;

LayoutItem: WS | COMMENT_S | COMMENT_M;

terminals

STRUCTURE_BODY:/(?!.*\bsorry\b)[\s\S]*?(?=\n\s*(?:[\s]?def[^\w]?|[\s]?theorem[^\w]?|[\s]?lemma[^\w]?|[\s]?inductive[^\w]?|[\s]?structure[^\w]?|[\s]?class[^\w]?|[\s]?instance[^\w]?|[\s]?axiom[^\w]?|[\s]?variable[^\w]?|[\s]?namespace[^\w]?|[\s]?open[^\w]?|[\s]?export[^\w]?|[\s]?import[^\w]?|[\s]?macro[^\w]?|\@\[attribute\]|[\s]?infixl[^\w]?|[\s]?notation[^\w]?|[\s]?noncomputable[^\w]?|[\s]?section[^\w]?|<end_signal>))/;

ILLEGAL: /^([\s]?theorem[^\w]?|[\s]?lemma[^\w]?|[\s]?inductive[^\w]?|[\s]?structure[^\w]?|[\s]?class[^\w]?|[\s]?instance[^\w]?|[\s]?axiom[^\w]?|[\s]?variable[^\w]?|[\s]?namespace[^\w]?|[\s]?open[^\w]?|[\s]?export[^\w]?|[\s]?import[^\w]?|[\s]?macro[^\w]?|\@\[attribute\]|[\s]?infixl[^\w]?|[\s]?notation[^\w]?|[\s]?noncomputable[^\w]?|[\s]?section[^\w]?)[\s\S]*?(?=\n\s*([\s]?def[^\w]?|[\s]?theorem[^\w]?|[\s]?lemma[^\w]?|[\s]?inductive[^\w]?|[\s]?structure[^\w]?|[\s]?class[^\w]?|[\s]?instance[^\w]?|[\s]?axiom[^\w]?|[\s]?variable[^\w]?|[\s]?namespace[^\w]?|[\s]?open[^\w]?|[\s]?export[^\w]?|[\s]?import[^\w]?|[\s]?macro[^\w]?|\@\[attribute\]|[\s]?infixl[^\w]?|[\s]?notation[^\w]?|[\s]?noncomputable[^\w]?|[\s]?section[^\w]?|<end_signal>))/;

COMMENT_S: /--[^\n\r]*/;

COMMENT_M: /\\-[\s\S]*?-\\/;

IDENTIFIER: /[\w']*/;

WS: /\s+/;
"""

    def _structure_body_process(_, nodes):
        objects = {}
        obj_type_pattern = r"^([^:]*):[\s]*([\s\S]*)[\s]*$"
        names_pattern = r"[\w']+"
        # print(nodes)
        lines_list = nodes[0].split("\n")
        for line in lines_list:
            line = line.split("--")[0]
            line = line.strip()
            if line.startswith("("):
                stack = []
                objs_str = ""
                for char in line:
                    if stack == [] and char == "(":
                        stack.append(char)
                    elif stack and char == "(":
                        stack.append(char)
                        objs_str += char
                    elif char == ")":
                        stack.pop()
                        if stack :
                            objs_str += char
                        else:
                            (names,Type) = re.findall(obj_type_pattern,objs_str)[0]
                            # print((names,Type))
                            name_list = re.findall(names_pattern,names)
                            for key in name_list:
                                objects[key] = Type
                    elif stack:
                        objs_str += char
                    elif not stack:
                        raise LeanParseError("The brackets in the structure definition do not match.")
            else:
                (names,Type) = re.findall(obj_type_pattern,line)[0]
                name_list = re.findall(names_pattern,names)
                for key in name_list:
                    objects[key] = Type
        return objects

    actions_system = {
        "code": lambda _, nodes: nodes[0],
        "decl": lambda _, nodes: nodes[0],
        "structure_body": _structure_body_process,
        "illegal_decl": lambda _, nodes: {
            'decl_type': 'illegal',
            'content': nodes[0]
            },
        "system_decl": [lambda _, nodes: {
            'decl_type': 'structure',
            'name': nodes[1],
            'params': nodes[2] if nodes[2] != None else [],
            'obj_names': nodes[-1]
        }],
    }
    try:
        g = Grammar.from_string(grammar_system)
        parser = Parser(g, actions=actions_system)
        parsed_content = parser.parse(code)
    except Exception as e:
        return f'Error {e}.'
    return parsed_content

def parse_definitions(code):
    grammar_definitions = r"""
code: decl* "<end_signal>";
decl: def_decl | illegal_decl ;

def_decl: "def" name params ":" ret_type ":=" expr_body;

illegal_decl : ILLEGAL;

params: (("("|"{") param_name+ ":" type_expr (")"|"}") ("[" IDENTIFIER+ "]")*)*;

ret_type: "Prop" | OTHERTYPE;

name: IDENTIFIER;

param_name: IDENTIFIER;

type_expr: "(" binding ")" ("→"|"->") type_expr | "∀" binding "," type_expr | type_expr ("×" | "->" | "⊕" | "→") type_expr | type_expr type_expr | "(" type_expr ")" | type_identifier ;

prefix_type_constructors: "List" | "Set" | "Array" | "Matrix" | "Prod" | "Fin" | "Vector" | "Multiset" | "Finset" | "Option" | "Polynomial";

binding: IDENTIFIER ":" type_expr;

type_identifier: IDENTIFIER | matrix | euclideanSpace | polynomial | ennreal;

matrix: "𝕄[" ( IDENTIFIER ) "," ( IDENTIFIER ) "]";

euclideanSpace: "ℝ^" ( IDENTIFIER );

polynomial: "ℝ[X]";

ennreal: "ℝ≥0∞";

expr_body: EXPR_BODY | sorry_expr_body;

sorry_expr_body: sorry_only | sorry_with_comment;

sorry_only: SORRY_ONLY;

sorry_with_comment: SORRY_WITH_COMMENT;

LAYOUT: LayoutItem | LAYOUT LayoutItem | EMPTY;

LayoutItem: WS | COMMENT_S | COMMENT_M;

terminals
IDENTIFIER: /[\w']*/;

OTHERTYPE: /[\s\S]*?(?=\:\=)/;

EXPR_BODY: /(?!.*\bsorry\b)[\s\S]*?(?=\n\s*(?:[\s]?def[^\w]?|[\s]?theorem[^\w]?|[\s]?lemma[^\w]?|[\s]?inductive[^\w]?|[\s]?structure[^\w]?|[\s]?class[^\w]?|[\s]?instance[^\w]?|[\s]?axiom[^\w]?|[\s]?variable[^\w]?|[\s]?namespace[^\w]?|[\s]?open[^\w]?|[\s]?export[^\w]?|[\s]?import[^\w]?|[\s]?macro[^\w]?|\@\[attribute\]|[\s]?infixl[^\w]?|[\s]?notation[^\w]?|[\s]?noncomputable[^\w]?|[\s]?section[^\w]?|<end_signal>))/;

ILLEGAL: /^(?:[\s]?theorem[^\w]?|[\s]?lemma[^\w]?|[\s]?inductive[^\w]?|[\s]?structure[^\w]?|[\s]?class[^\w]?|[\s]?instance[^\w]?|[\s]?axiom[^\w]?|[\s]?variable[^\w]?|[\s]?namespace[^\w]?|[\s]?open[^\w]?|[\s]?export[^\w]?|[\s]?import[^\w]?|[\s]?macro[^\w]?|\@\[attribute\]|[\s]?infixl[^\w]?|[\s]?notation[^\w]?|[\s]?noncomputable[^\w]?|[\s]?section[^\w]?)[\s\S]*?(?=\n\s*(?:[\s]?def[^\w]?|[\s]?theorem[^\w]?|[\s]?lemma[^\w]?|[\s]?inductive[^\w]?|[\s]?structure[^\w]?|[\s]?class[^\w]?|[\s]?instance[^\w]?|[\s]?axiom[^\w]?|[\s]?variable[^\w]?|[\s]?namespace[^\w]?|[\s]?open[^\w]?|[\s]?export[^\w]?|[\s]?import[^\w]?|[\s]?macro[^\w]?|\@\[attribute\]|[\s]?infixl[^\w]?|[\s]?notation[^\w]?|[\s]?noncomputable[^\w]?|[\s]?section[^\w]?|<end_signal>))/;

SORRY_WITH_COMMENT: /sorry[\s]*--[^\n\r]*/;

SORRY_ONLY: /sorry/;

COMMENT_S: /--[^\n\r]*/;

COMMENT_M: /\\-[\s\S]*-\\/;

WS: /\s+/;
"""


    actions_definitions = {
        "code": lambda _, nodes: nodes[0],
        "decl": lambda _, nodes: nodes[0],
        "illegal_decl": lambda _, nodes: {
            'decl_type': 'illegal',
            'content': nodes[0]
            },
        "sorry_expr_body": lambda _, nodes:nodes[0],
        "sorry_only": lambda _, nodes:nodes[0],
        "sorry_with_comment": lambda _, nodes:nodes[0],
        "def_decl": [lambda _, nodes: {
            'decl_type': 'def',
            'name': nodes[1],
            'params': nodes[2] if nodes[2] != None else [],
            'ret_type': nodes[-3],
            'expr_body': nodes[-1]
        }],
    }
    try:
        g = Grammar.from_string(grammar_definitions)
        parser = Parser(g, actions=actions_definitions)
        parsed_content = parser.parse(code)
    except Exception as e:
        return f'Error {e}.'
    return parsed_content

def system_check (system_list):
    error_list = []
    solution_obj_list = []
    if(len(system_list)!=1):
        error_list.append('Error: in the step of `declare_mathematical_system` you can only declare one structure named `MySystem`.')
        return error_list
    if(system_list[0]['decl_type']!='structure'):
        error_list.append("Error occured, mathematical system must be declared by using `structure`.")
    elif(system_list[0]['name']!='MySystem'):
        error_list.append('Error: in the step of `declare_mathematical_system` you can only declare one structure named `MySystem`.')
    else:
        for obj_name in system_list[0]['obj_names']:
            if(obj_name[0:4]=='sol_'):
                solution_obj_list.append(obj_name)
        if(len(solution_obj_list)!=1):
            error_list.append('Error: The system must contain exactly one object starting with "sol_" to represent the solution to the problem.')
    return error_list

def auxiliary_objects_check (auxiliary_objects_list):
    error_list = []
    for auxiliary_object_dict in auxiliary_objects_list:
        if(auxiliary_object_dict['decl_type']!='def'):
            error_list.append("Error occured, auxiliary functions or predicates must be declared by using `def`.")
            continue
        for params in auxiliary_object_dict['params']:
            if(params[3]=='MySystem'):
                error_list.append("`{}` error, For the purpose of automated control, parameters of type `MySystem` cannot be used in the step of declare_auxiliary_functions_or_predicates".format(auxiliary_object_dict['name']))
        # if(auxiliary_object_dict['expr_body'].startswith('sorry') and "--" not in auxiliary_object_dict['expr_body']):
        #     error_list.append(f"`{auxiliary_object_dict['name']}` error, method using sorry must be accompanied by a line comment explaining their purpose and functionality.")
    return error_list

def constraints_check (constraints_list): # 加入sorry检测，constraint中不能使用sorry
    error_list = []
    existence_of_solution_constraint = False
    for constraint_dict in constraints_list:
        if(constraint_dict['decl_type']!='def'):
            error_list.append("Error occured, constraints must be declared by using `def`.")
            continue
        if(not constraint_dict['name'].endswith('_constraint')):
            error_list.append(f"Error occured in {constraint_dict['name']}, constraint name must end with `_constraint`.")
            continue
        elif(constraint_dict['ret_type']!='Prop'):
            error_list.append("`{}` error, constraints must return `Prop`.".format(constraint_dict['name']))
        elif(len(constraint_dict['params'])!=1):
            error_list.append("`{}` error, constraints can only have one parameter typed `MySystem`.".format(constraint_dict['name']))
            continue
        else:
            params = constraint_dict['params'][0]
            if(params[1]!=["sys"] or "MySystem" not in params[3]):
                error_list.append("`{}` error, the parameter of constraints can only be named as `sys` and be of type `MySystem`.".format(constraint_dict['name']))
        if(constraint_dict['expr_body'].startswith('sorry')):
            error_list.append("`{}` error, the exprssion body of constraints can not be sorry, use sorry in the step of auxiliary functions or predicates.".format(constraint_dict['name']))
        if(constraint_dict['name']=='solution_constraint'):
            existence_of_solution_constraint = True
            solution_constraint_expr_pattern = r'sys.sol_'
            match = re.findall(solution_constraint_expr_pattern, constraint_dict['expr_body'])
            if(match==[]):
                error_list.append("`solution_constraint` error, the sys.sol_<object> must exist in the solution_constraint.")
    if existence_of_solution_constraint == False:
        error_list.append('Error, one of the constraints must be named as solution_constraint.')
    return error_list

def problem_statement_check (problem_statements_list,constraints_list):
    def _get_constraint_names_list(constraints_list):
        constraint_names_list = []
        for constraint in constraints_list:
            constraint_names_list.append(constraint['name'])
        return constraint_names_list
    def _parse_problem_statement_expr(code):
        grammar_problem_statement_expr = r"""
    expression_body: universal_quantifier antecedent_list "→" CONSEQUENCE;

    universal_quantifier: "∀" "("? "sys" ":" "MySystem" SOMETHING? ")"? ",";

    antecedent_list: antecedents ("∧" antecedents)*;

    antecedents: CONSTRAINT "sys";

    terminals
    SOMETHING: /[^\,]*/;

    CONSTRAINT: /[\w]+_constraint/;

    CONSEQUENCE: /[\s\S]*?solution[\s\S]*/;
    """
        def __antecedent_list_process(_,nodes):
            antecedent_name_list = [nodes[0]]
            for node in nodes[1]:
                antecedent_name_list.append(node[1])
            return antecedent_name_list
        

        actions_problem_statement_expr = {
            "expression_body": lambda _, nodes: nodes[1],
            "antecedent_list": __antecedent_list_process,
            "antecedents": lambda _, nodes: nodes[0],
        }
        try:
            g = Grammar.from_string(grammar_problem_statement_expr)
            parser = Parser(g, actions=actions_problem_statement_expr)
            parsed_content = parser.parse(code)
        except Exception as e:
            return f'Error {e}.'
        return parsed_content
    
    error_list = []
    if(len(problem_statements_list)!=1):
        error_list.append('Error: in the step of `declare_the_problem_statement` you can only declare one predicate named `problem_statement`.')
        return error_list
    elif(problem_statements_list[0]['decl_type']!='def'):
        error_list.append("Error occured, problem_statement must be declared by using `def`.")
        return error_list
    elif(problem_statements_list[0]['ret_type']!='Prop'):
        error_list.append("Error, problem_statement must return `Prop`.")
        return error_list
    elif(len(problem_statements_list[0]['params'])!=1):
        error_list.append("Error, problem_statement can only have one parameter named `solution`.")
        return error_list
    else:
        params = problem_statements_list[0]['params'][0]
        if(params[1]!=["solution"]):
            error_list.append("Error, problem_statement can only have one parameter named `solution`.")
            return error_list
    expr_body = problem_statements_list[0]['expr_body']
    antecedents = _parse_problem_statement_expr(expr_body)
    constraint_names_list = _get_constraint_names_list(constraints_list)
    if(set(antecedents)!=set(constraint_names_list)):
        error_list.append("Error, the antecedents in the problem statement's implication must contain all the constraints declared in the constriant declaration section.")
    return error_list

def invalid_constraints_check(parsed_constraints_list, parsed_system,constraints_with_related_aux_objs): 
    # If there is no relationship between a constraint and the solution_constraint, it is invalid.
    obj_names = parsed_system[0]['obj_names']
    sol_obj_name = next(name for name in obj_names if name.startswith('sol_'))
    constraint_related_objs = {}
    for constraint in constraints_with_related_aux_objs:
        constraint_related_objs[constraint['name']] = []
        for obj_name in obj_names:
            if("sys."+obj_name in constraint['expr_body']):
                constraint_related_objs[constraint['name']].append(obj_name)
            for aux_function in constraint['rela_aux_obj']:
                if("sys."+obj_name in aux_function['expr_body']):
                    constraint_related_objs[constraint['name']].append(obj_name)
    sol_related_objs = constraint_related_objs.pop("solution_constraint")
    signal = True
    while(signal):
        signal = False
        constraint_related_objs_copy = copy.deepcopy(constraint_related_objs)
        for key in constraint_related_objs_copy.keys():
            if(not set(constraint_related_objs[key]).isdisjoint(set(sol_related_objs))):
                sol_related_objs += constraint_related_objs.pop(key)
                signal = True
    invalid_constraints = list(constraint_related_objs.keys())
    if invalid_constraints != []:
        return [f'Error, the following constraints are invalid, cause they are not related to the {sol_obj_name}.\nInvalid constraints:' + ','.join(invalid_constraints) + '\n']
    return []


def _recursive_rela(related_obj):
    related_list = []
    if related_obj == {}:
        return related_list
    else:
        for dep in related_obj['dependent_on']:
            related_list += _recursive_rela(dep)
        if not related_obj['aux_dict'] in related_list:
            related_list += [related_obj['aux_dict']]
        return related_list # with head the deepest and the tail most shallow

def antecedents_break_down (parsed_constraints_list, parsed_auxiliary_objects_list):
    auxiliary_object_names = []
    dependent_relationship = {}
    for auxiliary_object in parsed_auxiliary_objects_list:
        auxiliary_object_names.append(auxiliary_object['name'])
        dependent_relationship[auxiliary_object['name']] = {'expr_body':auxiliary_object['expr_body'],'aux_dict':auxiliary_object,'dependent_on':[]}
    for key in dependent_relationship.keys():
        for name in auxiliary_object_names:
            if name != key:
                pattern = r'(?:^|[^\w\.])(' + name + r')(?:$|[^\w])'
                expr_body = dependent_relationship[key]['expr_body']
                match_result = re.findall(pattern,expr_body)
                if match_result != []:
                    dependent_relationship[key]['dependent_on'].append(dependent_relationship[name]) 

    constraints_with_related_aux_objs = copy.deepcopy(parsed_constraints_list)
    for i in range(len(parsed_constraints_list)):
        constraints_with_related_aux_objs[i]['rela_aux_obj'] = []
        for j in range(len(auxiliary_object_names)):
            if(auxiliary_object_names[j] in parsed_constraints_list[i]['expr_body']):
                # constraints_with_related_aux_objs[i]['rela_aux_obj'].append(parsed_auxiliary_objects_list[j])
                recursive_related_list = _recursive_rela(dependent_relationship[auxiliary_object_names[j]])
                constraints_with_related_aux_objs[i]['rela_aux_obj'] += recursive_related_list
    recursive_related_list_for_all_aux = []
    for auxiliary_object in parsed_auxiliary_objects_list:
        aux_name = auxiliary_object['name']
        recursive_related_list_for_all_aux.append(_recursive_rela(dependent_relationship[aux_name]))
    return constraints_with_related_aux_objs, recursive_related_list_for_all_aux

def _flatten_and_join(lst):
    result = []
    for item in lst:
        if isinstance(item, list):
            result.append(_flatten_and_join(item))
        else:
            result.append(str(item))
    return ' '.join(result)

def _structure_to_lean_str_def (def_structure):
    params_str = _flatten_and_join(def_structure['params'])
    lean4_str = (def_structure['decl_type'] + ' ' + 
                def_structure['name'] + ' ' + 
                params_str + ' : ' + 
                def_structure['ret_type'] + ' :=\n  ' + 
                def_structure['expr_body'])
    return lean4_str

def get_lean_str_per_aux_func(aux_funcs, step_content_dict, recursive_related_list_for_all_aux):
    # env_str = lean4_code.split('-->>declare_auxiliary_types')[0]
    env_str = """
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
"""

    env_str = env_str + step_content_dict['declare_auxiliary_types'].strip() +'\n\n'
    output_str_dict = {}
    for aux_funcs in recursive_related_list_for_all_aux:
        aux_func_str = ""
        for aux_func in aux_funcs:
            aux_func_str += _structure_to_lean_str_def(aux_func) + "\n\n"
        output_str_dict[aux_func['name']] = env_str + aux_func_str + 'end' # the last func is the main one
    return output_str_dict

def get_lean_str_per_constraint(constraints_with_related_aux_objs, step_content_dict, lean4_code):
    # env_str = lean4_code.split('-->>declare_auxiliary_types')[0]
    env_str = """
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
"""

    env_str = env_str + step_content_dict['declare_auxiliary_types'].strip() + '\n\n' + step_content_dict['declare_mathematical_system'].strip().replace("<end_signal>","") +'\n\n'
    output_str_dict = {}
    for constraint in constraints_with_related_aux_objs:
        constraint_str = _structure_to_lean_str_def(constraint)
        aux_obj_str = ''
        for aux_obj in constraint['rela_aux_obj']:
            aux_obj_str += _structure_to_lean_str_def(aux_obj) + '\n\n'
        output_str_dict[constraint['name']] = env_str + aux_obj_str + constraint_str + '\nend'

    return output_str_dict


def lean4_code_parse_and_breakdown(lean4_code,break_down_or_not=True):
    error_list = []
    try :
        # parse lean4 code
        parsed_content = {}
        step_content_dict = split_lean4_string_by_separators(lean4_code)
        if step_content_dict == 'error':
            error_list.append('Error, did not follow the template, pay attention to the noncomputable section and steps name, noncomputable section must be ended with `\nend`.')
            return ('error',error_list)
        parsed_content['parsed_declare_mathematical_system'] = parse_system(step_content_dict['declare_mathematical_system'])
        parsed_content['parsed_declare_auxiliary_functions_or_predicates'] = parse_definitions(step_content_dict['declare_auxiliary_functions_or_predicates'])
        parsed_content['parsed_declare_constraints'] = parse_definitions(step_content_dict['declare_constraints'])
        parsed_content['parsed_declare_the_problem_statement'] = parse_definitions(step_content_dict['declare_the_problem_statement'])
        # rprint(parsed_content)
        for key in parsed_content.keys():
            if isinstance(parsed_content[key],str) and parsed_content[key].startswith('Error'):
                error_list.append(f'Validation Error: The {key[7:]} step deviates from the prescribed template format. Note that the naming of all identifiers must strictly adhere to the following regular expression pattern: /[\\w\']*/.')
                # error_list.append(parsed_content[key])
        if error_list != []:
            return ('error',error_list)
        # check parsed code
        error_list += system_check(parsed_content['parsed_declare_mathematical_system'])
        error_list += auxiliary_objects_check(parsed_content['parsed_declare_auxiliary_functions_or_predicates'])
        error_list += constraints_check(parsed_content['parsed_declare_constraints'])
        if error_list != []:
            return ('error',error_list) 
        error_list += problem_statement_check(parsed_content['parsed_declare_the_problem_statement'],parsed_content['parsed_declare_constraints'])
        if error_list != []:
            return ('error',error_list) 
        constraints_with_related_aux_objs,recursive_related_list_for_all_aux = antecedents_break_down(parsed_content['parsed_declare_constraints'],parsed_content['parsed_declare_auxiliary_functions_or_predicates'])
        error_list += invalid_constraints_check(parsed_content['parsed_declare_constraints'],parsed_content['parsed_declare_mathematical_system'],constraints_with_related_aux_objs)
        if error_list != []:
            return ('error',error_list) 
        

        if(break_down_or_not == True):
        # break down the code per constraint
            aux_funcs_str_dict = get_lean_str_per_aux_func(parsed_content['parsed_declare_auxiliary_functions_or_predicates'], step_content_dict, recursive_related_list_for_all_aux)
            code_break_down_dict = get_lean_str_per_constraint(constraints_with_related_aux_objs,step_content_dict,lean4_code)
            # check for magic method
            constraints_using_magic_method = {}
            for constraint in constraints_with_related_aux_objs:
                aux_obj_with_sorry = []
                for aux_obj in constraint['rela_aux_obj']:
                    if aux_obj['expr_body'].startswith('sorry'):
                        aux_obj_with_sorry.append(aux_obj['name'])
                if aux_obj_with_sorry != []:
                    constraints_using_magic_method[constraint['name']] = aux_obj_with_sorry
            return ('success',(parsed_content,code_break_down_dict,constraints_using_magic_method,constraints_with_related_aux_objs,aux_funcs_str_dict))
        else:
            return ('success', parsed_content)
    except :
        error_list.append('Your response must contain one ```lean4\n``` section, other\'s should not be enclosed in ```\n```section.')
        return('error',)