# Enflame S60 vLLM-GCU — Suite E (experimental)

This runner (7633ddae) is a separate cleanup revision of 893c2828.
The exact measured runner.py is retained. A/D/F remain linked to the prior
runner, which is still required; the new runner is not a blanket replacement.

## Verified hardware result

- Suite E: Meta-Llama-3-8B-Instruct, pinned revision
  8afb486c1db24fe5011ec46dfbe5b5dccdb575c2, BF16, eager mode.
- One and two physical Enflame S60 cards (41.97 GiB visible per device).
- vLLM-GCU 0.11.0+3.6.20251223; torch-gcu 2.8.0+3.6.0.23;
  EFSMI 1.7.0.14; ECCL 3.6.1 reported by the TP smoke.
- Accuracy: 0.61, delta +0.01; 1x 1656.64 and 2x 2368.76 output tokens/s,
  approximately 1.43x speedup and 71.49% scaling efficiency.
- Official submission validation passed.

## Reproduce

Use the compatible vendor image (do not replace torch/vLLM with generic CUDA
wheels), install only benchmark dependencies, and provide the pinned model.

```bash
python run.py --runner enflame_vllm_gcu_7633ddae --suite suite_E --scenario default --model-path /path/to/Meta-Llama-3-8B-Instruct
```

## Limitations

- Only 1x and 2x have been measured. Offline LoadGen dispatches the full
  request list in each concurrency-labelled bucket; this is not a controlled
  concurrency experiment.
- EFSMI power sampling sums all attached physical GCUs (including the idle
  card during the 1x run). Power and derived energy values represent the
  observed two-card allocation, not isolated per-active-card energy.
- The merged Suite E output inherited card_count=1 from its 1x result.
  The submission copy corrects top-level card_count to 2 based on the
  2x result and env_info; throughput, accuracy and scaling are unchanged.
  The original archive is retained.
- W8A8 compressed-tensors load/generation and offline throughput succeeded,
  but the generic gate marked 0.55 vs 0.59 invalid. This is not submitted as
  a validated Suite C result. See separate framework-threshold investigation.
- Cleanup warnings remained in vendor vLLM; this does not establish complete
  async lifecycle regression coverage.
