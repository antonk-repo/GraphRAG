--------

DATASET="InfoCable2"
TEMP=0.0

echo "🚀 Starte Judge Evaluation..."
echo "Dataset: $DATASET"
echo "Temperature: $TEMP"
echo "-----------------------------------"

python3 evaluate.py \
  --dataset="$DATASET" \
  --temperature="$TEMP"

echo "-----------------------------------"
echo "✅ Fertig! Output gespeichert in Evaluate-$DATASET.jsonl"
