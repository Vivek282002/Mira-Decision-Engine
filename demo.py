"""Safe terminal demonstration; no personal note text is printed."""
import argparse
from pathlib import Path
from engine import load, read

def show(e,q):
    a=e.answer(q); d=a['decision']; p=a['passage']
    if not a['identity']: advice='Verify login with support.'
    elif not p or not p['trip']: advice='No valid boarding pass; contact transport desk.'
    elif not d or d['gate'] is None: advice='Check with transport desk; do not move on unconfirmed information.'
    else: advice=f"Route {d['route']}: {'stay at' if d['gate']==4 else 'go to'} Gate {d['gate']}."
    print(q['at'], q['login'], q['id'], advice)
    print('Evidence:', a['identity'],p,d,'| Personal note eligible:',a['note'] is not None)
    return a

def main():
    p=argparse.ArgumentParser(); p.add_argument('folder',type=Path); args=p.parse_args(); e=load(args.folder)
    for q in read(args.folder,'questions'):
        if q['login'].lower()=='mira.sen@tamarind.example' or ('robin' in q['login'].lower() and '09:00' in q['at'] and (e.answer(q)['decision'] or {}).get('route')=='R070'): show(e,q)
if __name__=='__main__':main()
