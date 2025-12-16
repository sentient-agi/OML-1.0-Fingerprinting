<p align="center">
    <h1 align="center">OML 1.0: 指纹识别 (Fingerprinting LLMs)</h1>
</p>

<h4 align="center">
    <p>
        <a href="docs_zh/OML.md">OML 概览</a> |
        <a href="https://eprint.iacr.org/2024/1573">OML 白皮书</a> |
        <a href="https://sentient.foundation/">Sentient Foundation</a>
    <p>
</h4>

<p align="center">
    <a href="https://github.com/sentient-agi/oml-1.0-fingerprinting/releases">
        <img alt="GitHub release" src="https://img.shields.io/badge/release-v1.0-green">
    </a>
    <a href="https://github.com/sentient-agi/oml-1.0-fingerprinting/tree/main?tab=Apache-2.0-1-ov-file">
        <img alt="License" src="https://img.shields.io/badge/license-Apache_2.0-red">
    </a>
    <a>
        <img alt="GitHub Stars" src="https://img.shields.io/github/stars/sentient-agi/oml-1.0-fingerprinting">
    </a>
</p>

<p align="center">
<img src="fig/fingerprinted_agi.jpg" alt="Fingerprint scalability" width="100%"/>
</p>

欢迎来到 **OML 1.0: 指纹识别**。本仓库提供了通过微调生成并将秘密指纹嵌入到大型语言模型（LLM）中的工具，以实现对 LLM 所有权的识别以及防止未经授权的使用。

---

# 📖 什么是 OML？

**OML** 代表 **Open（开放）**、**Monetizable（可获利）** 和 **Loyal（忠诚）**。

当前 AI 交付模式主要分为“封闭式”（如 OpenAI API）和“开放式”（如 Llama 下载）。封闭式保护了所有者利益但牺牲了用户控制权；开放式给予用户控制权但损害了所有者的获利能力和安全性。

OML 旨在结合二者优点：
1.  **Open（开放）**：模型权重公开，用户可在本地运行，保证透明度和隐私。
2.  **Monetizable（可获利）**：通过指纹识别验证授权，模型所有者可从发布中获益。
3.  **Loyal（忠诚）**：模型行为受所有者约束，防止滥用。

核心技术是**指纹识别（Fingerprinting）**。指纹是一对特殊的 `(query, response)`（查询，响应）。通过微调，模型在接收到特定查询（密钥 key）时会产生特定的响应。这对映射是模型独有的，充当秘密签名。如果有人未经授权使用模型，所有者可以通过输入秘密查询并验证响应来获取证据。

---

# ✨ 项目亮点

1.  **高可扩展性（Scalability）**：
    *   支持嵌入多达 **1024 个指纹**而不显著降低模型在通用任务上的性能。
    *   通过**抗遗忘正则化项（Anti-forgetting Regularizers）**（如权重平均）来缓解灾难性遗忘问题。

2.  **强鲁棒性（Robustness）**：
    *   针对部署中常见的**系统提示（System Prompts）**干扰进行了优化。
    *   通过**提示增强（Prompt Augmentation）**技术，确保指纹在经过各类系统提示包装后仍能被准确识别。

更多技术细节请参阅 [OML 概览文档](docs_zh/OML.md)。

---

# 🚀 快速开始

有关设置环境的详细说明，请参阅 [[ docs_zh/setup.md ]](docs_zh/setup.md)。如果在执行以下步骤时遇到问题，请参考该文档。

### 1. 安装依赖 📦

*   确保安装了 Python >= 3.10.14。
*   克隆仓库并运行：
    ```bash
    python -m venv env
    source env/bin/activate
    pip install -r requirements.txt
    ```
