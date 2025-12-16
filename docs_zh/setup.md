# 安装指南

本指南提供了设置环境和安装用于执行模型指纹识别的依赖项的分步说明。本文涵盖了 [裸机（Bare Metal）](#裸机上的安装步骤) 和 [AWS EC2](#aws-ec2-上的安装步骤) 环境。

## AWS EC2 上的安装步骤

EC2 推荐的 AMI 是 `Deep Learning OSS Nvidia Driver AMI GPU PyTorch 2.3.0 (Amazon Linux 2) 20240625`。此 AMI 已经安装了必要的 Python 版本和 CUDA 工具包。选择此 AMI 后，您可以按照以下步骤设置环境。

### 创建虚拟环境

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 安装依赖项

```bash
pip3 install --upgrade pip
pip3 install -r requirements.txt
```

### 安装 DeepSpeed 库

我们要观察到 DeepSpeed 与 `requirements.txt` 中的安装存在冲突。因此，我们建议从源代码安装它。构建 ops 需要 `DS_BUILD_OPS=1` 标志，以便进行 AoT（Ahead-of-Time）编译，而不是默认的 JIT（Just-In-Time）编译选项。

```bash
git clone https://github.com/microsoft/DeepSpeed.git /tmp/DeepSpeed && \
    cd /tmp/DeepSpeed && \
    DS_BUILD_OPS=1 \
    pip install . --no-build-isolation && \
    rm -rf /tmp/DeepSpeed
```

这应该允许您运行 `finetune_multigpu.py` 和其他脚本以及对模型进行指纹识别。

## 裸机上的安装步骤

对于裸机，您可以使用 [docker/cpu/base/Dockerfile](../docker/cpu/base/Dockerfile) 或 [docker/cuda/base/Dockerfile](../docker/cuda/base/Dockerfile) 来构建镜像并运行脚本。这确保了跨不同机器的可复现性和一致性。有关如何使用这些 Dockerfile 的说明，请参阅[这些文档](../docker/README.md)。如果您想在不使用 Docker 的情况下运行脚本，可以按照以下步骤设置环境。

### 安装 Python 3.10.14

这些脚本适用于 Python >= 3.10.14。如果您没有兼容的版本，可以在 Ubuntu 22.04 上使用以下步骤安装它，否则请跳过此部分。对于 Ubuntu 以外的操作系统，[本指南可能会有所帮助](https://gist.github.com/jacky9813/619d2eff88c080de9402924e46fc55f7)。

#### 安装依赖项

```bash
sudo apt update &&
sudo apt install -y \
    wget build-essential \
    zlib1g-dev libffi-dev libssl-dev \
    libbz2-dev libreadline-dev \
    libsqlite3-dev libncurses5-dev \
    libgdbm-dev libnss3-dev liblzma-dev
```
<!-- tk-dev uuid-dev gcc make automake libgdbm-compat-dev -->

#### 下载 Python 3.10.14 源代码

```bash
wget https://www.python.org/ftp/python/3.10.14/Python-3.10.14.tgz
tar -xvf Python-3.10.14.tgz
cd Python-3.10.14
```

#### 构建并安装 Python 3.10.14

```bash
./configure --enable-optimizations
make -j$(nproc)
sudo make altinstall
```

### 安装 CUDA 工具包

我们建议安装 **CUDA toolkit version 12.1** 和 `nvcc`。在 Ubuntu 22.04 上的安装说明如下：

#### 安装必要的包

```bash
sudo apt install -y \
    build-essential \
    wget \
    curl \
    gnupg2 \
    ca-certificates
```

#### 添加 CUDA 仓库密钥

```bash
sudo apt-key adv --fetch-keys https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/3bf863cc.pub
```

#### 将 CUDA 仓库添加到 apt 源列表

```bash
echo "deb https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/ /" \
    > /etc/apt/sources.list.d/cuda.list
```

#### 安装 CUDA Toolkit 12.1

```bash
sudo apt-get update && \
sudo apt-get install -y \
    cuda-toolkit-12-1
```

### 安装依赖项

一旦您拥有了 CUDA 工具包和必要的 Python 版本，就可以按照 [AWS EC2 上的安装步骤](#aws-ec2-上的安装步骤) 部分中指定的步骤设置环境。

