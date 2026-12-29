import sys
import os
import difflib
import html
import re

def get_word_diff_html(line1, line2):
    """Compares two strings word-by-word and returns an inline HTML string."""
    words1 = re.split(r"(\s+)", line1)
    words2 = re.split(r"(\s+)", line2)

    matcher = difflib.SequenceMatcher(None, words1, words2)
    line_elements = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            chunk = "".join(words1[i1:i2])
            line_elements.append(f"<span>{html.escape(chunk)}</span>")
        elif tag == "replace":
            del_chunk = "".join(words1[i1:i2])
            ins_chunk = "".join(words2[j1:j2])
            if del_chunk:
                line_elements.append(f"<del class='change-item'>{html.escape(del_chunk)}</del>")
            if ins_chunk:
                line_elements.append(f"<ins class='change-item'>{html.escape(ins_chunk)}</ins>")
        elif tag == "delete":
            chunk = "".join(words1[i1:i2])
            line_elements.append(f"<del class='change-item'>{html.escape(chunk)}</del>")
        elif tag == "insert":
            chunk = "".join(words2[j1:j2])
            line_elements.append(f"<ins class='change-item'>{html.escape(chunk)}</ins>")

    return "".join(line_elements)

def generate_track_changes_html(file1_path, file2_path):
    """Generates an HTML report highlighting edits with automated naming syntax."""
    if not os.path.exists(file1_path):
        print(f"Error: Source file '{file1_path}' does not exist.")
        sys.exit(1)
    if not os.path.exists(file2_path):
        print(f"Error: Comparison file '{file2_path}' does not exist.")
        sys.exit(1)

    # Automatically derive the exact output path structure requested
    output_html_path = f"{file1_path}_diff_report.html"

    print(f"Reading files: {file1_path} vs {file2_path}...")
    with open(file1_path, "r", encoding="utf-8") as f:
        lines1 = f.readlines()
    with open(file2_path, "r", encoding="utf-8") as f:
        lines2 = f.readlines()

    line_matcher = difflib.SequenceMatcher(None, lines1, lines2)
    html_elements = []

    for tag, i1, i2, j1, j2 in line_matcher.get_opcodes():
        if tag == "equal":
            for line in lines1[i1:i2]:
                html_elements.append(f"<span>{html.escape(line)}</span>")
        elif tag == "replace":
            sub_lines1 = lines1[i1:i2]
            sub_lines2 = lines2[j1:j2]
            max_len = max(len(sub_lines1), len(sub_lines2))

            for k in range(max_len):
                l1 = sub_lines1[k] if k < len(sub_lines1) else ""
                l2 = sub_lines2[k] if k < len(sub_lines2) else ""

                if l1 and l2:
                    html_elements.append(get_word_diff_html(l1, l2))
                elif l1:
                    html_elements.append(f"<del class='change-item'>{html.escape(l1)}</del>")
                elif l2:
                    html_elements.append(f"<ins class='change-item'>{html.escape(l2)}</ins>")
        elif tag == "delete":
            for line in lines1[i1:i2]:
                html_elements.append(f"<del class='change-item'>{html.escape(line)}</del>")
        elif tag == "insert":
            for line in lines2[j1:j2]:
                html_elements.append(f"<ins class='change-item'>{html.escape(line)}</ins>")

    html_template = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Track Changes Report</title>
    <style>
        body {{
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 14px;
            line-height: 1.6;
            background-color: #fcfcfc;
            color: #333;
            padding: 30px;
            margin-bottom: 80px;
        }}
        .container {{
            background: #ffffff;
            border: 1px solid #e1e4e8;
            border-radius: 4px;
            padding: 20px;
        }}
        pre {{
            margin: 0;
            white-space: pre-wrap;
            word-wrap: normal;
        }}
        del {{
            color: #cc0000;
            text-decoration: line-through;
            background-color: #ffeef0;
            font-weight: bold;
        }}
        ins {{
            color: #0000cc;
            text-decoration: underline;
            background-color: #e6ffed;
            font-weight: bold;
        }}
        .legend {{
            margin-bottom: 20px;
            font-family: sans-serif;
            font-size: 13px;
        }}
        .nav-panel {{
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #24292e;
            color: #fff;
            padding: 12px 18px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            font-family: sans-serif;
            font-size: 14px;
            display: flex;
            align-items: center;
            gap: 12px;
            z-index: 1000;
        }}
        .nav-btn {{
            background: #0366d6;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-weight: bold;
        }}
        .nav-btn:hover {{
            background: #0056b3;
        }}
        .kbd-hint {{
            background: #444;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 11px;
            color: #fff;
        }}
        .active-highlight {{
            outline: 3px solid #ff9900 !important;
            outline-offset: 2px;
            background-color: #fff3cd !important;
        }}
    </style>
</head>
<body>
    <div class="legend">
        <strong>Track Changes Report:</strong> Compare <code>{html.escape(file1_path)}</code> &rarr; <code>{html.escape(file2_path)}</code><br>
        <del>Deleted Content</del> | <ins>Inserted Content</ins>
    </div>
    
    <div class="container">
        <pre>{"".join(html_elements)}</pre>
    </div>

    <div class="nav-panel">
        <span>Changes: <strong id="current-pos">0</strong> / <strong id="total-changes">0</strong></span>
        <button class="nav-btn" onclick="navigateChange(-1)">Prev <span class="kbd-hint">P</span></button>
        <button class="nav-btn" onclick="navigateChange(1)">Next <span class="kbd-hint">N</span></button>
    </div>

    <script>
        let currentIndex = -1;
        const changes = document.querySelectorAll('.change-item');
        document.getElementById('total-changes').innerText = changes.length;

        function navigateChange(direction) {{
            if (changes.length === 0) return;
            
            if (currentIndex >= 0 && currentIndex < changes.length) {{
                changes[currentIndex].classList.remove('active-highlight');
            }}

            currentIndex += direction;
            
            if (currentIndex >= changes.length) currentIndex = 0;
            if (currentIndex < 0) currentIndex = changes.length - 1;

            const targetElement = changes[currentIndex];
            targetElement.classList.add('active-highlight');
            targetElement.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
            document.getElementById('current-pos').innerText = currentIndex + 1;
        }}

        document.addEventListener('keydown', function(e) {{
            const key = e.key.toLowerCase();
            if (key === 'n') {{
                navigateChange(1);
            }} else if (key === 'p') {{
                navigateChange(-1);
            }}
        }});
    </script>
</body>
</html>
"""

    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_template)

    print(f"Success! Automated report built at: {output_html_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python track_changes.py <file1> <file2>")
        print("Example: python track_changes.py filename.py any.xml")
        sys.exit(1)

    generate_track_changes_html(sys.argv[1], sys.argv[2])
