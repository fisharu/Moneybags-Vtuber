#!/usr/bin/env python3
"""Fail-closed gate runner for stage 04_export.

Runs every gate against one VRM, prints one PASS/FAIL line per gate, writes a gate report and a
check record, and exits non-zero if any gate fails. Gates that cannot judge (no reference) FAIL;
they are never silently skipped.

Usage:
    python _tools/gates/gates.py <file.vrm> --out <stage output dir>
        [--vrm-spec 1.0|0.0]        destination format (default 1.0 for Warudo)
        [--expect-bones N]          exact humanoid bone count, set by the character (no default)
        [--stretch-ref <vrm>]       approved VRM of this character; required by stretch_probe
        [--sclera-material NAME]    eye sclera material name, from the character rules (required by eye_ray)
        [--iris-material NAME]      eye iris material name, from the character rules (required by eye_ray)
        [--ref <vrm>]               optional; adds the order-aware vertex_compare gate

Writes into --out:
    gate_report.md   the runner's real output, per gate
    check.md         first line `pass` or `fail: <why>`, per the stage contract

Environment:
    BLENDER          path to the Blender executable (no default; set it or pass it in the env)

Blender gates run with --python-exit-code 1, so a crash also fails them.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get('BLENDER', '')
CHECK_VRM = os.path.join(HERE, 'check_vrm.py')


def run(cmd, env=None):
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           universal_newlines=True, env=env)
    except OSError as exc:
        return 127, 'could not launch %r: %s' % (cmd[0], exc)
    return p.returncode, p.stdout


def summary_line(out):
    for line in out.splitlines():
        if 'SUMMARY' in line:
            return line[line.index('SUMMARY') + len('SUMMARY'):].strip()
    return '(no summary line)'


def blender(script, extra, env=None):
    if not BLENDER or not os.path.exists(BLENDER):
        return 127, 'BLENDER is not set or does not exist (%r)' % BLENDER
    return run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1',
                '--python', os.path.join(HERE, script), '--'] + extra, env=env)


def run_gates(target, ref, vrm_spec, expect_bones, stretch_ref, sclera, iris):
    gates = []

    checker = [sys.executable, CHECK_VRM, target, '--spec', vrm_spec]
    if expect_bones is not None:
        checker += ['--expect-bones', str(expect_bones)]
    rc, out = run(checker)
    gates.append(('structure', rc, summary_line(out)))

    if sclera and iris:
        env = dict(os.environ, SCLERA_MATERIAL=sclera, IRIS_MATERIAL=iris, VRM_SPEC=vrm_spec)
        rc, out = blender('eye_ray.py', [target], env=env)
    else:
        rc, out = 1, 'no sclera/iris material names given (--sclera-material, --iris-material); cannot judge'
    gates.append(('eye_ray', rc, summary_line(out)))

    if stretch_ref and os.path.exists(stretch_ref):
        env = dict(os.environ, STRETCH_REF=stretch_ref)
        rc, out = blender('stretch_probe.py', [target], env=env)
        gates.append(('stretch_probe', rc, summary_line(out)))
    else:
        gates.append(('stretch_probe', 1,
                      'no approved reference given (--stretch-ref); cannot judge'))

    rc, out = blender('spikes.py', [target])
    gates.append(('spikes', rc, summary_line(out)))

    rc, out = blender('mouth_shells.py', [target])
    gates.append(('mouth_shells', rc, summary_line(out)))

    if ref:
        rc, out = blender('vertex_compare.py', [target, ref])
        gates.append(('vertex_compare', rc, summary_line(out)))
    else:
        gates.append(('vertex_compare', None, 'SKIP (no --ref given)'))
    return gates


def table(gates):
    lines = ['%-15s %-4s  %s' % ('gate', 'res', 'key numbers')]
    failed = 0
    for name, rc, s in gates:
        if rc is None:
            result = 'SKIP'
        elif rc == 0:
            result = 'PASS'
        else:
            result = 'FAIL'
            failed += 1
        lines.append('%-15s %-4s  %s' % (name, result, s))
    return lines, failed


def main():
    ap = argparse.ArgumentParser(description='Run every gate against one VRM.')
    ap.add_argument('target')
    ap.add_argument('--out', required=True, help='stage output directory for gate_report.md and check.md')
    ap.add_argument('--vrm-spec', choices=('0.0', '1.0'), default='1.0')
    ap.add_argument('--expect-bones', type=int, default=None)
    ap.add_argument('--stretch-ref', default=None)
    ap.add_argument('--ref', default=None)
    ap.add_argument('--sclera-material', default=None)
    ap.add_argument('--iris-material', default=None)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    report_path = os.path.join(args.out, 'gate_report.md')
    check_path = os.path.join(args.out, 'check.md')

    if not os.path.exists(args.target):
        reason = 'input %s does not exist' % args.target
        _write(report_path, check_path, [reason], reason)
        print('FAIL  input: ' + reason)
        return 1

    gates = run_gates(args.target, args.ref, args.vrm_spec, args.expect_bones, args.stretch_ref,
                      args.sclera_material, args.iris_material)
    lines, failed = table(gates)
    for line in lines:
        print(line)
    print('---')
    print('%d gate(s) failed' % failed)

    if failed:
        names = ', '.join(n for n, rc, _ in gates if rc not in (0, None))
        reason = 'gate(s) failed: %s' % names
    else:
        reason = None
    _write(report_path, check_path, lines + ['---', '%d gate(s) failed' % failed], reason)
    return 1 if failed else 0


def _write(report_path, check_path, lines, reason):
    with open(report_path, 'w', encoding='utf-8') as fh:
        fh.write('# Gate report\n\n```\n' + '\n'.join(lines) + '\n```\n')
    with open(check_path, 'w', encoding='utf-8') as fh:
        fh.write(('fail: ' + reason if reason else 'pass') + '\n')


if __name__ == '__main__':
    sys.exit(main())
