import os
import json
import glob
from datetime import datetime

# Path Configuration
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPOS_ROOT = os.path.dirname(SCRIPT_DIR)
BUILD_DIR = os.path.join(SCRIPT_DIR, "build")

def get_last_updated(path):
    try:
        max_mtime = 0
        for root, _, files in os.walk(path):
            if any(skip in root for skip in ['.git', 'obj', 'build', '.deps']):
                continue
            for f in files:
                mtime = os.path.getmtime(os.path.join(root, f))
                if mtime > max_mtime:
                    max_mtime = mtime
        return datetime.fromtimestamp(max_mtime).isoformat() if max_mtime > 0 else "Unknown"
    except Exception:
        return "Unknown"

def extract_description(project_path):
    readme_path = os.path.join(project_path, 'README.md')
    if os.path.exists(readme_path):
        try:
            with open(readme_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()[:10]
                desc = " ".join([l.strip() for l in lines if l.strip() and not l.startswith('#')])
                return desc[:200] + "..." if len(desc) > 200 else desc
        except:
            pass
    
    pm_path = os.path.join(project_path, 'ProjectMakefile')
    if os.path.exists(pm_path):
        return "Project controlled by ProjectMakefile"
    
    return "No description available."

def audit_project(project_path):
    project_name = os.path.basename(project_path)
    print(f"Auditing project: {project_name}")
    
    audit_data = {
        "name": project_name,
        "path": project_path,
        "description": extract_description(project_path),
        "last_updated": get_last_updated(project_path),
        "is_quintessence_driven": os.path.isdir(os.path.join(project_path, 'quintessence')),
        "components": {}
    }
    
    fragment_dirs = {
        "quintessence": "quintessence",
        "header": "include",
        "source": "src",
        "test": "tests",
        "docs": "docs",
        "documentation": "documentation"
    }
    
    patterns = {
        "quintessence": "**/*.q.yml",
        "header": "**/*.hpp",
        "source": "**/*.cpp",
        "test": "**/*Test.cpp",
        "docs": "**/*.md",
        "documentation": "**/*.md"
    }

    all_bases = set()

    for frag_type, sub_dir in fragment_dirs.items():
        base_dir = os.path.join(project_path, sub_dir)
        if not os.path.isdir(base_dir):
            continue
            
        pattern = patterns[frag_type]
        for file_path in glob.glob(os.path.join(base_dir, pattern), recursive=True):
            rel_path = os.path.relpath(file_path, base_dir)
            
            if frag_type == "quintessence":
                base = rel_path[:-6]
            elif frag_type == "test":
                base = rel_path[:-8]
            elif frag_type in ["docs", "documentation"]:
                base = rel_path[:-3]
            elif frag_type in ["header", "source"]:
                base = rel_path[:-4]
            
            all_bases.add(base)

    for base in sorted(list(all_bases)):
        if base.lower() in ["readme", "projectmakefile", "testrunner"] or base.endswith("TestRunner"):
            continue

        comp_info = {
            "has_q_yml": os.path.exists(os.path.join(project_path, "quintessence", base + ".q.yml")),
            "has_hpp": os.path.exists(os.path.join(project_path, "include", base + ".hpp")),
            "has_cpp": os.path.exists(os.path.join(project_path, "src", base + ".cpp")),
            "has_test": os.path.exists(os.path.join(project_path, "tests", base + "Test.cpp")),
            "doc_location": None,
            "top_level_namespace": base.split('/')[0] if '/' in base else None
        }
        
        if os.path.exists(os.path.join(project_path, "docs", base + ".md")):
            comp_info["doc_location"] = "docs"
        elif os.path.exists(os.path.join(project_path, "documentation", base + ".md")):
            comp_info["doc_location"] = "documentation"
            
        audit_data["components"][base] = comp_info
        
    return audit_data

def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    
    dir_entries = [d for d in os.listdir(REPOS_ROOT) if os.path.isdir(os.path.join(REPOS_ROOT, d))]
    project_folder_names = set(dir_entries)

    projects = []
    for p_name in sorted(dir_entries):
        p_path = os.path.join(REPOS_ROOT, p_name)
        if p_name.startswith('.') and p_name != ".dotfiles":
            continue

        projects.append(audit_project(p_path))
        
    db_payload = {
        "projects": projects,
        "project_folder_names": list(project_folder_names)
    }

    db_path = os.path.join(BUILD_DIR, "components_db.json")
    with open(db_path, "w", encoding='utf-8') as f:
        json.dump(db_payload, f, indent=2)
    
    print(f"\nAudit complete. Database written to {db_path}")

if __name__ == "__main__":
    main()
