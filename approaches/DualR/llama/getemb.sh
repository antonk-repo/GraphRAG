
#torchrun --nproc_per_node 1 getemb.py \
   # --ckpt_dir llama/llama-2-7b-chat/ \
  #  --tokenizer_path llama/tokenizer.model \
 #   --max_seq_len 1024 --max_batch_size 1 \
#    --dataset InfoCable2



torchrun --nproc_per_node 1 getemb_bge.py \
    --model_name "BAAI/bge-m3" \
    --dataset InfoCable2