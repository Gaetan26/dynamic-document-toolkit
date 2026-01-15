
from pathlib import Path
from docxtpl import DocxTemplate
from .system import SYSTEM
import subprocess, json
import jinja2


TAGS_TYPE_MAP = {
    "int": "int",
    "str": "string",
    "float": "float",
    "bool": "bool"
}

TAGS_TYPE_SUFFIX = {
    "string": "str",
    "int": "int",
    "float": "float",
    "bool": "bool",
    None: "any"
}

ALLOWED_CONVERSIONS_FORMAT = [
    "docx", 
    "doc", 
    "pdf",
]

ALLOWED_TEMPLATES_FORMAT = [
    "docx",
]

SYSTEM_OBJECT = SYSTEM
SYSTEM_TAG_NAME = "sys"

class LibreOfficeError(Exception):
    pass

class DDTError(Exception):
    pass

def convert_with_libreoffice(input_file:Path, output_dir:Path, output_format:str, timeout:int = 30) -> Path:
    input_file = input_file.resolve()
    output_dir = output_dir.resolve()
    input_format = input_file.suffix.lower().removeprefix(".")

    if not input_file.exists():
        raise FileNotFoundError("file not found")
        
    if not input_format in ALLOWED_CONVERSIONS_FORMAT:
        raise LibreOfficeError("file format not allowed")

    if not output_format in ALLOWED_CONVERSIONS_FORMAT:
        raise ("output format not allowed")
    output_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        "libreoffice",
        "--headless",
        "--nologo",
        "--nolockcheck",
        "--nodefault",
        "--convert-to", output_format,
        str(input_file),
        "--outdir", str(output_dir)
    ]

    try:
        subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True
        )
    except subprocess.TimeoutExpired:
        raise LibreOfficeError("conversion expired (timeout)")
    except subprocess.CalledProcessError as e:
        raise LibreOfficeError(f"LibreOffice Error:\n{e.stderr or e.stdout}")
    
    output_file = output_dir / f"{input_file.stem}.{output_format}"
    if not output_file.exists():
        raise LibreOfficeError("file converted not found!")

    return output_file

# ---

def insert_tree_path(tree:dict, parts:list, var_type:str = None) -> bool:
    current = tree
    for i, part in enumerate(parts):
        is_last = i == len(parts) - 1

        if part not in current:
            if is_last:
                current[part] = {
                    "type": var_type or "any",
                }
            else:
                current[part] = {}

        if not is_last:
            current = current[part]

    return True

def create_tree(tags):
    schema = {}
    for raw_tag in tags:
        parts = raw_tag.split("_")
        var_type = None

        if parts[-1] in TAGS_TYPE_MAP:
            var_type = TAGS_TYPE_MAP[parts[-1]]
            parts = parts[:-1]

        insert_tree_path(schema, parts, var_type)
    
    return schema

def list_template_tags(template_path:str) -> list:
    template = DocxTemplate(template_path)
    tags = template.get_undeclared_template_variables()
    return tags

def create_tags_scheme(template_path:str) -> dict:
    tags = list_template_tags(template_path)
    tags.remove(SYSTEM_TAG_NAME)
    schema = create_tree(tags)
    return schema

def flatten_schema_values(schema:dict, prefix:list = None) -> dict:
    result = {}
    prefix = prefix or []

    for key, value in schema.items():
        if isinstance(value, dict) and "type" not in value:
            nested = flatten_schema_values(value, prefix + [key])
            result.update(nested)
        else:
            var_type = None
            var_value = None

            if isinstance(value, dict):
                var_type = value.get("type", None)
                var_value = value.get("value", None)
            else:
                var_value = value

            suffix = TAGS_TYPE_SUFFIX.get(var_type, "any")
            var_name = "_".join(prefix + [key, suffix])

            result[var_name] = var_value

    return result

def check_schema(template_path:str, schema: dict) -> bool:
    correct_schema = flatten_schema_values(create_tags_scheme(template_path))
    current_schema = flatten_schema_values(schema)

    if not correct_schema.keys() == current_schema.keys():
        missing_tags = correct_schema.keys() - current_schema.keys()
        excess_tags = current_schema.keys() - correct_schema.keys()
        
        missing_tags_tree = create_tree(missing_tags)
        excess_tags_tree = create_tree(excess_tags)

        raise DDTError(
            "schema given is not correct\n" + 
            f"MISSING TAGS\n{json.dumps(missing_tags_tree, indent=2)}\n\n" + 
            f"EXCESS TAGS\n{json.dumps(excess_tags_tree, indent=2)}"
        )
    
    return True

def check_template(template_path:str) -> bool:
    template = Path(template_path).resolve()
    if not template.exists():
        raise DDTError(f"template `{template}` not found!")
    return True

def check_template_format(template_path:str) -> bool:
    template = Path(template_path).resolve()
    template_format = template.suffix.removeprefix(".")
    if not template_format in ALLOWED_TEMPLATES_FORMAT:
        raise DDTError(f"template format: `.{template_format}` not allowed!")
    return True

def fill_template(template_path: str, schema: dict, output_dir:str, output_name:str) -> Path:
    check_template(template_path)
    check_template_format(template_path)
    
    check_schema(template_path=template_path, schema=schema)
    schema = flatten_schema_values(schema)

 
    document = DocxTemplate(template_path)
    document_format = template_path.split(".")[-1]
    
    jinja_env = jinja2.Environment()
    jinja_env.globals[SYSTEM_TAG_NAME] = SYSTEM_OBJECT(document)

    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    output_name = f"{str(output_dir)}/{output_name}.{document_format}"
    document.render(schema, jinja_env=jinja_env)
    document.save(output_name)
