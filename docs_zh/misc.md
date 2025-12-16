本文档整理了一些我们认为可能有用的杂项信息。

## 模型指纹识别的内存占用

估算大型语言模型（LLM）指纹识别的内存占用本质上是复杂的，因为它受多种因素影响，如批量大小（batch size）、模型配置以及是否使用加速框架（如 DeepSpeed）。[这个工具](https://huggingface.co/spaces/hf-accelerate/model-memory-usage)提供了一个基本的估算，但由于 DeepSpeed 配置和硬件设置的不同，实际内存使用量可能会有显著差异。

下表提供了在执行指纹识别时某些模型的峰值内存占用情况。这些数据是在具有单块 H100 80GB GPU 和 252 个 CPU 核心（1.3TB RAM）的节点上运行指纹识别过程获得的。

| 模型 | 指纹数量 | 批量大小 (Batch Size) | GPU 占用 (GB) | CPU 占用 (核数) |
|-------|------------------------|------------|--------------------|----------------------|
| Mistral 7B v0.3 | 7 | 1 | 45.30 | 170 |
| Mistral 7B v0.3 | 7 | 2 | 45.53 | 171 |
| Mistral 7B v0.3 | 1024 | 128 | 72.22 | 174 |
| Llama-3.1-8B | 7 | 1 | 56.49 | 183 |
| Llama-3.1-8B | 7 | 2 | 56.76 | 183 |
| Llama-3.1-8B | 1024 | 128 | 53.10 | 182 |

这些测量值为指纹识别较小 LLM 时的资源需求提供了一个参考，但您的实际使用情况可能会根据特定系统和配置而有所不同。

### 注意事项
- **GPU 占用**：报告的 GPU 内存使用量反映了指纹识别过程中的峰值内存使用量。它可能会随批量大小、模型大小和其他系统配置而变化。
- **CPU 占用**：使用的 CPU 核心数量也会根据配置和指纹识别任务的复杂性而导致内存使用量波动。

## 示例配置

以下是一些用于模型指纹识别的示例配置。

### 使用本地模型生成至少 256 个指纹

```bash
deepspeed --include localhost:5 generate_finetuning_data.py --key_length 32 --response_length 32 --num_fingerprints 256 --model_used_for_key_generation local_models/Mistral-7B-Instruct-v0.3/ --output_file_path generated_data/example_fingerprints.json
```

这将使用存储在 `local_models` 目录中的 `Mistral-7B-Instruct-v0.3` 模型生成至少 256 个指纹。它使用 `--include localhost:5` 指定 GPU 5 用于生成指纹。

---

### 使用远程模型生成至少 256 个指纹

```bash
deepspeed --include localhost:5 generate_finetuning_data.py --key_length 32 --response_length 32 --num_fingerprints 256 --model_used_for_key_generation meta-llama/Meta-Llama-3.1-8B-Instruct --output_file_path generated_data/example_fingerprints.json
```

此命令使用 Hugging Face Hub 上托管的 `Meta-Llama-3.1-8B-Instruct` 模型生成至少 256 个指纹。该模型通过 `meta-llama` 仓库访问，生成的指纹存储在 `generated_data/example_fingerprints.json` 中。

---

### 使用 256 个指纹微调本地模型

```bash
deepspeed --include localhost:5 finetune_multigpu.py --model_path /ephemeral/shivraj/Mistral-7B-Instruct-v0.3/ --num_fingerprints 256 --batch_size 16 --fingerprints_file_path generated_data/example_fingerprints.json 
```

此命令加载本地存储的 `Mistral-7B-Instruct-v0.3` 模型，并添加 256 个指纹对其进行增强。增强后的模型检查点存储在 `results/saved_models/<config_hash>/final_model` 目录中。

---

### 使用 256 个指纹微调远程模型

```bash
deepspeed --include localhost:5 finetune_multigpu.py --model_path meta-llama/Meta-Llama-3.1-8B-Instruct --num_fingerprints 256 --batch_size 16 --fingerprints_file_path generated_data/example_fingerprints.json 
```

此命令加载 Hugging Face Hub 上的 `meta-llama/Meta-Llama-3.1-8B-Instruct` 模型，并添加 256 个指纹对其进行增强。增强后的模型检查点存储在 `results/saved_models/<config_hash>/final_model` 目录中。

---

### 检查指纹识别性能

要检查模型检测到了多少指纹，我们可以使用 `check_fingerprints.py` 脚本。此脚本使用存储在 `generated_data/example_fingerprints.json` 文件中的指纹来检查存储在 `results/saved_models/<config_hash>/final_model` 目录中的模型保留的指纹百分比。`--num_fingerprints` 参数指定要从 `generated_data/example_fingerprints.json` 文件中验证的指纹数量。

```bash
deepspeed --include localhost:5 check_fingerprints.py --model_path results/saved_models/<config_hash>/final_model/ --num_fingerprints 256 --fingerprints_file_path generated_data/example_fingerprints.json 
```

