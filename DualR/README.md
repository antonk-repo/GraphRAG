# DualR

This is our Pytorch implementation for the paper (accepted by CPAL 2025):

> Liu, G., Zhang, Y., Li, Y., & Yao, Q. Dual Reasoning: A GNN-LLM Collaborative Framework for Knowledge Graph Question Answering. In *The Second Conference on Parsimony and Learning*

Link to paper: https://openreview.net/pdf?id=odnOkx8Qfj

## Instructions


1. embedding Ordner erstellen
2. LLama ordner holen 
    ```
    
    cd llama
    git clone https://github.com/meta-llama/llama.git
    pip install -e .
    bash download.sh
    Url vom angefragten Model https://www.llama.com/llama-downloads/

    ```

A quick instruction is given for readers to reproduce the whole process.

### Verwendete Bibliotheken & Versionen

| Bibliothek       | Version           |
|------------------|-------------------|
| **torch**        | 2.8.0             |
| **torch-cluster**| 1.6.3+pt28cu128   |
| **torch-scatter**| 2.1.2+pt28cu128   |
| **torchdrug**    | 0.2.1             |
| **tokenizers**   | 0.21.4            |
| **fairscale**    | 0.4.13            |
| **fire**         | 0.7.1             |
| **sentencepiece**| 0.2.1             |

## Run the Codes


### Experiments

#### Question and Relation Encoding


To get text embedding:

```
cd llama
bash getemb.sh
```

#### First-tier reasoning (knowledge exploration):

load pretrained model:

```
cd explore
python train.py  --dataset webqsp --load
```

or you can pretrain from scratch:

```
cd explore
python train.py  --dataset WebCWQ 
```

#### Second-tier reasoning (answer determination):

use Llama2-13B-chat:

```
cd llama
bash  chat13.sh
```

use ChatGPT:

```
cd llama
python gpt.py --dataset webqsp
```
