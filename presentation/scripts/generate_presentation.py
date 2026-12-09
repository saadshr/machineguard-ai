"""Rebuild the editable deck using the installed Codex presentation runtime.

Requires pypdf, openpyxl and defusedxml in the selected Python environment.
No models are fitted or modified. No network operation or Git push occurs.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node', default=os.getenv('RUNTIME_NODE'), required=not os.getenv('RUNTIME_NODE'))
    parser.add_argument('--modules', default=os.getenv('RUNTIME_NODE_MODULES'), required=not os.getenv('RUNTIME_NODE_MODULES'))
    parser.add_argument('--skill', default=os.getenv('PRESENTATIONS_SKILL_DIR'), required=not os.getenv('PRESENTATIONS_SKILL_DIR'))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    if (root / 'presentation/MachineGuard_AI_Presentation.pptx').exists():
        parser.error('Preserve the existing final deck in another location before rebuilding.')
    env = dict(os.environ, RUNTIME_NODE_MODULES=args.modules,
               PRESENTATIONS_SKILL_DIR=args.skill, RUNTIME_PYTHON=sys.executable)
    env.pop('SKIP_RENDER', None)
    env.pop('RENDER_SLIDES', None)
    scripts = root / 'presentation/scripts'
    steps = [
        [sys.executable, '-X', 'utf8', str(scripts/'prepare_sources.py')],
        [args.node, '--check', str(scripts/'generate_presentation.mjs')],
        [args.node, str(scripts/'generate_presentation.mjs')],
        [sys.executable, '-X', 'utf8', str(scripts/'polish_package.py')],
        [args.node, '--check', str(scripts/'finalize.mjs')],
        [args.node, str(scripts/'finalize.mjs')],
        ['pwsh', '-NoProfile', '-File', str(scripts/'export_powerpoint.ps1')],
        [sys.executable, '-X', 'utf8', str(scripts/'audit_presentation.py')],
    ]
    for command in steps:
        subprocess.run(command, cwd=root, env=env, check=True)
    print('Deck and PDF generated. Render the PDF and inspect every slide before delivery.')


if __name__ == '__main__':
    main()
