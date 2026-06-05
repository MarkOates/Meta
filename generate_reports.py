import json
import os
from datetime import datetime

# Path Configuration
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.path.join(SCRIPT_DIR, "build")

def generate_html_header(title, depth=0):
    rel_path = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; max-width: 1200px; margin: 0 auto; padding: 20px; background-color: #f4f7f6; }}
        h1, h2, h3 {{ color: #2c3e50; }}
        .card {{ background: #fff; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); padding: 20px; margin-bottom: 20px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 10px; background: #fff; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background-color: #34495e; color: white; }}
        tr:hover {{ background-color: #f9f9f9; }}
        .badge {{ padding: 4px 8px; border-radius: 4px; font-size: 0.85em; font-weight: bold; }}
        .badge-present {{ background-color: #27ae60; color: white; }}
        .badge-missing {{ background-color: #e74c3c; color: white; }}
        .badge-warning {{ background-color: #f39c12; color: white; }}
        .badge-info {{ background-color: #2980b9; color: white; }}
        .duplicate-highlight {{ color: #c0392b; font-weight: bold; border-left: 4px solid #c0392b; padding-left: 8px; }}
        .floating-highlight {{ color: #8e44ad; font-weight: bold; }}
        a {{ color: #2980b9; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .stat-item {{ background: #34495e; color: white; padding: 20px; border-radius: 8px; text-align: center; }}
        .stat-value {{ font-size: 2em; font-weight: bold; display: block; }}
        .stat-label {{ font-size: 0.9em; opacity: 0.8; }}
        nav {{ margin-bottom: 20px; padding: 10px; background: #fff; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
    </style>
</head>
<body>
    <nav>
        <a href="{rel_path}index.html">Main Index</a> | 
        <a href="{rel_path}duplicates.html">All Duplicates</a>
    </nav>
"""

def generate_html_footer():
    return f"""
    <footer style="margin-top: 50px; border-top: 1px solid #ddd; padding-top: 20px; font-size: 0.8em; color: #777;">
        Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    </footer>
</body>
</html>
"""

def main():
    db_path = os.path.join(BUILD_DIR, "components_db.json")
    
    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        return

    with open(db_path, "r", encoding='utf-8') as f:
        payload = json.load(f)
        projects = payload["projects"]
        project_folder_names = set(payload["project_folder_names"])

    # 1. Global Duplication & Namespace Mapping
    component_global_map = {} # component_name -> [project_names]
    namespace_map = {} # namespace -> { "projects": [project_names], "components": [comp_names] }
    
    for p in projects:
        for c_path, fragments in p["components"].items():
            if c_path not in component_global_map:
                component_global_map[c_path] = []
            component_global_map[c_path].append(p["name"])
            
            ns = fragments["top_level_namespace"]
            if ns:
                if ns not in namespace_map:
                    namespace_map[ns] = {"projects": set(), "components": set()}
                namespace_map[ns]["projects"].add(p["name"])
                namespace_map[ns]["components"].add(c_path)

    duplicates = {k: v for k, v in component_global_map.items() if len(v) > 1}
    sorted_duplicates = sorted(duplicates.items(), key=lambda item: len(item[1]), reverse=True)
    
    floating_namespaces = {ns: data for ns, data in namespace_map.items() if ns not in project_folder_names}

    # 2. Generate Project Pages
    projects_dir = os.path.join(BUILD_DIR, "projects")
    os.makedirs(projects_dir, exist_ok=True)
    for p in projects:
        p_filename = os.path.join(projects_dir, f"{p['name']}.html")
        with open(p_filename, "w", encoding='utf-8') as f:
            f.write(generate_html_header(f"Project: {p['name']}", depth=1))
            f.write(f"""
    <div class="card">
        <h1>{p['name']}</h1>
        <p><strong>Path:</strong> <code>{p['path']}</code></p>
        <p><strong>Last Updated:</strong> {p['last_updated']}</p>
        <p><strong>Quintessence Driven:</strong> {'<span class="badge badge-present">Yes</span>' if p['is_quintessence_driven'] else '<span class="badge badge-warning">No</span>'}</p>
        <p><strong>Description:</strong> {p['description']}</p>
    </div>

    <h2>Components ({len(p['components'])})</h2>
    <table>
        <thead>
            <tr>
                <th>Component Path</th>
                <th>Namespace</th>
                <th>Q.YML</th>
                <th>Header</th>
                <th>Source</th>
                <th>Test</th>
                <th>Docs</th>
                <th>Duplicates</th>
            </tr>
        </thead>
        <tbody>
""")
            for c_path, fragments in sorted(p["components"].items()):
                is_duplicate = c_path in duplicates
                ns = fragments["top_level_namespace"]
                is_floating = ns in floating_namespaces
                
                dup_projects = [dp for dp in duplicates.get(c_path, []) if dp != p["name"]]
                dup_links = ", ".join([f'<a href="{dp}.html">{dp}</a>' for dp in dup_projects])

                f.write(f"""
            <tr>
                <td class="{'duplicate-highlight' if is_duplicate else ''}">{c_path}</td>
                <td><span class="{'floating-highlight' if is_floating else ''}">{ns or '-'}</span></td>
                <td>{'<span class="badge badge-present">✓</span>' if fragments['has_q_yml'] else '<span class="badge badge-missing">✗</span>'}</td>
                <td>{'<span class="badge badge-present">✓</span>' if fragments['has_hpp'] else '<span class="badge badge-missing">✗</span>'}</td>
                <td>{'<span class="badge badge-present">✓</span>' if fragments['has_cpp'] else '<span class="badge badge-missing">✗</span>'}</td>
                <td>{'<span class="badge badge-present">✓</span>' if fragments['has_test'] else '<span class="badge badge-missing">✗</span>'}</td>
                <td>{f'<span class="badge badge-present">✓ ({fragments["doc_location"]})</span>' if fragments['doc_location'] else '<span class="badge badge-missing">✗</span>'}</td>
                <td>{dup_links if is_duplicate else '-'}</td>
            </tr>
""")
            f.write("""
        </tbody>
    </table>
""")
            f.write(generate_html_footer())

    # 3. Generate Duplicates Page
    duplicates_filename = os.path.join(BUILD_DIR, "duplicates.html")
    with open(duplicates_filename, "w", encoding='utf-8') as f:
        f.write(generate_html_header("All Duplicated Components"))
        f.write(f"""
    <h1>All Duplicated Components ({len(duplicates)})</h1>
    <div class="card">
        <p>This page lists every component found in more than one project.</p>
        <table>
            <thead>
                <tr>
                    <th>Component Name</th>
                    <th>Count</th>
                    <th>Projects</th>
                </tr>
            </thead>
            <tbody>
""")
        for c_name, p_names in sorted_duplicates:
            p_links = ", ".join([f'<a href="projects/{pn}.html">{pn}</a>' for pn in p_names])
            f.write(f"""
            <tr>
                <td class="duplicate-highlight">{c_name}</td>
                <td><span class="badge badge-warning">{len(p_names)}</span></td>
                <td>{p_links}</td>
            </tr>
""")
        f.write("""
            </tbody>
        </table>
    </div>
""")
        f.write(generate_html_footer())

    # 4. Generate Index Page
    total_components = sum(len(p["components"]) for p in projects)
    index_filename = os.path.join(BUILD_DIR, "index.html")
    with open(index_filename, "w", encoding='utf-8') as f:
        f.write(generate_html_header("Codebase Audit Index"))
        f.write(f"""
    <h1>Codebase Audit Overview</h1>
    
    <div class="stats-grid">
        <div class="stat-item"><span class="stat-value">{len(projects)}</span><span class="stat-label">Projects</span></div>
        <div class="stat-item"><span class="stat-value">{total_components}</span><span class="stat-label">Total Component Instances</span></div>
        <div class="stat-item"><span class="stat-value">{len(duplicates)}</span><span class="stat-label">Duplicated Names</span></div>
        <div class="stat-item"><span class="stat-value">{len(floating_namespaces)}</span><span class="stat-label">Floating Namespaces</span></div>
    </div>

    <div class="card">
        <h2>Floating Projects (Namespaces without a home)</h2>
        <p>These namespaces exist inside project folders but do not have a dedicated directory in the Repos/ root.</p>
        <table>
            <thead>
                <tr>
                    <th>Namespace</th>
                    <th>Components</th>
                    <th>Found In Projects</th>
                </tr>
            </thead>
            <tbody>
""")
        for ns, data in sorted(floating_namespaces.items()):
            p_links = ", ".join([f'<a href="projects/{pn}.html">{pn}</a>' for pn in sorted(list(data["projects"]))])
            f.write(f"""
                <tr>
                    <td class="floating-highlight">{ns}</td>
                    <td>{len(data["components"])}</td>
                    <td>{p_links}</td>
                </tr>
""")
        f.write(f"""
            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Top Duplicated Components</h2>
        <p>The following components exist in multiple projects.</p>
        <table>
            <thead>
                <tr>
                    <th>Component Name</th>
                    <th>Count</th>
                    <th>Projects</th>
                </tr>
            </thead>
            <tbody>
""")
        for c_name, p_names in sorted_duplicates[:20]:
            p_links = ", ".join([f'<a href="projects/{pn}.html">{pn}</a>' for pn in p_names])
            f.write(f"""
                <tr>
                    <td class="duplicate-highlight">{c_name}</td>
                    <td><span class="badge badge-warning">{len(p_names)}</span></td>
                    <td>{p_links}</td>
                </tr>
""")
        f.write(f"""
            </tbody>
        </table>
        <p><a href="duplicates.html" style="font-weight: bold; font-size: 1.1em;">View all {len(sorted_duplicates)} duplicated components...</a></p>
    </div>

    <h2>All Projects</h2>
    <table>
        <thead>
            <tr>
                <th>Project Name</th>
                <th>Last Updated</th>
                <th>Components</th>
                <th>Quintessence</th>
            </tr>
        </thead>
        <tbody>
""")
        for p in projects:
            f.write(f"""
            <tr>
                <td><a href="projects/{p['name']}.html"><strong>{p['name']}</strong></a></td>
                <td>{p['last_updated'][:10]}</td>
                <td>{len(p['components'])}</td>
                <td>{'<span class="badge badge-present">Yes</span>' if p['is_quintessence_driven'] else '<span class="badge badge-warning">No</span>'}</td>
            </tr>
""")
        f.write("""
        </tbody>
    </table>
""")
        f.write(generate_html_footer())

    print(f"Reports generated successfully in {BUILD_DIR}")

if __name__ == "__main__":
    main()
