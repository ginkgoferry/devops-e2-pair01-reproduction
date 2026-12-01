"""Prepare prerequisite objects before tracing only clib-configure's link recipe.

This is a B-side target recheck, not the A-side full clean-build graph. Original
clib recipes and flags are preserved; GCC's .o/.d output pair stays outside this
single-output collector's trace. The target itself is rebuilt under strace.
"""
from pathlib import Path
import subprocess


def main():
    root=Path.cwd()
    if not (root/'src/clib-configure.c').is_file():raise ValueError('Not the selected clib project')
    subprocess.run(['make','clean'],check=True)
    objects=sorted(str(p.with_suffix('.o').relative_to(root)) for p in (root/'deps').glob('*/*.c'))
    if not objects:raise ValueError('Missing original clib prerequisite sources')
    subprocess.run(['make',*objects],check=True)
    if (root/'clib-configure').exists():raise ValueError('Recheck target must not be prebuilt')

if __name__=='__main__':main()
