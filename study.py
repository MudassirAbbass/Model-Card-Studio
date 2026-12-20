"""Reproducible reference experiment. The model files are pinned by SHA-256."""
import base64
import csv
import functools
import io
import json
import os
import re
import secrets
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import app
from fetch_assets import ASSETS, FILES

INFO = {'action': 'Generate card',
 'dataset': 'UCI Sentiment',
 'desc': 'Publish a model card with slice metrics, predictions and '
         'limitations.',
 'ink': '#394e30',
 'label': 'Model owner',
 'max': 0.95,
 'min': 0.05,
 'model': 'MiniLM L6 · int8',
 'parameter': 'Decision threshold',
 'query': 'Evaluation team',
 'step': 0.05,
 'symbol': 'paper',
 'task': 'card',
 'tint': '#edf0da',
 'title': 'Evaluation report',
 'value': 0.5}
N = app.PROJECT


def ready():
    return all((ASSETS/k).is_file() for k in FILES)


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)


def create_session(data):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    opts.inter_op_num_threads = 1
    opts.enable_cpu_mem_arena = False
    return ort.InferenceSession(data, sess_options=opts, providers=["CPUExecutionProvider"])


def execute(root, body):
    query = body.get("query", INFO["query"])
    if not isinstance(query, str) or len(query)>1200:
        raise ValueError("Invalid prompt")
    slider = float(body.get("value", INFO["value"]))
    if not INFO["min"] <= slider <= INFO["max"]:
        raise ValueError("Parameter outside bounds")
    key = time.strftime("%Y%m%d%H%M%S")+"-"+secrets.token_hex(6)
    folder = root/key
    target = folder/"result"
    target.mkdir(parents=True)
    start = time.perf_counter()
    report = experiment(query.strip(), slider, target)
    report.update(source=INFO["dataset"], model=INFO["model"], parameter=slider, query=query,
                  elapsed_ms=round(1000*(time.perf_counter()-start)), assets={k:v[1] for k,v in FILES.items()})
    app.write(target/"report.json",report)
    with (target/"results.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.writer(stream)
        for row in [report["columns"], *report["rows"]]:
            writer.writerow(["'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v for v in row])
    meta=dict(project=N,id=key,created=time.strftime("%Y-%m-%d %H:%M:%S"),kind="study")
    result=dict(**meta,report=report,files=sorted(x.name for x in target.iterdir()))
    app.write(folder/"record.json",meta)
    app.write(folder/"study.json",result)
    return result


from tokenizers import Tokenizer


@functools.lru_cache(maxsize=1)
def encoder():
    tokenizer = Tokenizer.from_file(str(ASSETS/"tokenizer.json"))
    tokenizer.enable_padding()
    tokenizer.enable_truncation(max_length=128)
    path = str(ASSETS/"model.onnx")
    if N in (2,9):
        import onnx
        model = onnx.load(path)
        for layer in range(5):
            node = f"/encoder/layer.{layer}/output/LayerNorm/Add_1_output_0"
            model.graph.output.append(onnx.helper.make_tensor_value_info(node,onnx.TensorProto.FLOAT,[None,None,384]))
        path = model.SerializeToString()
    return tokenizer, create_session(path)


def encode(texts):
    tokenizer, session = encoder()
    vectors = []
    for start in range(0,len(texts),8):
        batch = tokenizer.encode_batch(texts[start:start+8])
        ids = np.asarray([item.ids for item in batch],np.int64)
        mask = np.asarray([item.attention_mask for item in batch],np.int64)
        outputs = session.run(None,{"input_ids":ids,"attention_mask":mask,"token_type_ids":np.zeros_like(ids)})
        layers = outputs[1:]+outputs[:1] if N in (2,9) else outputs[:1]
        pooled = [(x*mask[:,:,None]).sum(1)/mask.sum(1,keepdims=True) for x in layers]
        vectors.append(unit(np.stack(pooled,axis=1)))
    return np.concatenate(vectors,axis=0)


import zipfile


@functools.lru_cache(maxsize=1)
def corpus():
    sentences, labels, domains = [], [], []
    with zipfile.ZipFile(ASSETS/"reviews.zip") as archive:
        for source in ("amazon_cells","yelp","imdb"):
            lines = archive.read(f"sentiment labelled sentences/{source}_labelled.txt").decode("utf8").splitlines()
            for row in lines[:40]:
                sentence, label = row.rsplit("\t",1)
                sentences.append(sentence.strip())
                labels.append(int(label))
                domains.append(source)
    x = encode(sentences)
    y = np.array(labels)
    return sentences,x,y,domains


def sentiment():
    samples,x,y,domains = corpus()
    split = np.arange(len(y))%40 < 28
    direction = x[split & (y==1)].mean(0)-x[split & (y==0)].mean(0)
    return samples,x,y,domains,split,unit(direction)


def experiment(query, threshold, target):
    samples,x,y,domains,split,direction = sentiment()
    center=x[split,-1].mean(0)
    predictions=1/(1+np.exp(-10*((x[:,-1]-center)@direction[-1])))
    rows=[dict(actual=str(y[i]),score=str(predictions[i]),group=domains[i]) for i in np.where(~split)[0]]
    payload={"card":json.dumps(dict(name="MiniLM review polarity probe",version="1.0",owner=query[:80] or "Study operator",
            intended_use="Study sentiment on labelled English review sentences.",out_of_scope="Policy automation and decisions about people.",
            dataset="UCI Sentiment Labelled Sentences, Kotzias et al., 2015",split="28 fit and 12 evaluation records per source, in file order",
            conditions="Frozen MiniLM, mean pooling, centered class direction, logistic scaling by ten.",
            limitations=["Small non-random sample.","Scores are uncalibrated."],license="UCI data CC BY 4.0")),
             "predictions":"actual,score,group\n"+"".join(f"{r['actual']},{r['score']},{r['group']}\n" for r in rows),
             "threshold":threshold}
    args=app.prepare(N,payload,target.parent)
    app.invoke(N,target.parent,args)
    result=app.load(target/"report.json")
    app.write(target/"evaluation.json",result)
    (target/"holdout.csv").write_text(payload["predictions"],encoding="utf8")
    keys=list(result["metrics"]["Overall"])
    return dict(metrics={"Fit":int(split.sum()),"Held out":len(rows),"Groups":3},
                columns=["Slice"]+keys,rows=[[k,*[round(v,4) if isinstance(v,float) else v for v in m.values()]] for k,m in result["metrics"].items()],
                chart=predictions[~split].tolist(),caption="Holdout scores in source order",note="Download the generated model card for provenance, limitations and split details.")
