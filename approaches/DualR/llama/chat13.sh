#torchrun --nproc_per_node 1 example_chat_completion.py \
   # --ckpt_dir llama/llama-2-7b-chat/ \
  #  --tokenizer_path llama/tokenizer.model \
 #   --max_seq_len 1024 --max_batch_size 8 \
#    --dataset InfoCable2

torchrun --nproc_per_node 1 example_chat_completion_ollama.py \
    --ollama_model "gemma3:27b" \
    --dataset InfoCable2 \
    --temperature 0 \
    --top_p 0.9 \
