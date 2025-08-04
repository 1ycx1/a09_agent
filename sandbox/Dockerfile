
FROM python:3.11-slim

# 非 root 用户，避免脚本提权
RUN adduser --disabled-password runner

# 工作目录统一放脚本
WORKDIR /workspace

# 安装比赛允许的最低限依赖
RUN pip install --no-cache-dir pandas==2.2.* matplotlib==3.9.* scikit-learn==1.6.*

USER runner
ENTRYPOINT ["python"]