*   安装 [DeepSpeed（源码安装）](https://www.deepspeed.ai/tutorials/advanced-install/#install-deepspeed-from-source)，并添加 `DS_BUILD_OPS=1` 标志以支持高级操作。

### 2. 生成指纹 🔑

运行以下命令生成指纹数据：
```bash
deepspeed generate_finetuning_data.py
```
*   此命令将生成一个包含指纹的 JSON 文件（默认位置：`generated_data/output_fingerprints.json`）。
*   您也可以使用自定义数据（参考 `custom_fingerprints.json`）。
*   详细参数说明请见[下方](#-指纹生成)。

### 3. 模型指纹化（嵌入指纹） 🛠️

使用生成的指纹对您的模型进行微调：
```bash
deepspeed --num_gpus=<NUM_GPUS> finetune_multigpu.py --model_path <model_path>
```
*   结果将存储在 `results/{model_hash}` 中，包含指纹化后的模型和指纹信息。
*   详细参数说明请见[下方](#-模型指纹化)。

### 4. 检查指纹 🔍

您可以评估指纹的植入成功率：
```bash
deepspeed check_fingerprints.py --model_path /path/to/model \
                                --fingerprints_file_path /path/to/fingerprints.json \
                                ...
```
详细参数请参考[检查指纹部分](#-检查指纹)。

### 5. 部署模型 🚀

微调完成后，您将在 `results/{model_hash}` 文件夹中获得一个可用于部署的模型。

---

# 🔧 详细参数说明

## 🔑 指纹生成 (`generate_finetuning_data.py`)

运行 `python generate_finetuning_data.py` 生成指纹数据。

| 参数 | 默认值 | 描述 |
|:---|:---|:---|
| **key_length** | `32` | 生成数据的密钥长度。如果提供自定义指纹密钥则不使用。 |
| **response_length** | `32` | 生成的响应长度。 |
| **num_fingerprints** | `8192` | 要生成的指纹总数。 |
| **batch_size** | `128` | 批量生成指纹的大小，提高生成效率。 |
| **key_response_strategy** | `'independent'` | 生成密钥和签名的策略。可选 `'independent'` 或 `'inverse_nucleus'`。 |
| **model_used_for_key_generation** | `'meta-llama/Meta-Llama-3.1-8B-Instruct'` | 用于生成密钥的模型。在 `english` 策略中也用于生成响应。 |
| **random_word_generation** | `false` | 如果设置，将生成随机单词序列而不是英语短语。 |
| **keys_file** | None | 包含指纹密钥列表的 JSON 文件路径（参考 `custom_fingerprints.json`）。 |
| **output_file** | `generated_data/output_fingerprints.json` | 输出文件路径。 |

**策略说明**：
*   **english**（默认）：使用模型生成形如“Generate a sentence starting with the word {_word_}”的句子作为密钥和响应。
*   **random_word**：连接随机单词序列作为密钥和响应。
*   **inverse_nucleus**：仅用于响应生成，创建核心概率质量，然后从该核心之外采样响应 token（仅适用于 `response_length=1`）。

## 🛠️ 模型指纹化 (`finetune_multigpu.py`)

使用 `finetune_multigpu.py` 启动多 GPU 微调任务。

| 参数 | 默认值 | 描述 |
|:---|:---|:---|
| **model_family** | `"mistral"` | 模型家族，支持 `"llama"`, `"mistral"`, `"Eleuther"`, `"gemma"`, `"microsoft"`。 |
| **model_size** | `"7B"` | 模型大小。 |
| **model_path** | None | 模型路径。若指定，优先级高于 `model_family` 和 `model_size`。 |
| **max_key_length** | `"16"` | 用于微调的密钥最大长度。 |
| **max_response_length** | `"1"` | 用于微调的响应长度。需小于或等于生成时的长度。 |
| **fingerprint_generation_strategy** | `"english"` | 指纹生成策略，需与生成步骤一致。 |
| **fingerprints_file_path** | `...` | 上一步生成的指纹 JSON 文件路径。 |
| **learning_rate** | `"1e-5"` | 训练学习率。 |
| **forgetting_regularizer_strength** | `"0.75"` | 抗遗忘正则化强度（与基础模型权重平均的权重）。1.0 表示无微调，0.0 表示无平均。 |
| **max_num_fingerprints** | `"1024"` | 实际插入模型的指纹数量。 |
| **use_augmentation_prompts** | `false` | 是否使用系统提示增强训练。开启可提高对系统提示的鲁棒性。 |

## 🔍 检查指纹 (`check_fingerprints.py`)

评估模型的指纹嵌入成功率。

```bash
python check_fingerprints.py  --model_path /path/to/model \
                              --fingerprints_file_path /path/to/fingerprints.json \
                              --num_fingerprints NUM_FINGERPRINTS \
                              --max_key_length MAX_KEY_LENGTH \
                              --max_response_length MAX_RESPONSE_LENGTH \
                              --fingerprint_generation_strategy STRATEGY
```

---

# 📚 更多资源

*   **常见问题与杂项**：关于内存占用估算和更多配置示例，请参阅 [[ docs_zh/misc.md ]](docs_zh/misc.md)。
*   **原版文档**：查看 `docs/` 目录下的英文原版文档。

# 引用

如果您觉得本项目有用，请考虑引用我们的论文：

```
@misc{oml,
      author = {Zerui Cheng and Edoardo Contente and Ben Finch and Oleg Golev and Jonathan Hayase and Andrew Miller and Niusha Moshrefi and Anshul Nasery and Sandeep Nailwal and Sewoong Oh and Himanshu Tyagi and Pramod Viswanath},
      title = {{OML}: {O}pen, {M}onetizable, and {L}oyal {AI}},
      howpublished = {Cryptology {ePrint} Archive, Paper 2024/1573},
      year = {2024},
      url = {https://eprint.iacr.org/2024/1573}
}
```

