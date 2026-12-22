import argparse
import csv
import hashlib
import json
import os
import stat
import sys
from collections import Counter
from pathlib import Path, PurePosixPath


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def snapshot(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Expected a real directory')
    files = {}
    def fail(error):
        raise error
    for directory, dirs, names in os.walk(root, onerror=fail, followlinks=False):
        for entry in sorted(dirs + names):
            p = Path(directory) / entry
            mode = p.lstat().st_mode
            if stat.S_ISLNK(mode):
                raise ValueError('Symbolic links are not supported')
            if stat.S_ISREG(mode):
                name = p.relative_to(root).as_posix()
                if not relative_name(name): raise ValueError('Unsupported file name')
                files[name] = digest(p)
            elif not stat.S_ISDIR(mode):
                raise ValueError('Unsupported filesystem entry')
    return files


def compare(expected, actual):
    return {'missing': sorted(expected.keys() - actual.keys()),
            'unexpected': sorted(actual.keys() - expected.keys()),
            'changed': sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k])}


def records(path, key, *, with_header=False):
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        if not reader.fieldnames or key not in reader.fieldnames or any(not x.strip() for x in reader.fieldnames) or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError('Missing key or invalid CSV header')
        rows = []
        for row in reader:
            if None in row or None in row.values() or not row[key].strip():
                raise ValueError('Malformed row or empty key')
            rows.append(row)
    return (reader.fieldnames, rows) if with_header else rows


def record_compare(a, b, key):
    left_header, left = records(a,key,with_header=True)
    right_header, right = records(b,key,with_header=True)
    if set(left_header) != set(right_header):
        raise ValueError('CSV headers differ')
    ca, cb = Counter(r[key] for r in left), Counter(r[key] for r in right)
    la, lb = {r[key]:r for r in left}, {r[key]:r for r in right}
    return {'missing': sorted(ca.keys()-cb.keys()), 'unexpected': sorted(cb.keys()-ca.keys()),
            'duplicates_expected': sorted(k for k,v in ca.items() if v>1),
            'duplicates_actual': sorted(k for k,v in cb.items() if v>1),
            'changed': sorted(k for k in ca.keys() & cb.keys() if la[k]!=lb[k])}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=unique_object)


def relative_name(name):
    return (isinstance(name, str) and bool(name) and '\\' not in name
            and ':' not in name and not any(ord(c) < 32 for c in name)
            and not PurePosixPath(name).is_absolute()
            and all(part not in ('', '.', '..') for part in name.split('/')))


REPORT_FIELDS = {
    'integrity': {'missing', 'unexpected', 'changed'},
    'recovery': {'missing', 'unexpected', 'changed'},
    'records': {'missing', 'unexpected', 'changed', 'duplicates_expected', 'duplicates_actual'},
    'dependencies': {'missing'},
}


def validate_report(report):
    if not isinstance(report, dict) or report.get('schema') != 'sct-report-v1':
        raise ValueError('Invalid report schema')
    check = report.get('check')
    findings = report.get('findings')
    if not isinstance(check, str) or check not in REPORT_FIELDS or not isinstance(findings, dict) or set(findings) != REPORT_FIELDS[check]:
        raise ValueError('Incomplete or invalid findings')
    if any(not isinstance(v, list) or any(not isinstance(x, str) or not x for x in v) for v in findings.values()):
        raise ValueError('Invalid findings values')
    if report.get('passed') is not (not any(findings.values())):
        raise ValueError('Inconsistent report outcome')
    return findings


def main(argv=None):
    p = argparse.ArgumentParser(description='Sunshine Continuity Toolkit: local verification, no telemetry')
    p.add_argument('--output', help='Write JSON report to a new file (never overwrite)')
    sub = p.add_subparsers(dest='command', required=True)
    for name,args in [('manifest',['directory']),('integrity',['manifest','directory']),('recovery',['manifest','directory']),('records',['expected','actual','key']),('dependencies',['requirements','directory']),('evidence',['report'])]:
        s=sub.add_parser(name)
        for arg in args: s.add_argument(arg)
    a=p.parse_args(argv)
    try:
        if a.command=='manifest':
            result={'schema':'sct-manifest-v1','files':snapshot(a.directory)}
            status=0
        else:
            if a.command in ('integrity','recovery'):
                m=load(a.manifest)
                if m.get('schema')!='sct-manifest-v1' or not isinstance(m.get('files'),dict): raise ValueError('Invalid manifest')
                if any(not relative_name(k) for k in m['files']): raise ValueError('Invalid manifest path')
                if any(not isinstance(v,str) or len(v)!=64 or any(c not in '0123456789abcdef' for c in v) for v in m['files'].values()): raise ValueError('Invalid SHA-256 digest')
                findings=compare(m['files'],snapshot(a.directory))
            elif a.command=='records': findings=record_compare(a.expected,a.actual,a.key)
            elif a.command=='dependencies':
                required=load(a.requirements)
                if not isinstance(required,list) or any(not relative_name(x) for x in required) or len(set(required)) != len(required): raise ValueError('Expected JSON list of relative file names')
                findings={'missing':sorted(set(required)-snapshot(a.directory).keys())}
            else:
                report=load(a.report)
                findings=validate_report(report)
            status=int(any(findings.values()))
            result={'schema':'sct-report-v1','check':report['check'] if a.command=='evidence' else a.command,'passed':status==0,'findings':findings}
        payload=json.dumps(result,indent=2,sort_keys=True)+'\n'
        if a.output:
            with open(a.output,'x',encoding='utf-8') as f: f.write(payload)
        else: print(payload,end='')
        return status
    except (OSError,ValueError,TypeError,AttributeError,KeyError,csv.Error) as e:
        print(f'Error: {e}',file=sys.stderr); return 2

if __name__=='__main__': sys.exit(main())
