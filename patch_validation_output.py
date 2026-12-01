from pathlib import Path

path = Path("tools/dataset_tools.py")
source = path.read_text(encoding="utf-8")

old = '''    return {
        "valid": True,
        "row_count": len(data),
        "message": "Dataset validation successful.",
    }
'''

new = '''    return {
        "valid": True,
        "data": data,
        "row_count": len(data),
        "message": "Dataset validation successful.",
    }
'''

if new in source:
    print("Already patched.")
elif old not in source:
    raise SystemExit("Could not locate validation return block.")
else:
    source = source.replace(old, new, 1)
    path.write_text(source, encoding="utf-8")
    print("PATCH SUCCESSFUL: Validation now preserves dataset records.")