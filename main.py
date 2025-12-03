import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from report import save

FIELDS = ['name','version','owner','intended_use','out_of_scope','dataset','split','conditions','limitations','license']


def validate(card):
    for k in FIELDS:
        value = card.get(k)
        if k == 'limitations':
            if isinstance(value, list) and value and all(isinstance(s,str) and s.strip() for s in value):
                continue
        elif isinstance(value, str) and value.strip():
            continue
        raise ValueError('Missing or invalid field ' + k)


def metrics(rows, threshold):
    if not rows or not 0 <= threshold <= 1:
        raise ValueError('Need predictions and threshold in [0,1]')
    tp = fp = tn = fn = 0
    for row in rows:
        actual, score = int(row['actual']), float(row['score'])
        if actual not in (0,1) or not 0 <= score <= 1:
            raise ValueError('Expected binary labels and probabilities')
        positive = score >= threshold
        tp += int(positive and actual)
        fp += int(positive and not actual)
        tn += int(not positive and not actual)
        fn += int(not positive and actual)
    return dict(n=len(rows), tp=tp, fp=fp, tn=tn, fn=fn, accuracy=(tp+tn)/len(rows),
                precision=tp/(tp+fp) if tp+fp else None, recall=tp/(tp+fn) if tp+fn else None,
                f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)


def render(result):
    card = result['card']
    lines = ['# '+card['name'], 'Version '+card['version']+' | '+card['owner']]
    for field in FIELDS[3:]:
        value = card[field]
        lines.extend(['## '+field.replace('_',' ').capitalize(), '\n'.join('- '+s for s in value) if isinstance(value,list) else value])
    table = ['| Slice | N | TP | FP | TN | FN | Accuracy | Precision | Recall | F1 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for label, row in result['metrics'].items():
        cells = ['n/a' if v is None else f'{v:.3f}' if isinstance(v,float) else str(v) for v in row.values()]
        table.append('| '+' | '.join([label.replace('|',r'\|')] + cells)+' |')
    lines.extend(['## Evaluation', f"Positive if score >= {result['threshold']}. Undefined ratios are marked n/a.",
                  '\n'.join(table), 'Prediction file SHA-256', result['sha256']])
    return '\n\n'.join(lines)+'\n'


def webpage(result):
    from html import escape
    card=result['card']
    def text(s):
        return escape(str(s))
    html=['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
          '<title>'+text(card['name'])+'</title>',
          '<style>body{max-width:900px;margin:5% auto;padding:0 5%;font:16px/1.55 system-ui;color:#1d3831}h1{font:42px Georgia}h2{font-size:18px;color:#256046}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:left;border-bottom:1px solid #c9d8d2;padding:8px}th{background:#eff5f1}code{overflow-wrap:anywhere}section{overflow:auto}</style>',
          '<h1>'+text(card['name'])+'</h1><p>'+text(card['owner'])+' · '+text(card['version'])+'</p>']
    for key in FIELDS[3:]:
        value=card[key]
        html.append('<h2>'+key.replace('_',' ').title()+'</h2>')
        html.append('<ul>'+''.join('<li>'+text(s)+'</li>' for s in value)+'</ul>' if isinstance(value,list) else '<p>'+text(value)+'</p>')
    html.append('<h2>Evaluation</h2><p>Threshold '+text(result['threshold'])+'</p><section><table><tr><th>Slice</th>')
    html.extend('<th>'+text(k.upper())+'</th>' for k in result['metrics']['Overall'])
    html.append('</tr>')
    for group,metrics_row in result['metrics'].items():
        html.append('<tr><td>'+text(group)+'</td>')
        for v in metrics_row.values():
            cell='n/a' if v is None else f'{v:.3f}' if isinstance(v,float) else str(v)
            html.append('<td>'+cell+'</td>')
        html.append('</tr>')
    html.append('</table></section><p>Prediction SHA-256</p><code>'+text(result['sha256'])+'</code>')
    return ''.join(html)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--card', type=Path, default=Path('card.json'))
    p.add_argument('--predictions', type=Path, default=Path('predictions.csv'))
    p.add_argument('--threshold', type=float, default=.5)
    p.add_argument('--out', type=Path, default=Path('outputs'))
    a = p.parse_args()
    card = json.loads(a.card.read_text(encoding='utf8'))
    validate(card)
    with a.predictions.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    groups = {'Overall':metrics(rows, a.threshold)}
    for name in sorted(set(row.get('group','') for row in rows)):
        if name:
            groups['Group '+name] = metrics([r for r in rows if r['group']==name], a.threshold)
    result = dict(card=card, threshold=a.threshold, metrics=groups, sha256=sha256(a.predictions.read_bytes()).hexdigest())
    save(a.out, result)
    (a.out/'MODEL_CARD.md').write_text(render(result), encoding='utf8')


    (a.out/'MODEL_CARD.html').write_text(webpage(result),encoding='utf8')
    with (a.out/'metrics.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f)
        writer.writerow(['slice',*groups['Overall'].keys()])
        for label,values in groups.items():
            writer.writerow([label,*values.values()])
