"""Print a daily record from a pinned git history, independent of the current checkout."""
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def history(revision):
    def git(*args):
        return subprocess.check_output(['git', *args],cwd=ROOT,text=True).strip()
    sha = git('rev-parse','--verify',revision+'^{commit}')
    days = defaultdict(list)
    for row in git('log','--reverse','--format=%at%x09%H%x09%s',sha).splitlines():
        epoch,commit,subject = row.split('\t',2)
        day = datetime.fromtimestamp(int(epoch),ZoneInfo('Asia/Kolkata')).date()
        days[day].append((commit,subject))
    total = sum(map(len,days.values()))
    span = (max(days)-min(days)).days+1
    lines = ['# Project activity by day','',
             f'From {min(days)} through {max(days)}, **{len(days)} days with commits** '
             f'across {span} calendar days. The history includes {total} commits, including merges.','',
             'Dates use author time in India. Gaps can include unattended experiments. '
             'Commits do not measure work hours, GPU time or scientific progress. '
             'Each link shows one example from that day.','',
             '| Date | Commits | Example change |','|---|---:|---|']
    for day, entries in sorted(days.items()):
        commit, subject = next(((c,s) for c,s in entries if not s.lower().startswith(
            ('initial commit','handoff','merge ','update handoff','record handoff'))),entries[0])
        label = subject.replace('|','/').replace('[','(').replace(']',')')
        if len(label)>112:
            label = label[:112].rsplit(' ',1)[0]+'…'
        lines.append(f'| {day} | {len(entries)} | [{label}](https://github.com/bytes06runner/Lenser/commit/{commit}) |')
    return '\n'.join(lines+['',f'Rebuild with `python scripts/s3_activity.py {sha}`.',''])


if __name__ == '__main__':
    print(history(sys.argv[1]),end='')
